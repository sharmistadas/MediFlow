import api from './api';

export const portal = {
  notifications: () => api.get('/api/portal/notifications').then((r) => r.data),
  readNotification: (id) => api.post(`/api/portal/notifications/${id}/read`).then((r) => r.data),

  adminStats: () => api.get('/api/portal/admin/stats').then((r) => r.data),
  adminStaff: () => api.get('/api/portal/admin/staff').then((r) => r.data),
  createStaff: (body) => api.post('/api/portal/admin/staff', body).then((r) => r.data),
  payments: () => api.get('/api/portal/admin/payments').then((r) => r.data),
  createPayment: (body) => api.post('/api/portal/admin/payments', body).then((r) => r.data),

  staffStats: () => api.get('/api/portal/staff/stats').then((r) => r.data),
  staffPatients: (search = '') => api.get('/api/portal/staff/patients', { params: { search } }).then((r) => r.data),
  registerPatient: (body) => api.post('/api/portal/staff/patients', body).then((r) => r.data),
  createScan: (body) => api.post('/api/portal/staff/scans', body).then((r) => r.data),
  scans: (patientId) => api.get('/api/portal/staff/scans', { params: patientId ? { patient_id: patientId } : {} }).then((r) => r.data),
  updateScan: (id, status) => api.patch(`/api/portal/staff/scans/${id}`, { status }).then((r) => r.data),

  availability: (doctorId) => api.get('/api/portal/availability', { params: doctorId ? { doctor_id: doctorId } : {} }).then((r) => r.data),
  saveAvailability: (body) => api.post('/api/portal/availability', body).then((r) => r.data),
  deleteAvailability: (id) => api.delete(`/api/portal/availability/${id}`).then((r) => r.data),

  emergencies: () => api.get('/api/portal/emergencies').then((r) => r.data),
  createEmergency: (body) => api.post('/api/portal/emergencies', body).then((r) => r.data),
  updateEmergency: (id, body) => api.patch(`/api/portal/emergencies/${id}`, body).then((r) => r.data),

  doctorStats: () => api.get('/api/portal/doctor/stats').then((r) => r.data),
  doctorPatients: (search) => api.get('/api/portal/doctor/patients', { params: search ? { search } : {} }).then((r) => r.data),
  doctorPatient: (id) => api.get(`/api/portal/doctor/patients/${id}`).then((r) => r.data),

  patientDashboard: () => api.get('/api/portal/patient/dashboard').then((r) => r.data),

  reports: (patientId) => api.get('/api/portal/reports', { params: patientId ? { patient_id: patientId } : {} }).then((r) => r.data),
  uploadReport: (form) => api.post('/api/portal/reports', form, { headers: { 'Content-Type': 'multipart/form-data' } }).then((r) => r.data),
  downloadReport: (id) => api.get(`/api/portal/reports/${id}/download`, { responseType: 'blob' }).then((r) => r.data),

  consultations: () => api.get('/api/portal/video-consultations').then((r) => r.data),
  createConsultation: (body) => api.post('/api/portal/video-consultations', body).then((r) => r.data),

  exportReport: (kind, format = 'pdf', patientId = null) => {
    const url = patientId
      ? `/api/reports-export/patient/${patientId}?format=${format}`
      : `/api/reports-export/${kind}?format=${format}`;
    return api.get(url, { responseType: 'blob' }).then((r) => r.data);
  },
};

export function downloadBlob(blob, filename) {
  const url = window.URL.createObjectURL(new Blob([blob]));
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}
