import api from './api';

export const getDepartments = (params = {}) =>
  api.get('/api/departments', { params }).then((r) => r.data);
export const getDepartment = (id) => api.get(`/api/departments/${id}`).then((r) => r.data);
export const getDepartmentDoctors = (id) =>
  api.get(`/api/departments/${id}/doctors`).then((r) => r.data);
export const createDepartment = (data) => api.post('/api/departments', data).then((r) => r.data);
export const updateDepartment = (id, data) => api.put(`/api/departments/${id}`, data).then((r) => r.data);
export const deleteDepartment = (id) => api.delete(`/api/departments/${id}`);
