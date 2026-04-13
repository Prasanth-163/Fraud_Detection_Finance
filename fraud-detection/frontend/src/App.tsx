import { BrowserRouter as Router, Routes, Route, Link, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import Login from './components/Login';
import Register from './components/Register';
import CustomerApp from './pages/CustomerApp';
import AnalystDashboard from './pages/AnalystDashboard';
import './App.css';

const Navigation = () => {
  const { isAuthenticated, logout, role } = useAuth();
  if (!isAuthenticated) return null;

  return (
    <nav className="bg-[#0a0a0a] border-b border-gray-800 p-4 flex justify-between items-center">
      <div className="flex items-center space-x-8">
        <div className="flex items-center space-x-2">
          <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center font-black text-white italic">J</div>
          <span className="font-black tracking-tighter text-xl">JATAYU</span>
        </div>
        <div className="flex space-x-6">
          {role === 'admin' ? (
            <Link to="/analyst" className="text-gray-300 hover:text-white font-bold transition-colors text-sm uppercase tracking-widest">Analyst Console</Link>
          ) : (
            <span className="text-gray-500 font-bold text-[10px] uppercase tracking-[0.3em]">Secure Banking Interface</span>
          )}
        </div>
      </div>
      <div className="flex items-center space-x-4">
        <span className="text-[10px] font-black px-2 py-1 rounded bg-gray-800 text-gray-400 uppercase tracking-widest border border-gray-700">
          Node: {role?.toUpperCase()}
        </span>
        <button 
          onClick={logout}
          className="text-xs text-red-500 font-bold hover:bg-red-500/10 px-3 py-1.5 rounded-lg border border-red-500/20 transition-all"
        >
          DISCONNECT
        </button>
      </div>
    </nav>
  );
};

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" />;
};

function AppContent() {
  const { role } = useAuth();
  
  return (
    <div className="min-h-screen bg-[#050505] text-white flex flex-col">
      <Navigation />
      <main className="flex-1 overflow-y-auto">
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route
            path="/"
            element={
              <ProtectedRoute>
                {role === 'admin' ? <Navigate to="/analyst" /> : <CustomerApp />}
              </ProtectedRoute>
            }
          />
          <Route
            path="/analyst"
            element={
              <ProtectedRoute>
                <AnalystDashboard />
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </main>
    </div>
  );
}

function App() {
  return (
    <AuthProvider>
      <Router>
        <AppContent />
      </Router>
    </AuthProvider>
  );
}

export default App;
