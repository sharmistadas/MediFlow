import api from './api';

export const login = (identifier, password, role = 'admin', rememberMe = false) =>
  api.post('/api/auth/login', {
    username: identifier,
    password,
    role,
    remember_me: rememberMe,
  }).then((r) => r.data);

export const getMe = () => api.get('/api/auth/me').then((r) => r.data);

export const logout = () => api.post('/api/auth/logout').then((r) => r.data);
