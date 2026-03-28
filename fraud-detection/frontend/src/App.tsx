import { BrowserRouter as Router, Routes, Route, Link, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import Login from './components/Login';
import Register from './components/Register';
import CustomerApp from './pages/CustomerApp';
import AnalystDashboard from './pages/AnalystDashboard';
import './App.css';

const Navigation = () => {
  const { isAuthenticated, logout } = useAuth();
  if (!isAuthenticated) return null;

  return (
    <nav className="bg-gray-900 border-b border-gray-800 p-4 flex justify-between items-center">
      <div className="flex space-x-6">
        <Link to="/" className="text-blue-400 font-bold hover:text-blue-300">Customer App</Link>
        <Link to="/analyst" className="text-gray-300 hover:text-white font-medium">Analyst Dashboard</Link>
      </div>
      <button 
        onClick={logout}
        className="text-xs text-gray-500 border border-gray-700 px-3 py-1 rounded hover:bg-gray-800"
      >
        Logout
      </button>
    </nav>
  );
};

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" />;
};

function AppContent() {
  return (
    <div className="min-h-screen bg-gray-950">
      <Navigation />
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <CustomerApp />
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
