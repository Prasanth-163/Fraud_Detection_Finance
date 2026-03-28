import React, { useState } from 'react';
import api from '../api';
import { motion, AnimatePresence } from 'framer-motion';
import { CreditCard, Send, ShieldCheck, AlertTriangle, XCircle, Smartphone, MapPin, Clock, KeyRound, CheckCircle2 } from 'lucide-react';
import Confetti from 'react-confetti';
import { useWindowSize } from 'react-use';

const CustomerApp: React.FC = () => {
  const [amount, setAmount] = useState('');
  const [merchant, setMerchant] = useState('');
  const [notes, setNotes] = useState('');
  const [receiverUpi, setReceiverUpi] = useState('');
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [otp, setOtp] = useState('');
  const [isOtpMode, setIsOtpMode] = useState(false);
  const [verifyingOtp, setVerifyingOtp] = useState(false);
  const { width, height } = useWindowSize();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);
    setIsOtpMode(false);
    setOtp('');

    const transaction = {
      customer_id: "5aa86e5c-7807-4302-8771-3ccf868ccc8d",
      device_id: "5f445ac6-4982-44b4-af10-fc9815db0c4e",
      receiver_id: "e93d4b49-df50-4bc1-ae27-e3a63e9ad693",
      amount: parseFloat(amount),
      transaction_type: "UPI_PAYMENT",
      merchant_name: merchant || "P2P Transfer",
      merchant_category: "Transfer",
      channel: "MOBILE_APP",
      transaction_notes: notes,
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
    } catch (err: any) {
      alert("System Error: " + (err.response?.data?.detail || "Connectivity issues"));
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
        setResult({
          ...result,
          decision: 'ALLOW',
          reason: 'OTP Verified successfully. Transaction Authorized.'
        });
        setIsOtpMode(false);
      } else {
        alert("Invalid OTP. Please try again. (Hint: 123456)");
      }
    } catch (err: any) {
      alert("Verification Error: " + (err.response?.data?.detail || "Connectivity issues"));
    } finally {
      setVerifyingOtp(false);
    }
  };

  return (
    <div className="min-h-[calc(100vh-64px)] bg-[#050505] text-white overflow-hidden relative">
      {result?.decision === 'ALLOW' && <Confetti width={width} height={height} recycle={false} numberOfPieces={200} gravity={0.1} />}
      
      {/* Background Glow */}
      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[600px] h-[300px] bg-blue-600/10 blur-[120px] rounded-full pointer-events-none" />

      <div className="max-w-xl mx-auto pt-12 px-6 relative z-10">
        <header className="mb-10 text-center">
          <motion.div 
            initial={{ scale: 0.8, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            className="inline-flex items-center justify-center w-16 h-16 bg-blue-600 rounded-2xl mb-4 shadow-lg shadow-blue-900/20"
          >
            <Send size={32} />
          </motion.div>
          <h1 className="text-4xl font-black tracking-tighter">JATAYU<span className="text-blue-500">PAY</span></h1>
          <p className="text-gray-500 mt-2 font-medium">Secure Autonomous Transaction Network</p>
        </header>

        <motion.div 
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          className="bg-[#111] border border-gray-800 rounded-3xl p-8 shadow-2xl overflow-hidden"
        >
          {!isOtpMode ? (
            <form onSubmit={handleSubmit} className="space-y-6">
              <div className="space-y-1">
                <label className="text-[10px] uppercase font-black text-gray-500 tracking-[0.2em] ml-1">Amount to send</label>
                <div className="relative">
                  <span className="absolute left-4 top-1/2 -translate-y-1/2 text-2xl font-bold text-gray-400">₹</span>
                  <input 
                    type="number" 
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                    className="w-full bg-[#181818] border-2 border-transparent focus:border-blue-500 rounded-2xl py-5 pl-10 pr-4 text-3xl font-black transition-all outline-none"
                    placeholder="0.00"
                    required
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-1">
                  <label className="text-[10px] uppercase font-black text-gray-500 tracking-[0.2em] ml-1">Recipient VPA</label>
                  <input 
                    type="text" 
                    value={receiverUpi}
                    onChange={(e) => setReceiverUpi(e.target.value)}
                    className="w-full bg-[#181818] border border-gray-800 rounded-xl p-4 text-sm focus:border-blue-500 outline-none"
                    placeholder="username@upi"
                    required
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-[10px] uppercase font-black text-gray-500 tracking-[0.2em] ml-1">Merchant/Business</label>
                  <input 
                    type="text" 
                    value={merchant}
                    onChange={(e) => setMerchant(e.target.value)}
                    className="w-full bg-[#181818] border border-gray-800 rounded-xl p-4 text-sm focus:border-blue-500 outline-none"
                    placeholder="e.g. Amazon"
                  />
                </div>
              </div>

              <div className="space-y-1">
                <label className="text-[10px] uppercase font-black text-gray-500 tracking-[0.2em] ml-1">Transaction Notes</label>
                <textarea 
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  className="w-full bg-[#181818] border border-gray-800 rounded-xl p-4 text-sm min-h-[80px] focus:border-blue-500 outline-none"
                  placeholder="Optional: Add context for analysis"
                />
              </div>

              <button 
                type="submit" 
                disabled={loading}
                className={`w-full py-5 rounded-2xl font-black text-lg shadow-xl transition-all flex items-center justify-center space-x-3 
                  ${loading ? 'bg-gray-800 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-500 hover:scale-[1.02] active:scale-[0.98]'}`}
              >
                {loading ? (
                  <div className="w-6 h-6 border-4 border-white/20 border-t-white rounded-full animate-spin" />
                ) : (
                  <>
                    <CreditCard size={20} />
                    <span>AUTHORIZE PAYMENT</span>
                  </>
                )}
              </button>
            </form>
          ) : (
            <motion.div 
              initial={{ x: 100, opacity: 0 }}
              animate={{ x: 0, opacity: 1 }}
              className="space-y-8 py-4"
            >
              <div className="text-center">
                <div className="inline-flex items-center justify-center w-20 h-20 bg-yellow-500/10 text-yellow-500 rounded-full mb-6 border border-yellow-500/20">
                  <KeyRound size={40} className="animate-pulse" />
                </div>
                <h2 className="text-3xl font-black tracking-tight">OTP VERIFICATION</h2>
                <p className="text-gray-400 mt-2">A security code has been sent to your device. Please enter it below to complete the transaction.</p>
              </div>

              <form onSubmit={handleVerifyOtp} className="space-y-6">
                <div className="space-y-1">
                  <label className="text-[10px] uppercase font-black text-gray-500 tracking-[0.2em] ml-1">Enter 6-digit code</label>
                  <input 
                    type="text" 
                    maxLength={6}
                    value={otp}
                    onChange={(e) => setOtp(e.target.value)}
                    className="w-full bg-[#181818] border-2 border-yellow-500/50 rounded-2xl py-5 text-center text-4xl font-black tracking-[0.5em] transition-all outline-none focus:border-yellow-500"
                    placeholder="000000"
                    required
                  />
                </div>

                <div className="flex space-x-3">
                   <button 
                    type="button"
                    onClick={() => setIsOtpMode(false)}
                    className="flex-1 py-4 rounded-xl font-bold bg-gray-800 text-gray-400 hover:bg-gray-700 transition-all"
                  >
                    CANCEL
                  </button>
                  <button 
                    type="submit" 
                    disabled={verifyingOtp || otp.length < 6}
                    className={`flex-[2] py-4 rounded-xl font-black text-lg transition-all flex items-center justify-center space-x-3 
                      ${verifyingOtp || otp.length < 6 ? 'bg-gray-800 cursor-not-allowed text-gray-600' : 'bg-yellow-500 text-black hover:bg-yellow-400'}`}
                  >
                    {verifyingOtp ? (
                      <div className="w-6 h-6 border-4 border-black/20 border-t-black rounded-full animate-spin" />
                    ) : (
                      <>
                        <CheckCircle2 size={20} />
                        <span>VERIFY & PAY</span>
                      </>
                    )}
                  </button>
                </div>
              </form>
              
              <div className="bg-yellow-900/10 border border-yellow-500/20 p-4 rounded-xl flex items-start space-x-3">
                 <AlertTriangle size={18} className="text-yellow-500 shrink-0 mt-0.5" />
                 <p className="text-[11px] text-yellow-500/80 leading-relaxed font-medium">
                   JATAYU detected unusual activity. This extra step ensures your account security.
                 </p>
              </div>
            </motion.div>
          )}

          <AnimatePresence>
            {result && !isOtpMode && (
              <motion.div 
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: 'auto', opacity: 1 }}
                className={`mt-8 overflow-hidden rounded-2xl border ${
                  result.decision === 'BLOCK' ? 'bg-red-900/10 border-red-500/50' : 
                  result.decision === 'FLAG' ? 'bg-yellow-900/10 border-yellow-500/50' : 
                  result.decision === 'OTP' ? 'bg-yellow-900/10 border-yellow-500/50' :
                  'bg-green-900/10 border-green-500/50'
                }`}
              >
                <div className="p-6">
                  <div className="flex items-center space-x-3 mb-4">
                    {result.decision === 'BLOCK' ? <XCircle className="text-red-500" /> : 
                     (result.decision === 'FLAG' || result.decision === 'OTP') ? <AlertTriangle className="text-yellow-500" /> : 
                     <ShieldCheck className="text-green-500" />}
                    <h3 className="text-xl font-black">DECISION: {result.decision}</h3>
                  </div>
                  
                  <div className="space-y-4">
                    <div className="bg-black/40 p-4 rounded-xl">
                      <p className="text-sm text-gray-300 leading-relaxed italic">"{result.reason}"</p>
                    </div>

                    <div className="flex flex-wrap gap-2">
                       {result.agents_triggered.map((agent: string) => (
                         <span key={agent} className="px-2 py-1 rounded-md bg-gray-800 text-[10px] font-bold text-gray-400 border border-gray-700">
                           {agent.replace('_', ' ').toUpperCase()}
                         </span>
                       ))}
                    </div>

                    <div className="grid grid-cols-3 gap-2 mt-4 text-[9px] text-gray-500 uppercase font-bold tracking-wider">
                      <div className="flex items-center space-x-1">
                        <Smartphone size={10} />
                        <span>Trusted Device</span>
                      </div>
                      <div className="flex items-center space-x-1">
                        <MapPin size={10} />
                        <span>Geo-Verified</span>
                      </div>
                      <div className="flex items-center space-x-1">
                        <Clock size={10} />
                        <span>Time Anomaly: Low</span>
                      </div>
                    </div>
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>
      </div>
    </div>
  );
};

export default CustomerApp;
