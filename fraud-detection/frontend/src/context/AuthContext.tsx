import React, { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';

interface AuthContextType {
  token: string | null;
  user: string | null;
  role: string | null;
  customerId: string | null;
  login: (token: string, username: string, role: string, customerId: string | null) => void;
  logout: () => void;
  isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'));
  const [user, setUser] = useState<string | null>(localStorage.getItem('user'));
  const [role, setRole] = useState<string | null>(localStorage.getItem('role'));
  const [customerId, setCustomerId] = useState<string | null>(localStorage.getItem('customerId'));

  useEffect(() => {
    if (token) {
      localStorage.setItem('token', token);
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    } else {
      localStorage.removeItem('token');
      delete axios.defaults.headers.common['Authorization'];
    }
  }, [token]);

  useEffect(() => {
    if (user) localStorage.setItem('user', user);
    else localStorage.removeItem('user');
  }, [user]);

  useEffect(() => {
    if (role) localStorage.setItem('role', role);
    else localStorage.removeItem('role');
  }, [role]);

  useEffect(() => {
    if (customerId) localStorage.setItem('customerId', customerId);
    else localStorage.removeItem('customerId');
  }, [customerId]);

  const login = (newToken: string, username: string, userRole: string, userCustomerId: string | null) => {
    setToken(newToken);
    setUser(username);
    setRole(userRole);
    setCustomerId(userCustomerId);
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    setRole(null);
    setCustomerId(null);
  };

  const isAuthenticated = !!token;

  return (
    <AuthContext.Provider value={{ token, user, role, customerId, login, logout, isAuthenticated }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
