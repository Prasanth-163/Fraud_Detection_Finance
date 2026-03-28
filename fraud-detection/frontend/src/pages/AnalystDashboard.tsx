import React, { useState, useEffect, useMemo } from 'react';
import api from '../api';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, 
  AreaChart, Area
} from 'recharts';
import { 
  Activity, Shield, AlertOctagon, Zap, 
  Search, Filter, ExternalLink, ShieldAlert, X, CheckCircle, User, Smartphone, Info, Network, History
} from 'lucide-react';
import ForceGraph2D from 'react-force-graph-2d';

const AnalystDashboard: React.FC = () => {
  const [transactions, setTransactions] = useState<any[]>([]);
  const [stats, setStats] = useState({
    total: 0,
    fraud: 0,
    flagged: 0,
    avgLatency: 0
  });
  const [loading, setLoading] = useState(true);
  const [selectedTxn, setSelectedTxn] = useState<any>(null);
  const [customerHistory, setCustomerHistory] = useState<any[]>([]);
  const [verdictNotes, setVerdictNotes] = useState('');
  const [submittingVerdict, setSubmittingVerdict] = useState(false);
  const [activeTab, setActiveTab] = useState<'overview' | 'network' | 'timeline'>('overview');

  const fetchData = async () => {
    try {
      const response = await api.get('/api/transactions');
      const data = Array.isArray(response.data) ? response.data : [];
      setTransactions(data);
      
      const total = data.length;
      const fraud = data.filter((t: any) => t && (t.final_decision === 'BLOCK' || t.is_fraud)).length;
      const flagged = data.filter((t: any) => t && t.final_decision === 'FLAG').length;
      const avgLatency = total > 0 
        ? data.reduce((acc: number, t: any) => acc + (t.processing_time_ms || 0), 0) / total 
        : 0;

      setStats({ total, fraud, flagged, avgLatency: Math.round(avgLatency) });
    } catch (err) {
      console.error("Dashboard error:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 3000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (selectedTxn) {
      const fetchHistory = async () => {
        try {
          const response = await api.get(`/api/transactions/customer/${selectedTxn.customer_id}`);
          setCustomerHistory(response.data);
        } catch (err) {
          console.error("History error:", err);
        }
      };
      fetchHistory();
      setActiveTab('overview');
    }
  }, [selectedTxn]);

  const handleVerdict = async (verdict: 'CONFIRM_FRAUD' | 'FALSE_POSITIVE') => {
    if (!selectedTxn) return;
    setSubmittingVerdict(true);
    try {
      await api.post('/api/transactions/verdict', {
        transaction_id: selectedTxn.id,
        verdict,
        notes: verdictNotes
      });
      setSelectedTxn(null);
      setVerdictNotes('');
      fetchData();
    } catch (err) {
      alert("Error submitting verdict");
    } finally {
      setSubmittingVerdict(false);
    }
  };

  const graphData = useMemo(() => {
    if (!selectedTxn) return { nodes: [], links: [] };
    
    const nodes = [
      { id: 'customer', name: `USER_${selectedTxn.customer_id?.substring(0,4) || 'N/A'}`, group: 'customer', val: 20 },
      { id: 'device', name: `DVC_${selectedTxn.device_id?.substring(0,4) || 'N/A'}`, group: 'device', val: 15 },
      { id: 'receiver', name: `RCV_${selectedTxn.receiver_id?.substring(0,4) || 'N/A'}`, group: 'receiver', val: 20 },
    ];
    
    const links = [
      { source: 'customer', target: 'device', name: 'uses' },
      { source: 'customer', target: 'receiver', name: 'sends_to' },
    ];

    if (selectedTxn.fraud_type === 'MULE_NETWORK' || (selectedTxn.graph_score || 0) > 50) {
      nodes.push(
        { id: 'mule1', name: 'KNOWN_MULE_A', group: 'fraud', val: 10 },
        { id: 'mule2', name: 'KNOWN_MULE_B', group: 'fraud', val: 10 }
      );
      links.push(
        { source: 'receiver', target: 'mule1', name: 'funds_transfer' },
        { source: 'mule1', target: 'mule2', name: 'layering' },
        { source: 'device', target: 'mule1', name: 'shared_device' }
      );
    }

    return { nodes, links };
  }, [selectedTxn]);

  const chartData = transactions.slice(0, 20).reverse().map((t, i) => ({
    name: i,
    score: t?.fusion_score || 0,
    latency: t?.processing_time_ms || 0
  }));

  if (loading) return <div className="min-h-screen bg-[#050505] flex items-center justify-center text-white font-black">INITIALIZING NODE_CENTRAL...</div>;

  return (
    <div className="min-h-screen bg-[#050505] text-gray-100 p-8 font-sans relative">
      <header className="mb-10 flex justify-between items-end">
        <div>
          <div className="flex items-center space-x-2 mb-2">
            <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse" />
            <span className="text-[10px] font-black tracking-[0.3em] text-gray-500 uppercase">Live Network Feed</span>
          </div>
          <h1 className="text-4xl font-black text-white tracking-tighter">
            NODE<span className="text-red-600">CENTRAL</span>
          </h1>
        </div>
        
        <div className="flex space-x-3">
          <button className="bg-[#111] border border-gray-800 px-4 py-2 rounded-lg text-xs font-bold flex items-center space-x-2 hover:bg-gray-800 transition-all">
            <Search size={14} />
            <span>Search Cluster</span>
          </button>
          <button className="bg-red-600 px-4 py-2 rounded-lg text-xs font-black flex items-center space-x-2 shadow-lg shadow-red-900/20 hover:bg-red-500 transition-all">
            <ShieldAlert size={14} />
            <span>Emergency Lock</span>
          </button>
        </div>
      </header>

      {/* Top Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <StatCard title="Throughput" value={stats.total} icon={<Activity size={18}/>} trend="+12%" color="blue" />
        <StatCard title="Blocks" value={stats.fraud} icon={<AlertOctagon size={18}/>} trend="+5%" color="red" />
        <StatCard title="Elevated" value={stats.flagged} icon={<Shield size={18}/>} trend="-2%" color="yellow" />
        <StatCard title="Latency" value={`${stats.avgLatency}ms`} icon={<Zap size={18}/>} trend="Stable" color="green" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Real-time Graph */}
        <div className="lg:col-span-2 bg-[#0A0A0A] border border-gray-800 rounded-2xl p-6 shadow-xl">
          <div className="flex justify-between items-center mb-6">
            <h3 className="text-sm font-black uppercase tracking-widest text-gray-400">Fusion Risk Velocity</h3>
            <div className="flex items-center space-x-4 text-[10px] font-bold">
              <div className="flex items-center space-x-1"><div className="w-2 h-2 bg-red-500 rounded-full"/><span>High Risk</span></div>
              <div className="flex items-center space-x-1"><div className="w-2 h-2 bg-blue-500 rounded-full"/><span>Safe</span></div>
            </div>
          </div>
          <div className="h-[300px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData}>
                <defs>
                  <linearGradient id="colorScore" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#ef4444" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#ef4444" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#222" vertical={false} />
                <XAxis dataKey="name" hide />
                <YAxis stroke="#444" fontSize={10} fontWeight="bold" />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#111', border: '1px solid #333', borderRadius: '8px', fontSize: '12px' }}
                  itemStyle={{ fontWeight: 'bold' }}
                />
                <Area 
                  type="monotone" 
                  dataKey="score" 
                  stroke="#ef4444" 
                  strokeWidth={3}
                  fillOpacity={1} 
                  fill="url(#colorScore)" 
                  animationDuration={1000}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Agent Performance */}
        <div className="bg-[#0A0A0A] border border-gray-800 rounded-2xl p-6 shadow-xl">
          <h3 className="text-sm font-black uppercase tracking-widest text-gray-400 mb-6">Agent Contributions</h3>
          <div className="space-y-6">
             <AgentBar label="Transaction" value={88} color="blue" />
             <AgentBar label="Velocity" value={94} color="green" />
             <AgentBar label="Behavior" value={72} color="yellow" />
             <AgentBar label="LLM Scam" value={91} color="purple" />
             <AgentBar label="Graph Mule" value={65} color="red" />
          </div>
          <div className="mt-8 pt-6 border-t border-gray-800 text-center">
             <p className="text-[10px] font-bold text-gray-500 uppercase tracking-widest">Global Confidence</p>
             <p className="text-3xl font-black text-white mt-1">98.2<span className="text-xs text-gray-600">%</span></p>
          </div>
        </div>

        {/* Transaction Table */}
        <div className="lg:col-span-3 bg-[#0A0A0A] border border-gray-800 rounded-2xl overflow-hidden shadow-2xl">
          <div className="p-6 border-b border-gray-800 flex justify-between items-center">
            <h3 className="text-sm font-black uppercase tracking-widest text-gray-400">Live Pipeline</h3>
            <div className="flex space-x-2">
              <button className="p-2 hover:bg-gray-800 rounded-lg transition-all"><Filter size={16} /></button>
              <button className="p-2 hover:bg-gray-800 rounded-lg transition-all"><ExternalLink size={16} /></button>
            </div>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead>
                <tr className="text-[10px] uppercase font-black tracking-widest text-gray-500 bg-black/40">
                  <th className="px-6 py-4">Status</th>
                  <th className="px-6 py-4">Txn ID</th>
                  <th className="px-6 py-4">Customer</th>
                  <th className="px-6 py-4 text-center">Type</th>
                  <th className="px-6 py-4 text-center">Risk Index</th>
                  <th className="px-6 py-4">Primary Reason</th>
                  <th className="px-6 py-4">Agents</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-800">
                {transactions.map((txn) => (
                  <motion.tr 
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    key={txn.id} 
                    onClick={() => setSelectedTxn(txn)}
                    className="hover:bg-white/[0.02] transition-colors cursor-pointer group"
                  >
                    <td className="px-6 py-4">
                      <div className={`w-2 h-2 rounded-full ${
                        txn.final_decision === 'BLOCK' ? 'bg-red-500 shadow-[0_0_10px_rgba(239,68,68,0.5)]' : 
                        txn.final_decision === 'FLAG' ? 'bg-yellow-500' : 
                        txn.final_decision === 'OTP' ? 'bg-blue-500' : 'bg-green-500'
                      }`} />
                    </td>
                    <td className="px-6 py-4 font-mono text-xs text-gray-500">{txn.id?.substring(0,8) || 'N/A'}</td>
                    <td className="px-6 py-4">
                      <div className="font-bold text-sm">USER_{txn.customer_id?.substring(0,4) || 'N/A'}</div>
                      <div className="text-[10px] text-gray-600 font-bold uppercase tracking-wider">{txn.channel}</div>
                    </td>
                    <td className="px-6 py-4 text-center">
                       {txn.fraud_type ? (
                         <span className="px-2 py-0.5 rounded text-[8px] font-black bg-red-900/30 text-red-400 border border-red-500/20">
                           {txn.fraud_type.replace('_', ' ')}
                         </span>
                       ) : (
                         <span className="text-[10px] text-gray-600 font-bold">—</span>
                       )}
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex flex-col items-center">
                         <span className="text-xs font-black mb-1">{(txn.fusion_score || 0).toFixed(0)}</span>
                         <div className="w-16 bg-gray-800 h-1 rounded-full overflow-hidden">
                           <div 
                             className={`h-full ${(txn.fusion_score || 0) > 70 ? 'bg-red-500' : (txn.fusion_score || 0) > 30 ? 'bg-yellow-500' : 'bg-green-500'}`}
                             style={{ width: `${txn.fusion_score || 0}%` }}
                           />
                         </div>
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      <p className="text-xs text-gray-400 line-clamp-1 max-w-xs">{txn.decision_reason}</p>
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex -space-x-1">
                        {txn.agents_triggered?.map((agent: string) => (
                          <div key={agent} className="w-5 h-5 rounded bg-gray-800 border border-gray-700 flex items-center justify-center text-[7px] font-black text-gray-400" title={agent}>
                            {agent[0].toUpperCase()}
                          </div>
                        ))}
                      </div>
                    </td>
                  </motion.tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Detail Modal */}
      <AnimatePresence>
        {selectedTxn && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-6 bg-black/80 backdrop-blur-sm">
            <motion.div 
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              className="bg-[#111] border border-gray-800 w-full max-w-5xl h-[85vh] rounded-3xl overflow-hidden shadow-2xl flex flex-col"
            >
              <div className="flex justify-between items-center p-6 border-b border-gray-800">
                <div className="flex items-center space-x-4">
                   <h2 className="text-2xl font-black tracking-tight uppercase">Audit: {selectedTxn.id?.substring(0,8) || 'N/A'}</h2>
                   {selectedTxn.fraud_type && (
                     <span className="px-3 py-1 rounded-full bg-red-600 text-white text-[10px] font-black uppercase">
                       {selectedTxn.fraud_type.replace('_', ' ')}
                     </span>
                   )}
                </div>
                <button onClick={() => setSelectedTxn(null)} className="p-2 hover:bg-gray-800 rounded-full transition-all">
                  <X size={20} />
                </button>
              </div>

              {/* Tabs */}
              <div className="flex border-b border-gray-800 bg-black/20">
                 <button 
                  onClick={() => setActiveTab('overview')}
                  className={`px-8 py-4 text-xs font-black uppercase tracking-widest flex items-center space-x-2 border-b-2 transition-all ${activeTab === 'overview' ? 'border-red-600 text-white bg-red-600/5' : 'border-transparent text-gray-500 hover:text-gray-300'}`}
                 >
                   <Info size={14} />
                   <span>Overview</span>
                 </button>
                 <button 
                  onClick={() => setActiveTab('network')}
                  className={`px-8 py-4 text-xs font-black uppercase tracking-widest flex items-center space-x-2 border-b-2 transition-all ${activeTab === 'network' ? 'border-red-600 text-white bg-red-600/5' : 'border-transparent text-gray-500 hover:text-gray-300'}`}
                 >
                   <Network size={14} />
                   <span>Network Map</span>
                 </button>
                 <button 
                  onClick={() => setActiveTab('timeline')}
                  className={`px-8 py-4 text-xs font-black uppercase tracking-widest flex items-center space-x-2 border-b-2 transition-all ${activeTab === 'timeline' ? 'border-red-600 text-white bg-red-600/5' : 'border-transparent text-gray-500 hover:text-gray-300'}`}
                 >
                   <History size={14} />
                   <span>Activity Timeline</span>
                 </button>
              </div>

              <div className="flex flex-1 overflow-hidden">
                {/* Main Content Area */}
                <div className="flex-1 overflow-y-auto p-8 border-r border-gray-800 custom-scrollbar">
                  {activeTab === 'overview' && (
                    <div className="space-y-8">
                      <div className="grid grid-cols-2 gap-8">
                        <div>
                          <p className="text-[10px] font-black uppercase text-gray-500 tracking-widest mb-3">Customer Identity</p>
                          <div className="bg-black/40 p-5 rounded-2xl border border-gray-800 flex items-center justify-between">
                             <div className="flex items-center space-x-4">
                               <div className="w-12 h-12 bg-blue-600/20 text-blue-500 rounded-2xl flex items-center justify-center">
                                 <User size={24} />
                               </div>
                               <div>
                                 <p className="text-sm font-bold">USER_{selectedTxn.customer_id?.substring(0,8) || 'N/A'}</p>
                                 <p className="text-[10px] text-gray-500 font-bold uppercase">Multi-Factor Authenticated</p>
                               </div>
                             </div>
                             <div className="text-right">
                                <p className="text-[10px] text-gray-500 font-black">LOYALTY</p>
                                <p className="text-xs font-bold text-green-500">Tier 3</p>
                             </div>
                          </div>
                        </div>
                        <div>
                          <p className="text-[10px] font-black uppercase text-gray-500 tracking-widest mb-3">Device & Environment</p>
                          <div className="bg-black/40 p-5 rounded-2xl border border-gray-800 flex items-center justify-between">
                             <div className="flex items-center space-x-4">
                               <div className="w-12 h-12 bg-purple-600/20 text-purple-500 rounded-2xl flex items-center justify-center">
                                 <Smartphone size={24} />
                               </div>
                               <div>
                                 <p className="text-sm font-bold">DVC_{selectedTxn.device_id?.substring(0,8) || 'N/A'}</p>
                                 <p className="text-[10px] text-gray-500 font-bold uppercase">Android 14 • Mumbai, IN</p>
                               </div>
                             </div>
                             <div className="text-right">
                                <p className="text-[10px] text-gray-500 font-black">VPN</p>
                                <p className="text-xs font-bold text-red-500">CLEAN</p>
                             </div>
                          </div>
                        </div>
                      </div>

                      <div>
                        <p className="text-[10px] font-black uppercase text-gray-500 tracking-widest mb-3">Agent Forensic Scores</p>
                        <div className="grid grid-cols-3 gap-4">
                           <ScoreBadge label="Behavior" score={selectedTxn.behavior_score} color="yellow" />
                           <ScoreBadge label="Velocity" score={selectedTxn.velocity_score} color="green" />
                           <ScoreBadge label="LLM Scam" score={selectedTxn.scam_score} color="purple" />
                           <ScoreBadge label="Graph Mule" score={selectedTxn.graph_score} color="red" />
                           <ScoreBadge label="ATO" score={selectedTxn.ato_score} color="blue" />
                           <ScoreBadge label="Decision" score={selectedTxn.fusion_score} color="white" />
                        </div>
                      </div>

                      <div>
                        <p className="text-[10px] font-black uppercase text-gray-500 tracking-widest mb-3">AI Decision Explanation</p>
                        <div className="bg-red-900/10 border border-red-500/30 p-6 rounded-2xl relative overflow-hidden group">
                          <div className="absolute top-0 right-0 p-3 opacity-20"><Zap size={40} className="text-red-500" /></div>
                          <p className="text-lg font-bold text-white mb-2 italic">"{selectedTxn.decision_reason}"</p>
                          <p className="text-xs text-gray-400 leading-relaxed">
                            The fusion engine combined scores from {selectedTxn.agents_triggered?.length || 0} specialized agents. 
                            The primary driver was the {selectedTxn.fraud_type?.replace('_', ' ') || 'unusual pattern'} which triggered 
                            critical thresholds in the pipeline.
                          </p>
                        </div>
                      </div>
                    </div>
                  )}

                  {activeTab === 'network' && (
                    <div className="h-full flex flex-col">
                      <div className="flex justify-between items-center mb-6">
                         <h3 className="text-lg font-black uppercase italic">Mule Cluster Mapping</h3>
                         <div className="flex space-x-3 text-[10px] font-black">
                            <span className="flex items-center space-x-1 text-blue-500"><div className="w-2 h-2 bg-blue-500 rounded-full" /> <span>Customer</span></span>
                            <span className="flex items-center space-x-1 text-red-500"><div className="w-2 h-2 bg-red-500 rounded-full" /> <span>Receiver</span></span>
                            <span className="flex items-center space-x-1 text-purple-500"><div className="w-2 h-2 bg-purple-500 rounded-full" /> <span>Device</span></span>
                         </div>
                      </div>
                      <div className="flex-1 bg-black/40 border border-gray-800 rounded-2xl relative flex items-center justify-center overflow-hidden">
                         {ForceGraph2D ? (
                           <ForceGraph2D
                             graphData={graphData}
                             width={600}
                             height={450}
                             nodeLabel="name"
                             nodeColor={(node: any) => {
                               if (node.group === 'customer') return '#3b82f6';
                               if (node.group === 'receiver') return '#ef4444';
                               if (node.group === 'device') return '#a855f7';
                               return '#ef4444';
                             }}
                             linkColor={() => '#333'}
                             linkWidth={2}
                             backgroundColor="transparent"
                             nodeRelSize={6}
                             d3VelocityDecay={0.3}
                           />
                         ) : (
                           <div className="text-gray-500 font-bold">Network Visualization Unavailable</div>
                         )}
                         {selectedTxn.fraud_type === 'MULE_NETWORK' && (
                           <div className="absolute bottom-6 left-6 max-w-xs bg-[#111] p-4 rounded-xl border border-gray-800 shadow-2xl z-10 pointer-events-none">
                              <p className="text-[10px] font-black text-red-500 uppercase mb-1">Alert: Mule Cluster</p>
                              <p className="text-[11px] text-gray-400">The receiver or device is connected to known bad actors, forming a fraud ring.</p>
                           </div>
                         )}
                      </div>
                    </div>
                  )}

                  {activeTab === 'timeline' && (
                    <div className="space-y-6">
                       <h3 className="text-lg font-black uppercase italic">Past 7 Days Activity</h3>
                       <div className="relative pl-8 space-y-8 before:content-[''] before:absolute before:left-[11px] before:top-2 before:bottom-2 before:w-0.5 before:bg-gray-800">
                          {customerHistory.map((h) => (
                            <div key={h.id} className="relative">
                               <div className={`absolute -left-[30px] w-4 h-4 rounded-full border-4 border-[#111] ${h.is_fraud ? 'bg-red-500' : 'bg-green-500'}`} />
                               <div className="bg-black/40 border border-gray-800 p-5 rounded-2xl flex justify-between items-center group hover:border-gray-600 transition-all cursor-default">
                                  <div>
                                     <div className="flex items-center space-x-3 mb-1">
                                        <span className="text-sm font-black">₹{h.amount.toLocaleString()} to {h.merchant_name}</span>
                                        <span className={`text-[8px] font-black px-1.5 py-0.5 rounded ${h.is_fraud ? 'bg-red-900/40 text-red-400' : 'bg-green-900/40 text-green-400'}`}>
                                           {h.final_decision}
                                        </span>
                                     </div>
                                     <p className="text-[10px] text-gray-500 font-bold uppercase tracking-wider">{new Date(h.timestamp).toLocaleString()}</p>
                                  </div>
                                  <div className="text-right">
                                     <p className="text-[10px] text-gray-500 font-black mb-1 uppercase">Risk Index</p>
                                     <p className={`text-lg font-black ${(h.fusion_score || 0) > 70 ? 'text-red-500' : (h.fusion_score || 0) > 30 ? 'text-yellow-500' : 'text-green-500'}`}>
                                        {(h.fusion_score || 0).toFixed(0)}
                                     </p>
                                  </div>
                               </div>
                            </div>
                          ))}
                       </div>
                    </div>
                  )}
                </div>

                {/* Right Side: Verdict Action */}
                <div className="w-96 bg-black/40 p-8 flex flex-col">
                  <h3 className="text-sm font-black uppercase tracking-widest text-gray-400 mb-6">Analyst Workbench</h3>
                  
                  <div className="space-y-4 mb-8">
                     <p className="text-[10px] font-bold text-gray-500 uppercase">Current Status</p>
                     <div className="flex items-center space-x-2 text-yellow-500 bg-yellow-500/10 border border-yellow-500/20 px-3 py-2 rounded-lg">
                        <Info size={14} />
                        <span className="text-xs font-black uppercase tracking-tighter">PENDING INVESTIGATION</span>
                     </div>
                  </div>

                  <div className="flex-1 space-y-4">
                     <p className="text-[10px] font-bold text-gray-500 uppercase">Resolution Report</p>
                     <textarea 
                        value={verdictNotes}
                        onChange={(e) => setVerdictNotes(e.target.value)}
                        placeholder="Provide detailed reasoning for this verdict..."
                        className="w-full h-full bg-[#181818] border border-gray-800 rounded-2xl p-4 text-xs outline-none focus:border-red-500 transition-all resize-none shadow-inner"
                     />
                  </div>

                  <div className="space-y-3 pt-6 mt-6 border-t border-gray-800">
                     <button 
                       onClick={() => handleVerdict('CONFIRM_FRAUD')}
                       disabled={submittingVerdict}
                       className="w-full bg-red-600 hover:bg-red-500 py-5 rounded-2xl font-black text-sm flex items-center justify-center space-x-3 transition-all shadow-xl shadow-red-900/20 active:scale-95"
                     >
                        <ShieldAlert size={18} />
                        <span>CONFIRM & BLACKLIST</span>
                     </button>
                     <button 
                       onClick={() => handleVerdict('FALSE_POSITIVE')}
                       disabled={submittingVerdict}
                       className="w-full bg-gray-800 hover:bg-gray-700 py-5 rounded-2xl font-black text-sm flex items-center justify-center space-x-3 transition-all active:scale-95"
                     >
                        <CheckCircle size={18} />
                        <span>DISMISS AS FALSE POSITIVE</span>
                     </button>
                  </div>
                </div>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
};

const ScoreBadge = ({ label, score, color }: any) => {
  const colors: any = {
    yellow: "text-yellow-500 border-yellow-900/30 bg-yellow-900/5",
    green: "text-green-500 border-green-900/30 bg-green-900/5",
    red: "text-red-500 border-red-900/30 bg-red-900/5",
    purple: "text-purple-500 border-purple-900/30 bg-purple-900/5",
    blue: "text-blue-500 border-blue-900/30 bg-blue-900/5",
    white: "text-white border-white/20 bg-white/5"
  };

  return (
    <div className={`p-4 rounded-xl border ${colors[color]} flex flex-col items-center justify-center`}>
      <span className="text-[9px] font-black uppercase opacity-50 mb-1">{label}</span>
      <span className="text-xl font-black tracking-tighter">{(score || 0).toFixed(0)}</span>
    </div>
  );
};

const StatCard = ({ title, value, icon, trend, color }: any) => {
  const colors: any = {
    blue: "text-blue-500 border-blue-900/30 bg-blue-900/5",
    red: "text-red-500 border-red-900/30 bg-red-900/5",
    yellow: "text-yellow-500 border-yellow-900/30 bg-yellow-900/5",
    green: "text-green-500 border-green-900/30 bg-green-900/5"
  };
  
  return (
    <div className={`p-5 rounded-2xl border ${colors[color]} relative overflow-hidden group hover:border-white/20 transition-all`}>
      <div className="flex justify-between items-start mb-4">
        <div className="p-2 bg-black/40 rounded-lg text-white">
          {icon}
        </div>
        <span className={`text-[10px] font-black ${trend.startsWith('+') ? 'text-red-400' : 'text-green-400'}`}>
          {trend}
        </span>
      </div>
      <h3 className="text-[10px] font-black uppercase tracking-widest text-gray-500 mb-1">{title}</h3>
      <p className="text-2xl font-black text-white">{value}</p>
    </div>
  );
};

const AgentBar = ({ label, value, color }: any) => {
  const barColors: any = {
    blue: "bg-blue-500",
    green: "bg-green-500",
    yellow: "bg-yellow-500",
    purple: "bg-purple-500",
    red: "bg-red-500"
  };

  return (
    <div className="space-y-2">
      <div className="flex justify-between items-center text-[10px] font-black uppercase tracking-wider">
        <span className="text-gray-400">{label} Accuracy</span>
        <span>{value}%</span>
      </div>
      <div className="w-full bg-gray-900 h-1.5 rounded-full overflow-hidden">
        <motion.div 
          initial={{ width: 0 }}
          animate={{ width: `${value}%` }}
          className={`h-full ${barColors[color]}`}
        />
      </div>
    </div>
  );
};

export default AnalystDashboard;
