import axios from 'axios';

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

let redirecting = false;

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const isLoginCall = error.config?.url?.includes('/auth/login');
    if (error.response?.status === 401 && !isLoginCall && !redirecting) {
      redirecting = true;
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.replace('/login');
      setTimeout(() => { redirecting = false; }, 3000);
    }
    return Promise.reject(error);
  }
);

export default api;

export const authApi = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),
  register: (data: object) => api.post('/auth/register', data),
  me: () => api.get('/auth/me'),
};

export const patientsApi = {
  list: (search?: string) => api.get('/patients/', { params: { search } }),
  get: (id: number) => api.get(`/patients/${id}`),
  create: (data: object) => api.post('/patients/', data),
  update: (id: number, data: object) => api.put(`/patients/${id}`, data),
  delete: (id: number) => api.delete(`/patients/${id}`),
  stats: (id: number) => api.get(`/patients/${id}/stats`),
};

export const doctorsApi = {
  list: () => api.get('/doctors/'),
  get: (id: number) => api.get(`/doctors/${id}`),
  create: (data: object) => api.post('/doctors/', data),
  update: (id: number, data: object) => api.put(`/doctors/${id}`, data),
  availability: (id: number, date: string) =>
    api.get(`/doctors/${id}/availability`, { params: { check_date: date } }),
};

export const appointmentsApi = {
  list: (params?: object) => api.get('/appointments/', { params }),
  today: () => api.get('/appointments/today'),
  get: (id: number) => api.get(`/appointments/${id}`),
  create: (data: object) => api.post('/appointments/', data),
  update: (id: number, data: object) => api.put(`/appointments/${id}`, data),
  cancel: (id: number) => api.delete(`/appointments/${id}`),
  stats: () => api.get('/appointments/stats/overview'),
};

export const medicalRecordsApi = {
  listByPatient: (patientId: number) => api.get(`/medical-records/patient/${patientId}`),
  get: (id: number) => api.get(`/medical-records/${id}`),
  create: (data: object) => api.post('/medical-records/', data),
  update: (id: number, data: object) => api.put(`/medical-records/${id}`, data),
  delete: (id: number) => api.delete(`/medical-records/${id}`),
};

export const aiApi = {
  chat: (messages: object[]) => api.post('/ai/chat', { messages }),
  patientSummary: (patientId: number) =>
    api.post('/ai/patient-summary', { patient_id: patientId }),
};

export const callsApi = {
  status: () => api.get('/calls/status'),
  testCall: (phone: string, message: string) =>
    api.post('/calls/test', { phone, message }),
  callForAppointment: (appointmentId: number, phoneOverride?: string) =>
    api.post(`/calls/appointment/${appointmentId}`, null, {
      params: phoneOverride ? { phone_override: phoneOverride } : {},
    }),
};

export const callSessionsApi = {
  list: () => api.get('/calls/sessions'),
  get: (id: number) => api.get(`/calls/sessions/${id}`),
};
