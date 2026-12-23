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

  const login = async (identifier, password, role = 'admin', rememberMe = false) => {
    const result = await authService.login(identifier, password, role, rememberMe);
    const userData = {
      username: result.username || identifier,
      role: result.role,
      full_name: result.full_name,
      user_id: result.user_id,
    };
    localStorage.setItem('mediflow_token', result.access_token);
    localStorage.setItem('mediflow_user', JSON.stringify(userData));
    setToken(result.access_token);
    setUser(userData);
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
