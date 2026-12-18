import api from './api';

export const sendMessage = (message, sessionKey) =>
  api.post('/api/chat', { message, session_key: sessionKey || null }).then((r) => r.data);

export const getHistory = (sessionKey) =>
  api.get('/api/chat/history', { params: { session_key: sessionKey } }).then((r) => r.data);

export const clearHistory = (sessionKey) =>
  api.delete(`/api/chat/history/${encodeURIComponent(sessionKey)}`);
