import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ShieldAlert, ChevronRight, ChevronLeft, Info, ShieldCheck, XCircle } from 'lucide-react';

const scenarios = [
  {
    id: 1,
    title: "The KYC Expiry Scam",
    type: "Social Engineering",
    description: "You receive a message: 'Your bank KYC has expired. Pay ₹10 processing fee now to avoid account block.'",
    howItWorks: "The link leads to a fake site that captures your login credentials and OTP.",
    prevention: "Banks never ask for sensitive info via SMS. Always use the official bank app.",
    icon: <ShieldAlert className="text-red-500" size={24} />,
    color: "from-red-900/40 to-black"
  },
  {
    id: 2,
    title: "Mule Network Recruitment",
    type: "Money Laundering",
    description: "'Work from home! Earn ₹5000/day by just receiving and transferring funds.'",
    howItWorks: "Criminals use your account to 'clean' stolen money. You become a criminal accomplice (a 'mule').",
    prevention: "Never let strangers use your bank account. Legit jobs don't ask you to move money.",
    icon: <XCircle className="text-orange-500" size={24} />,
    color: "from-orange-900/40 to-black"
  },
  {
    id: 3,
    title: "The OTP Call Fraud",
    type: "Identity Theft",
    description: "A caller claims to be from the bank: 'I am helping you block a suspicious transaction. Share the OTP you just received.'",
    howItWorks: "The OTP is actually for a transaction THE SCAMMER is trying to make from YOUR account.",
    prevention: "NEVER share an OTP. Bank staff will NEVER ask for it over a call.",
    icon: <Info className="text-blue-500" size={24} />,
    color: "from-blue-900/40 to-black"
  },
  {
    id: 4,
    title: "Urgent Help (Impersonation)",
    type: "Relationship Scam",
    description: "A friend/relative messages from a new number: 'I'm in an emergency, send ₹10,000 to this UPI ID immediately!'",
    howItWorks: "The account is hacked or the number is spoofed. The money goes to a scammer.",
    prevention: "Always call the person on their known number to verify before sending any money.",
    icon: <ShieldCheck className="text-green-500" size={24} />,
    color: "from-green-900/40 to-black"
  }
];

const FraudAwareness: React.FC = () => {
  const [index, setIndex] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setIndex((prev) => (prev + 1) % scenarios.length);
    }, 15000); // Change every 15 seconds
    return () => clearInterval(timer);
  }, []);

  const next = () => setIndex((prev) => (prev + 1) % scenarios.length);
  const prev = () => setIndex((prev) => (prev - 1 + scenarios.length) % scenarios.length);

  const s = scenarios[index];

  return (
    <div className="bg-[#111] border border-gray-800 rounded-3xl overflow-hidden shadow-2xl h-full flex flex-col">
      <div className={`p-6 bg-gradient-to-br ${s.color} transition-all duration-700`}>
        <div className="flex justify-between items-center mb-6">
          <div className="flex items-center space-x-2">
            <div className="p-2 bg-black/40 rounded-lg">
              {s.icon}
            </div>
            <div>
              <span className="text-[10px] font-black uppercase tracking-widest text-gray-400">Security Awareness</span>
              <h3 className="text-xl font-black text-white leading-none">{s.title}</h3>
            </div>
          </div>
          <div className="flex space-x-1">
             <button onClick={prev} className="p-2 hover:bg-white/10 rounded-full transition-all text-gray-400 hover:text-white"><ChevronLeft size={20} /></button>
             <button onClick={next} className="p-2 hover:bg-white/10 rounded-full transition-all text-gray-400 hover:text-white"><ChevronRight size={20} /></button>
          </div>
        </div>

        <div className="space-y-4">
          <div key={s.id} className="space-y-4">
            <div className="bg-black/60 p-4 rounded-2xl border border-white/5 shadow-inner">
               <p className="text-sm font-bold text-red-400 mb-1 uppercase tracking-tighter">Scenario:</p>
               <p className="text-sm text-gray-200 italic leading-relaxed">"{s.description}"</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
               <div className="space-y-1">
                  <p className="text-[10px] font-black uppercase text-gray-500 tracking-widest">How it works</p>
                  <p className="text-[12px] text-gray-400 leading-tight">{s.howItWorks}</p>
               </div>
               <div className="space-y-1">
                  <p className="text-[10px] font-black uppercase text-green-500 tracking-widest">Prevention</p>
                  <p className="text-[12px] text-gray-400 leading-tight">{s.prevention}</p>
               </div>
            </div>
          </div>
        </div>
      </div>

      <div className="p-4 bg-black/20 flex justify-center space-x-2">
         {scenarios.map((_, i) => (
           <div 
            key={i} 
            className={`h-1 rounded-full transition-all duration-300 ${i === index ? 'w-8 bg-blue-600' : 'w-2 bg-gray-800'}`} 
           />
         ))}
      </div>
    </div>
  );
};

export default FraudAwareness;
