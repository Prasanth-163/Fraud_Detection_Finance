import React, { useEffect, useState } from 'react';
import api from '../api';
import { useAuth } from '../context/AuthContext';

interface Transaction {
  id: string;
  amount: number;
  currency: string;
  is_fraud: boolean;
  confidence_score: number;
  reason: string;
  timestamp: string;
}

const Dashboard: React.FC = () => {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const { user, logout } = useAuth();

  useEffect(() => {
    const fetchTransactions = async () => {
      try {
        const response = await api.get('/transactions');
        setTransactions(response.data);
      } catch (err: any) {
        setError('Failed to fetch transactions');
      } finally {
        setLoading(false);
      }
    };

    fetchTransactions();
  }, []);

  return (
    <div className="dashboard">
      <header>
        <h1>Fraud Detection Dashboard</h1>
        <div className="user-info">
          <span>Welcome, {user}</span>
          <button onClick={logout}>Logout</button>
        </div>
      </header>

      <main>
        <h2>Recent Transactions</h2>
        {loading ? (
          <p>Loading transactions...</p>
        ) : error ? (
          <p className="error">{error}</p>
        ) : (
          <table className="transaction-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Amount</th>
                <th>Currency</th>
                <th>Status</th>
                <th>Confidence</th>
                <th>Reason</th>
              </tr>
            </thead>
            <tbody>
              {transactions.map((tx) => (
                <tr key={tx.id} className={tx.is_fraud ? 'fraudulent' : 'safe'}>
                  <td>{tx.id.substring(0, 8)}...</td>
                  <td>{tx.amount}</td>
                  <td>{tx.currency}</td>
                  <td>{tx.is_fraud ? '❌ Fraud' : '✅ Safe'}</td>
                  <td>{(tx.confidence_score * 100).toFixed(1)}%</td>
                  <td>{tx.reason}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </main>
    </div>
  );
};

export default Dashboard;
