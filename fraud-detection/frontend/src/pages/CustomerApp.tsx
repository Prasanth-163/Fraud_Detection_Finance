import React, { useState, useEffect } from 'react';
import api from '../api';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  CreditCard, Send, ShieldCheck, AlertTriangle, XCircle, 
  KeyRound, Wallet, History, TrendingUp, Info, ChevronRight, Zap
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import FraudAwareness from '../components/FraudAwareness';

const CustomerApp: React.FC = () => {
  const { customerId, user } = useAuth();
  const [activeTab, setActiveTab] = useState<'pay' | 'history'>('pay');
  const [amount, setAmount] = useState('');
  const [merchant, setMerchant] = useState('');
  const [receiverUpi, setReceiverUpi] = useState('');
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [otp, setOtp] = useState('');
  const [isOtpMode, setIsOtpMode] = useState(false);
  const [verifyingOtp, setVerifyingOtp] = useState(false);
  const [transactions, setTransactions] = useState<any[]>([]);
  const [context, setContext] = useState<any>(null);
  const [selectedTxn, setSelectedTxn] = useState<any>(null);

  // 1. Fetch valid context automatically (works for new users too)
  useEffect(() => {
    const fetchContext = async () => {
      const targetId = customerId || user; 
      if (!targetId) return;
      try {
        const res = await api.get(`/api/customer-context/${targetId}`);
        setContext(res.data);
      } catch (err) {
        console.error("Failed to fetch IDs:", err);
      }
    };
    fetchContext();
  }, [customerId, user]);

  const fetchMyTransactions = async () => {
    const targetId = context?.customer_id || customerId || user;
    if (!targetId) return;
    try {
      const response = await api.get(`/api/transactions/customer/${targetId}`);
      setTransactions(response.data);
    } catch (err) {
      console.error("Failed to fetch history:", err);
    }
  };

  useEffect(() => {
    if (context?.customer_id || customerId) {
      fetchMyTransactions();
    }
  }, [context, customerId]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!context?.device_id) {
       alert("Security engine is initializing. Please try again in a moment.");
       return;
    }
    setLoading(true);
    setResult(null);
    setIsOtpMode(false);
    setOtp('');

    const transaction = {
      customer_id: context.customer_id || customerId || user,
      device_id: context.device_id,
      receiver_id: context.receiver_id,
      amount: parseFloat(amount),
      transaction_type: "UPI_PAYMENT",
      merchant_name: merchant || "P2P Transfer",
      merchant_category: "Transfer",
      channel: "MOBILE_APP",
      transaction_notes: "Regular payment",
      latitude: 19.076,
      longitude: 72.877,
      timestamp: new Date().toISOString()
    };

    try {
      const response = await api.post('/api/transaction', transaction);
      setResult(response.data);
      if (response.data.decision === 'OTP') {
        setIsOtpMode(true);
      }
      fetchMyTransactions();
    } catch (err: any) {
      alert("Payment Error: " + (err.response?.data?.detail || "System Busy"));
    } finally {
      setLoading(false);
    }
  };

  const handleVerifyOtp = async (e: React.FormEvent) => {
    e.preventDefault();
    setVerifyingOtp(true);
    try {
      const response = await api.post('/api/verify-otp', {
        transaction_id: result.transaction_id,
        otp: otp
      });
      if (response.data.status === 'success') {
        setResult({ ...result, decision: 'ALLOW', reason: 'OTP Verified. Authorized.' });
        setIsOtpMode(false);
        fetchMyTransactions();
      } else {
        alert("Invalid OTP. Try 123456");
      }
    } catch (err: any) {
      alert("Verification Failed");
    } finally {
      setVerifyingOtp(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#050505] text-white p-6 lg:p-10 font-sans">
      <div className="max-w-7xl mx-auto space-y-10">
        <header className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
          <div>
            <h1 className="text-4xl font-black tracking-tight uppercase italic">
              Welcome, <span className="text-blue-500">{user}</span>
            </h1>
            <div className="flex items-center space-x-4 mt-4">
               <button 
                onClick={() => setActiveTab('pay')}
                className={`px-6 py-2.5 rounded-xl text-xs font-black uppercase tracking-widest transition-all border ${activeTab === 'pay' ? 'bg-blue-600 border-blue-500 shadow-lg shadow-blue-900/20' : 'bg-transparent border-gray-800 text-gray-500 hover:text-white'}`}
               >
                 Secure Pay
               </button>
               <button 
                onClick={() => setActiveTab('history')}
                className={`px-6 py-2.5 rounded-xl text-xs font-black uppercase tracking-widest transition-all border ${activeTab === 'history' ? 'bg-blue-600 border-blue-500 shadow-lg shadow-blue-900/20' : 'bg-transparent border-gray-800 text-gray-500 hover:text-white'}`}
               >
                 My Activity
               </button>
            </div>
          </div>
          <div className="flex gap-4">
             <div className="bg-[#111] border border-gray-800 p-5 rounded-2xl flex items-center space-x-4 shadow-xl">
                <div className="p-3 bg-blue-600/10 rounded-xl"><Wallet size={24} className="text-blue-500" /></div>
                <div>
                   <p className="text-[10px] font-black text-gray-500 uppercase tracking-widest">Available Credit</p>
                   <p className="text-2xl font-black tracking-tighter">₹42,500</p>
                </div>
             </div>
             <div className="bg-[#111] border border-gray-800 p-5 rounded-2xl flex items-center space-x-4 shadow-xl">
                <div className="p-3 bg-green-600/10 rounded-xl"><ShieldCheck size={24} className="text-green-500" /></div>
                <div>
                   <p className="text-[10px] font-black text-gray-500 uppercase tracking-widest">Trust Rating</p>
                   <p className="text-2xl font-black text-green-500 tracking-tighter">SECURE</p>
                </div>
             </div>
          </div>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2 space-y-8">
             {activeTab === 'pay' ? (
                <div className="bg-[#111] border border-gray-800 rounded-3xl p-10 shadow-2xl relative overflow-hidden">
                   <div className="absolute top-0 right-0 p-10 opacity-[0.03] pointer-events-none">
                      <Zap size={200} />
                   </div>
                   
                   <h2 className="text-sm font-black uppercase tracking-[0.3em] text-gray-400 mb-10 flex items-center gap-2">
                      <CreditCard size={18} className="text-blue-500" />
                      Jatayu Unified Payment Interface
                   </h2>

                   {!isOtpMode ? (
                     <form onSubmit={handleSubmit} className="space-y-8">
                        <div className="space-y-2">
                          <label className="text-[10px] uppercase font-black text-gray-500 tracking-[0.2em] ml-1">Transfer Amount</label>
                          <div className="relative">
                             <span className="absolute left-6 top-1/2 -translate-y-1/2 text-3xl font-black text-gray-600">₹</span>
                             <input 
                                type="number" 
                                value={amount}
                                onChange={(e) => setAmount(e.target.value)}
                                className="w-full bg-[#181818] border-2 border-transparent focus:border-blue-500 rounded-2xl py-8 pl-14 pr-8 text-5xl font-black outline-none transition-all"
                                placeholder="0.00"
                                required
                             />
                          </div>
                        </div>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                          <div className="space-y-2">
                            <label className="text-[10px] uppercase font-black text-gray-500 tracking-[0.2em] ml-1">Recipient VPA</label>
                            <input 
                              type="text" 
                              value={receiverUpi}
                              onChange={(e) => setReceiverUpi(e.target.value)}
                              className="w-full bg-[#181818] border border-gray-800 rounded-xl p-5 text-sm font-bold outline-none focus:border-blue-500"
                              placeholder="identity@upi"
                              required
                            />
                          </div>
                          <div className="space-y-2">
                            <label className="text-[10px] uppercase font-black text-gray-500 tracking-[0.2em] ml-1">Merchant/Payee</label>
                            <input 
                              type="text" 
                              value={merchant}
                              onChange={(e) => setMerchant(e.target.value)}
                              className="w-full bg-[#181818] border border-gray-800 rounded-xl p-5 text-sm font-bold outline-none focus:border-blue-500"
                              placeholder="Optional Merchant Name"
                            />
                          </div>
                        </div>
                        <button 
                          type="submit" 
                          disabled={loading}
                          className="w-full py-6 rounded-2xl font-black text-xl bg-blue-600 hover:bg-blue-500 transition-all shadow-2xl active:scale-95 flex items-center justify-center gap-3 disabled:bg-gray-800"
                        >
                          {loading ? (
                             <div className="w-6 h-6 border-4 border-white/20 border-t-white rounded-full animate-spin" />
                          ) : (
                             <>
                                <ShieldCheck size={24} />
                                <span>SECURE AUTHORIZATION</span>
                             </>
                          )}
                        </button>
                     </form>
                   ) : (
                     <div className="space-y-8 py-10 text-center bg-black/40 rounded-3xl border border-yellow-500/20">
                        <KeyRound size={60} className="mx-auto text-yellow-500 animate-pulse mb-4" />
                        <h2 className="text-3xl font-black uppercase italic tracking-tighter">MFA Required</h2>
                        <p className="text-gray-500 text-sm font-bold">Unusual activity detected. Confirm identity via OTP.</p>
                        <form onSubmit={handleVerifyOtp} className="max-w-xs mx-auto space-y-6">
                           <input 
                              type="text" 
                              maxLength={6}
                              value={otp}
                              onChange={(e) => setOtp(e.target.value)}
                              className="w-full bg-[#181818] border-2 border-yellow-500 rounded-2xl py-6 text-center text-5xl font-black tracking-[0.5em] outline-none"
                              placeholder="000000"
                           />
                           <button type="submit" disabled={verifyingOtp} className="w-full py-5 rounded-2xl font-black text-lg bg-yellow-500 text-black hover:bg-yellow-400 transition-all">
                              {verifyingOtp ? "VERIFYING..." : "CONFIRM IDENTITY"}
                           </button>
                        </form>
                     </div>
                   )}

                   <AnimatePresence>
                     {result && !isOtpMode && (
                       <motion.div 
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        className={`mt-10 p-8 rounded-3xl border ${result.decision === 'BLOCK' ? 'bg-red-900/10 border-red-500/50' : 'bg-green-900/10 border-green-500/50'}`}
                       >
                          <div className="flex items-center space-x-4 mb-4">
                             <div className={`p-3 rounded-full ${result.decision === 'BLOCK' ? 'bg-red-500' : 'bg-green-500'}`}>
                                {result.decision === 'BLOCK' ? <XCircle size={24} className="text-white" /> : <ShieldCheck size={24} className="text-white" />}
                             </div>
                             <h3 className="text-2xl font-black italic uppercase tracking-tighter">Decision: {result.decision}</h3>
                          </div>
                          <p className="text-lg font-bold text-gray-300 italic mb-4">"{result.reason}"</p>
                          <div className="flex flex-wrap gap-2">
                             {result.agents_triggered?.map((a: string) => (
                               <span key={a} className="px-3 py-1 bg-black/40 border border-white/10 rounded-lg text-[10px] font-black uppercase text-gray-500">{a.replace('_', ' ')}</span>
                             ))}
                          </div>
                       </motion.div>
                     )}
                   </AnimatePresence>
                </div>
             ) : (
                <div className="bg-[#111] border border-gray-800 rounded-3xl overflow-hidden shadow-2xl">
                   <div className="p-8 border-b border-gray-800 flex justify-between items-center">
                      <div>
                         <h2 className="text-xl font-black uppercase tracking-tighter flex items-center gap-2">
                            <History size={20} className="text-blue-500" />
                            Identity Ledger
                         </h2>
                         <p className="text-[10px] text-gray-500 font-bold uppercase tracking-widest mt-1">Immutable audit of your financial behavior</p>
                      </div>
                      <button onClick={fetchMyTransactions} className="p-3 hover:bg-white/5 rounded-xl transition-all border border-gray-800"><TrendingUp size={18} className="text-gray-500" /></button>
                   </div>
                   <div className="p-6 space-y-4 max-h-[650px] overflow-y-auto custom-scrollbar">
                      {transactions.map((t) => (
                        <div 
                          key={t.id} 
                          onClick={() => setSelectedTxn(t)}
                          className={`flex justify-between items-center p-6 bg-black/40 border rounded-3xl transition-all cursor-pointer hover:scale-[1.01] ${selectedTxn?.id === t.id ? 'border-blue-500 bg-blue-900/5' : 'border-gray-800 hover:border-gray-600'}`}
                        >
                           <div className="flex items-center space-x-5">
                              <div className={`w-12 h-12 rounded-2xl flex items-center justify-center ${t.final_decision === 'BLOCK' ? 'bg-red-500/10 text-red-500' : 'bg-green-500/10 text-green-500'}`}>
                                 {t.final_decision === 'BLOCK' ? <AlertTriangle size={24} /> : <ShieldCheck size={24} />}
                              </div>
                              <div>
                                 <p className="font-black text-lg tracking-tight uppercase italic">{t.merchant_name || "P2P Transfer"}</p>
                                 <p className="text-[10px] text-gray-500 font-black uppercase tracking-widest">{new Date(t.timestamp).toLocaleString()}</p>
                              </div>
                           </div>
                           <div className="text-right">
                              <p className="font-black text-xl tracking-tighter italic">₹{t.amount.toLocaleString()}</p>
                              <div className="flex items-center justify-end gap-1 mt-1">
                                 <span className={`text-[9px] font-black uppercase ${t.final_decision === 'BLOCK' ? 'text-red-500' : 'text-green-500'}`}>{t.final_decision}</span>
                                 <ChevronRight size={12} className="text-gray-700" />
                              </div>
                           </div>
                        </div>
                      ))}
                      {transactions.length === 0 && <p className="text-center py-20 text-gray-600 font-black italic uppercase tracking-widest border-2 border-dashed border-gray-900 rounded-3xl">Zero transactions detected for this profile.</p>}
                   </div>
                </div>
             )}
          </div>

          <div className="space-y-8">
             <FraudAwareness />
             
             <AnimatePresence>
                {selectedTxn && activeTab === 'history' && (
                   <motion.div 
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    className="bg-[#111] border border-blue-500/30 rounded-3xl p-8 shadow-2xl relative overflow-hidden"
                   >
                      <div className="absolute top-0 right-0 p-4"><Info size={40} className="opacity-10 text-blue-500" /></div>
                      <h3 className="text-[10px] font-black uppercase text-blue-400 tracking-[0.2em] mb-6">Security Forensic Deep-Dive</h3>
                      <div className="space-y-6">
                         <div className="space-y-1">
                            <p className="text-[10px] font-black text-gray-500 uppercase tracking-widest">Engine Verdict</p>
                            <p className="text-sm font-bold italic leading-relaxed text-gray-300">"{selectedTxn.decision_reason}"</p>
                         </div>
                         <div className="grid grid-cols-2 gap-4">
                            <div className="bg-black/40 p-4 rounded-2xl border border-gray-800">
                               <p className="text-[9px] font-black text-gray-600 uppercase mb-1 tracking-widest">Risk Level</p>
                               <p className="text-xl font-black tracking-tighter">{(selectedTxn.fusion_score || 0).toFixed(0)}%</p>
                            </div>
                            <div className="bg-black/40 p-4 rounded-2xl border border-gray-800">
                               <p className="text-[9px] font-black text-gray-600 uppercase mb-1 tracking-widest">Latency</p>
                               <p className="text-xl font-black tracking-tighter">{selectedTxn.processing_time_ms || 0}ms</p>
                            </div>
                         </div>
                         <div className="space-y-3">
                            <p className="text-[10px] font-black text-gray-500 uppercase tracking-widest">Agents Activated</p>
                            <div className="flex flex-wrap gap-2">
                               {selectedTxn.agents_triggered?.map((a: string) => (
                                 <span key={a} className="px-3 py-1.5 bg-blue-600/10 text-blue-400 rounded-xl text-[9px] font-black uppercase border border-blue-500/20">{a.replace('_agent', '')}</span>
                               ))}
                            </div>
                         </div>
                      </div>
                   </motion.div>
                )}
             </AnimatePresence>

             <div className="bg-gradient-to-br from-blue-900/10 to-black border border-blue-500/20 rounded-3xl p-8">
                <div className="flex items-center space-x-2 text-blue-400 mb-4">
                   <Zap size={18} className="fill-blue-400" />
                   <h3 className="text-[10px] font-black uppercase tracking-[0.3em]">Jatayu Node Status</h3>
                </div>
                <p className="text-xs text-gray-400 font-medium leading-relaxed">
                  "Your device <span className="text-white">{context?.device_id?.substring(0,8) || "GENERIC"}</span> is currently verified. All outgoing payments are protected by end-to-end behavioral analysis."
                </p>
             </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CustomerApp;
