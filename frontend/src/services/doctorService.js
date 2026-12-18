import api from './api';

export const getDoctors = (params = {}) =>
  api.get('/api/doctors', { params }).then((r) => r.data);
export const getDoctor = (id) => api.get(`/api/doctors/${id}`).then((r) => r.data);
export const createDoctor = (data) => api.post('/api/doctors', data).then((r) => r.data);
export const updateDoctor = (id, data) => api.put(`/api/doctors/${id}`, data).then((r) => r.data);
export const deleteDoctor = (id) => api.delete(`/api/doctors/${id}`);
