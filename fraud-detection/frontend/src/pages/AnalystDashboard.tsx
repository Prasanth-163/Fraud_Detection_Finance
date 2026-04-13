import React, { useState, useEffect, useMemo } from 'react';
import api from '../api';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, 
  AreaChart, Area
} from 'recharts';
import { 
  Activity, Shield, AlertOctagon, Zap, 
  Search, ShieldAlert, X, CheckCircle, User, Smartphone, Info, Network, History, Users, ChevronRight, Fingerprint
} from 'lucide-react';

const AnalystDashboard: React.FC = () => {
  const [transactions, setTransactions] = useState<any[]>([]);
  const [stats, setStats] = useState({ total: 0, fraud: 0, flagged: 0, avgLatency: 0 });
  const [loading, setLoading] = useState(true);
  const [selectedTxn, setSelectedTxn] = useState<any>(null);
  const [activeTab, setActiveTab] = useState<'pipeline' | 'users'>('pipeline');
  const [searchQuery, setSearchQuery] = useState('');
  const [auditUser, setAuditUser] = useState<string | null>(null);

  const fetchData = async () => {
    try {
      const response = await api.get('/api/transactions');
      const data = Array.isArray(response.data) ? response.data : [];
      setTransactions(data);
      
      const total = data.length;
      const fraud = data.filter((t: any) => t.final_decision === 'BLOCK').length;
      const flagged = data.filter((t: any) => t.final_decision === 'FLAG').length;
      const avgLatency = total > 0 ? data.reduce((acc: number, t: any) => acc + (t.processing_time_ms || 0), 0) / total : 0;
      setStats({ total, fraud, flagged, avgLatency: Math.round(avgLatency) });
    } catch (err) {
      console.error("Dashboard error:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  const filteredTransactions = useMemo(() => {
    let list = transactions;
    if (auditUser) {
      list = list.filter(t => t.customer_id === auditUser);
    }
    if (searchQuery) {
      list = list.filter(t => 
        t.customer_id?.toLowerCase().includes(searchQuery.toLowerCase()) || 
        t.merchant_name?.toLowerCase().includes(searchQuery.toLowerCase())
      );
    }
    return list;
  }, [transactions, searchQuery, auditUser]);

  const userStats = useMemo(() => {
    const users: Record<string, any> = {};
    transactions.forEach(t => {
      const uid = t.customer_id || 'Unknown';
      if (!users[uid]) users[uid] = { id: uid, count: 0, total: 0, fraud: 0, lastSeen: t.timestamp };
      users[uid].count += 1;
      users[uid].total += t.amount || 0;
      if (t.final_decision === 'BLOCK') users[uid].fraud += 1;
      if (new Date(t.timestamp) > new Date(users[uid].lastSeen)) users[uid].lastSeen = t.timestamp;
    });
    return Object.values(users).sort((a, b) => b.count - a.count);
  }, [transactions]);

  const chartData = transactions.slice(0, 20).reverse().map((t, i) => ({
    name: i, score: t.fusion_score || 0
  }));

  if (loading) return (
    <div className="min-h-screen bg-[#050505] flex flex-col items-center justify-center text-white">
       <div className="w-16 h-16 border-4 border-red-600/20 border-t-red-600 rounded-full animate-spin mb-6" />
       <p className="font-black tracking-[0.5em] uppercase text-xs animate-pulse">Initializing Analyst Console</p>
    </div>
  );

  return (
    <div className="min-h-screen bg-[#050505] text-gray-100 p-8 font-sans">
      <header className="mb-10 flex justify-between items-end">
        <div>
          <div className="flex items-center space-x-2 mb-2">
            <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse" />
            <span className="text-[10px] font-black tracking-[0.3em] text-gray-500 uppercase italic">Active Node: IND-MUM-01</span>
          </div>
          <h1 className="text-5xl font-black text-white tracking-tighter italic">JATAYU <span className="text-red-600 not-italic font-light opacity-50">/</span> ANALYST</h1>
        </div>
        
        <div className="flex space-x-4 items-center">
          <div className="bg-[#111] border border-gray-800 rounded-2xl flex p-1 shadow-inner">
             <button onClick={() => { setActiveTab('pipeline'); setAuditUser(null); }} className={`px-6 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all ${activeTab === 'pipeline' && !auditUser ? 'bg-red-600 text-white shadow-lg' : 'text-gray-500 hover:text-white'}`}>Global Pipeline</button>
             <button onClick={() => setActiveTab('users')} className={`px-6 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all ${activeTab === 'users' || auditUser ? 'bg-red-600 text-white shadow-lg' : 'text-gray-500 hover:text-white'}`}>User Intelligence</button>
          </div>
          <button className="p-3 bg-red-600 hover:bg-red-500 rounded-2xl shadow-lg shadow-red-900/20 transition-all active:scale-95"><ShieldAlert size={20}/></button>
        </div>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 mb-10">
         <MetricCard title="System Throughput" value={stats.total} icon={<Activity size={18} />} color="blue" />
         <MetricCard title="Threats Blocked" value={stats.fraud} icon={<AlertOctagon size={18} />} color="red" />
         <MetricCard title="Elevated Risks" value={stats.flagged} icon={<Shield size={18} />} color="yellow" />
         <MetricCard title="Avg Latency" value={`${stats.avgLatency}ms`} icon={<Zap size={18} />} color="green" />
      </div>

      {activeTab === 'pipeline' ? (
        <div className="space-y-6">
           <div className="bg-[#0A0A0A] border border-gray-800 rounded-3xl overflow-hidden shadow-2xl">
              <div className="p-8 border-b border-gray-800 flex justify-between items-center bg-black/20">
                 <div className="flex items-center space-x-4">
                    <h3 className="text-lg font-black uppercase tracking-tighter">Live Transaction Flow</h3>
                    {auditUser && (
                       <div className="bg-red-600/10 border border-red-500/30 px-3 py-1 rounded-lg flex items-center space-x-2">
                          <User size={12} className="text-red-500" />
                          <span className="text-[10px] font-black uppercase text-red-400">Filtering: User_{auditUser.substring(0,8)}</span>
                          <button onClick={() => setAuditUser(null)}><X size={12} className="text-red-500 hover:text-white" /></button>
                       </div>
                    )}
                 </div>
                 <div className="relative">
                    <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-600" size={16} />
                    <input 
                       type="text" 
                       placeholder="Search Trace ID or Merchant..." 
                       value={searchQuery}
                       onChange={(e) => setSearchQuery(e.target.value)}
                       className="bg-black/40 border border-gray-800 pl-12 pr-6 py-3 rounded-2xl text-xs outline-none focus:border-red-600 transition-all w-80 font-bold"
                    />
                 </div>
              </div>
              <div className="overflow-x-auto">
                 <table className="w-full text-left border-collapse">
                    <thead>
                       <tr className="text-[10px] uppercase font-black tracking-widest text-gray-500 bg-black/40 border-b border-gray-800">
                          <th className="px-8 py-5">Verification</th>
                          <th className="px-8 py-5">Identity Source</th>
                          <th className="px-8 py-5">Destination</th>
                          <th className="px-8 py-5 text-center">Risk Index</th>
                          <th className="px-8 py-5">Behavioral Reason</th>
                          <th className="px-8 py-5 text-right">Amount</th>
                       </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-800/50">
                       {filteredTransactions.map((txn) => (
                         <tr key={txn.id} onClick={() => setSelectedTxn(txn)} className="hover:bg-red-600/[0.03] cursor-pointer transition-all group">
                            <td className="px-8 py-6">
                               <div className="flex items-center space-x-3">
                                  <div className={`w-2.5 h-2.5 rounded-full ${txn.final_decision === 'BLOCK' ? 'bg-red-500 shadow-[0_0_12px_rgba(239,68,68,0.6)]' : txn.final_decision === 'FLAG' ? 'bg-yellow-500' : 'bg-green-500 shadow-[0_0_12px_rgba(34,197,94,0.4)]'}`} />
                                  <span className="text-[10px] font-black uppercase tracking-tighter opacity-70">{txn.final_decision}</span>
                               </div>
                            </td>
                            <td className="px-8 py-6">
                               <div className="font-black text-sm uppercase tracking-tighter">User_{txn.customer_id?.substring(0,8)}</div>
                               <div className="text-[9px] text-gray-600 font-bold uppercase mt-0.5">{txn.channel} <span className="opacity-30">|</span> Trace_{txn.id?.substring(0,6)}</div>
                            </td>
                            <td className="px-8 py-6">
                               <div className="font-bold text-sm text-gray-300 uppercase">{txn.merchant_name || "Direct Transfer"}</div>
                               <div className="text-[9px] text-gray-600 font-black uppercase">{new Date(txn.timestamp).toLocaleTimeString()}</div>
                            </td>
                            <td className="px-8 py-6 text-center">
                               <div className="inline-block px-3 py-1 rounded-lg bg-black border border-gray-800">
                                  <span className={`text-xs font-black ${(txn.fusion_score || 0) > 70 ? 'text-red-500' : (txn.fusion_score || 0) > 30 ? 'text-yellow-500' : 'text-green-500'}`}>{(txn.fusion_score || 0).toFixed(0)}%</span>
                               </div>
                            </td>
                            <td className="px-8 py-6">
                               <p className="text-xs text-gray-500 italic max-w-sm line-clamp-1 group-hover:text-gray-300 transition-colors">"{txn.decision_reason}"</p>
                            </td>
                            <td className="px-8 py-6 text-right font-black text-lg tracking-tighter italic">
                               ₹{txn.amount?.toLocaleString()}
                            </td>
                         </tr>
                       ))}
                    </tbody>
                 </table>
                 {filteredTransactions.length === 0 && <div className="py-20 text-center font-black text-gray-700 uppercase tracking-[0.5em] italic">No Traces Detected</div>}
              </div>
           </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
           {userStats.map((u: any) => (
             <div 
              key={u.id} 
              onClick={() => { setAuditUser(u.id); setActiveTab('pipeline'); }}
              className="bg-[#0A0A0A] border border-gray-800 p-8 rounded-[2rem] hover:border-red-600/50 transition-all cursor-pointer group shadow-2xl relative overflow-hidden"
             >
                <div className="absolute top-0 right-0 p-8 opacity-[0.02] group-hover:opacity-[0.05] transition-all">
                   <Fingerprint size={120} />
                </div>
                <div className="flex justify-between items-start mb-8">
                   <div className="p-4 bg-red-600/10 text-red-500 rounded-2xl group-hover:bg-red-600 group-hover:text-white transition-all"><Users size={24} /></div>
                   <div className="text-right">
                      <p className="text-[10px] font-black text-gray-600 uppercase tracking-widest mb-1">Status</p>
                      <div className={`flex items-center space-x-2 px-3 py-1 rounded-full border ${u.fraud > 0 ? 'border-yellow-500/30 text-yellow-500 bg-yellow-500/5' : 'border-green-500/30 text-green-500 bg-green-500/5'}`}>
                         <div className={`w-1.5 h-1.5 rounded-full ${u.fraud > 0 ? 'bg-yellow-500' : 'bg-green-500'}`} />
                         <span className="text-[9px] font-black uppercase">{u.fraud > 0 ? 'AT RISK' : 'SECURE'}</span>
                      </div>
                   </div>
                </div>
                <h3 className="font-black text-2xl mb-1 uppercase tracking-tighter italic">Identity_{u.id.substring(0,8)}</h3>
                <p className="text-[10px] text-gray-500 font-bold uppercase tracking-widest mb-8">Node Identifier: {u.id}</p>
                
                <div className="grid grid-cols-2 gap-6 pt-6 border-t border-gray-800/50">
                   <div>
                      <p className="text-[9px] font-black text-gray-600 uppercase tracking-widest mb-1">Transactions</p>
                      <p className="text-2xl font-black italic">{u.count}</p>
                   </div>
                   <div>
                      <p className="text-[9px] font-black text-gray-600 uppercase tracking-widest mb-1">Total Impact</p>
                      <p className="text-2xl font-black italic text-red-600">₹{u.total.toLocaleString()}</p>
                   </div>
                </div>
                <div className="mt-6 flex items-center text-[10px] font-black text-red-500 uppercase tracking-widest opacity-0 group-hover:opacity-100 transition-all">
                   <span>Launch User Audit</span>
                   <ChevronRight size={14} className="ml-1" />
                </div>
             </div>
           ))}
        </div>
      )}

      {/* Forensic Report Modal */}
      <AnimatePresence>
        {selectedTxn && (
          <div className="fixed inset-0 z-[100] flex items-center justify-center p-6 bg-black/95 backdrop-blur-md">
            <motion.div 
              initial={{ scale: 0.95, opacity: 0 }} 
              animate={{ scale: 1, opacity: 1 }} 
              className="bg-[#0A0A0A] border border-gray-800 w-full max-w-4xl rounded-[3rem] p-12 overflow-hidden shadow-2xl relative"
            >
               <button onClick={() => setSelectedTxn(null)} className="absolute top-8 right-8 p-3 hover:bg-white/5 rounded-full transition-all border border-gray-800"><X size={24}/></button>
               
               <div className="flex items-center space-x-4 mb-10">
                  <div className={`p-4 rounded-2xl ${selectedTxn.final_decision === 'BLOCK' ? 'bg-red-600' : 'bg-green-600'}`}>
                     <Shield size={32} className="text-white" />
                  </div>
                  <div>
                     <h2 className="text-3xl font-black tracking-tighter uppercase italic">Forensic Analysis: Trace_{selectedTxn.id?.substring(0,8)}</h2>
                     <p className="text-[10px] font-black text-gray-500 uppercase tracking-[0.3em]">Temporal Marker: {new Date(selectedTxn.timestamp).toLocaleString()}</p>
                  </div>
               </div>

               <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                  <div className="lg:col-span-2 space-y-8">
                     <div className="bg-black/40 p-8 rounded-[2rem] border border-gray-800 relative overflow-hidden">
                        <div className="absolute top-0 left-0 w-1 h-full bg-red-600" />
                        <p className="text-[10px] font-black text-red-500 uppercase mb-4 tracking-[0.2em]">Fusion Result & Decision Logic</p>
                        <p className="text-2xl font-bold italic leading-relaxed text-gray-200">"{selectedTxn.decision_reason}"</p>
                     </div>

                     <div className="grid grid-cols-3 gap-4">
                        <AgentScore label="Velocity" score={selectedTxn.velocity_score} />
                        <AgentScore label="Behavior" score={selectedTxn.behavior_score} />
                        <AgentScore label="LLM Scam" score={selectedTxn.scam_score} />
                        <AgentScore label="Graph" score={selectedTxn.graph_score} />
                        <AgentScore label="ATO" score={selectedTxn.ato_score} />
                        <AgentScore label="Overall" score={selectedTxn.fusion_score} highlight />
                     </div>
                  </div>

                  <div className="bg-[#111] p-8 rounded-[2rem] border border-gray-800 space-y-8">
                     <div>
                        <p className="text-[10px] font-black text-gray-500 uppercase tracking-widest mb-4">Network Context</p>
                        <div className="space-y-4">
                           <ContextItem icon={<User size={14}/>} label="Source ID" value={`User_${selectedTxn.customer_id?.substring(0,8)}`} />
                           <ContextItem icon={<Smartphone size={14}/>} label="Hardware" value={`DVC_${selectedTxn.device_id?.substring(0,8)}`} />
                           <ContextItem icon={<Network size={14}/>} label="Receiver" value={`UPI_${selectedTxn.receiver_id?.substring(0,8)}`} />
                        </div>
                     </div>
                     <div className="pt-8 border-t border-gray-800">
                        <p className="text-[10px] font-black text-gray-500 uppercase tracking-widest mb-4">Engine Metrics</p>
                        <div className="flex justify-between items-center">
                           <span className="text-[10px] font-black text-gray-600">PROCESSING TIME</span>
                           <span className="text-xl font-black italic">{selectedTxn.processing_time_ms}ms</span>
                        </div>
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

const MetricCard = ({ title, value, icon, color }: any) => {
  const colors: any = { 
    blue: "border-blue-900/30 text-blue-500 bg-blue-900/5", 
    red: "border-red-900/30 text-red-500 bg-red-900/5", 
    yellow: "border-yellow-900/30 text-yellow-500 bg-yellow-900/5", 
    green: "border-green-900/30 text-green-500 bg-green-900/5" 
  };
  return (
    <div className={`p-6 rounded-[1.5rem] border ${colors[color]} bg-[#0A0A0A] shadow-xl relative overflow-hidden group`}>
      <div className="flex justify-between items-start mb-4">
         <div className="p-3 bg-black/40 rounded-xl">{icon}</div>
         <div className="w-1 h-8 bg-current opacity-20 rounded-full" />
      </div>
      <h3 className="text-[10px] font-black uppercase tracking-widest text-gray-600 mb-1">{title}</h3>
      <p className="text-3xl font-black text-white italic">{value}</p>
    </div>
  );
};

const AgentScore = ({ label, score, highlight }: any) => (
  <div className={`p-5 rounded-2xl border ${highlight ? 'border-red-600/50 bg-red-600/5' : 'border-gray-800 bg-black/20'} text-center group hover:border-gray-600 transition-all`}>
    <p className={`text-[8px] font-black uppercase mb-2 tracking-widest ${highlight ? 'text-red-500' : 'text-gray-600'}`}>{label}</p>
    <p className={`text-2xl font-black italic tracking-tighter ${highlight ? 'text-white' : 'text-gray-300'}`}>{(score || 0).toFixed(0)}</p>
  </div>
);

const ContextItem = ({ icon, label, value }: any) => (
  <div className="flex items-center justify-between">
     <div className="flex items-center space-x-2 text-gray-500">
        {icon}
        <span className="text-[9px] font-black uppercase">{label}</span>
     </div>
     <span className="text-[10px] font-bold text-gray-300 font-mono">{value}</span>
  </div>
);

export default AnalystDashboard;
