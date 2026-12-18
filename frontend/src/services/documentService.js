import api from './api';

export const getDocuments = () => api.get('/api/documents').then((r) => r.data);

export const uploadDocument = (file) => {
  const form = new FormData();
  form.append('file', file);
  return api.post('/api/documents/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }).then((r) => r.data);
};

export const reprocessDocument = (id) =>
  api.post(`/api/documents/${id}/reprocess`).then((r) => r.data);

export const deleteDocument = (id) => api.delete(`/api/documents/${id}`);
