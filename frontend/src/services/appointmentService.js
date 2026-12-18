import api from './api';

export const getAppointments = (params = {}) =>
  api.get('/api/appointments', { params }).then((r) => r.data);
export const getAppointment = (id) => api.get(`/api/appointments/${id}`).then((r) => r.data);
export const createAppointment = (data) => api.post('/api/appointments', data).then((r) => r.data);
export const updateAppointment = (id, data) =>
  api.put(`/api/appointments/${id}`, data).then((r) => r.data);
export const deleteAppointment = (id) => api.delete(`/api/appointments/${id}`);
