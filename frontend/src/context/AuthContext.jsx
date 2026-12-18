import { createContext, useContext, useMemo, useState } from 'react';
import * as authService from '../services/authService';

const AuthContext = createContext(null);

const storedUser = () => {
  try {
    return JSON.parse(localStorage.getItem('mediflow_user') || 'null');
  } catch {
    return null;
  }
};

export function AuthProvider({ children }) {
  const [user, setUser] = useState(storedUser());
  const [token, setToken] = useState(localStorage.getItem('mediflow_token'));

  const login = async (username, password) => {
    const result = await authService.login(username, password);
    localStorage.setItem('mediflow_token', result.access_token);
    localStorage.setItem(
      'mediflow_user',
      JSON.stringify({ username, role: result.role, full_name: result.full_name }),
    );
    setToken(result.access_token);
    setUser({ username, role: result.role, full_name: result.full_name });
    return result;
  };

  const logout = async () => {
    try {
      await authService.logout();
    } finally {
      localStorage.removeItem('mediflow_token');
      localStorage.removeItem('mediflow_user');
      setToken(null);
      setUser(null);
    }
  };

  const value = useMemo(
    () => ({ user, token, isAuthenticated: Boolean(token), login, logout }),
    [user, token],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);
