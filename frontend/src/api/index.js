import api from './client'

export const authApi = {
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),
  refreshToken: (data) => api.post('/auth/refresh-token', data),
  getMe: () => api.get('/auth/me'),
}

export const userApi = {
  list: (params) => api.get('/users/', { params }),
  get: (id) => api.get(`/users/${id}`),
  create: (data) => api.post('/users/', data),
  update: (id, data) => api.put(`/users/${id}`, data),
  delete: (id) => api.delete(`/users/${id}`),
}

export const documentApi = {
  upload: (formData) => api.post('/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 120000,
  }),
  list: (params) => api.get('/documents/', { params }),
  delete: (id) => api.delete(`/documents/${id}`),
  download: (id) => api.get(`/documents/${id}/download`, { responseType: 'blob' }),
  preview: (id) => api.get(`/documents/${id}/preview`),
}

export const knowledgeApi = {
  create: (data) => api.post('/knowledge/', data),
  list: () => api.get('/knowledge/'),
  get: (id) => api.get(`/knowledge/${id}`),
  delete: (id) => api.delete(`/knowledge/${id}`),
  addDocument: (kbId, docId) => api.post(`/knowledge/${kbId}/documents/${docId}`, {}, { timeout: 120000 }),
  removeDocument: (kbId, docId) => api.delete(`/knowledge/${kbId}/documents/${docId}`),
  getDocs: (kbId) => api.get(`/knowledge/${kbId}/documents`),
}

export const chatApi = {
  sendMessage: (data) => {
    return api.post('/chat/message', data, {
      headers: { 'Content-Type': 'application/json' },
      responseType: 'text',
      timeout: 300000,
    })
  },
  listSessions: () => api.get('/chat/sessions'),
  getMessages: (sessionId) => api.get(`/chat/sessions/${sessionId}/messages`),
  deleteSession: (sessionId) => api.delete(`/chat/sessions/${sessionId}`),
  deleteAllSessions: () => api.delete('/chat/sessions'),
}

export const retrievalApi = {
  search: (data) => api.post('/retrieval/search', data),
}

export const healthApi = {
  check: () => api.get('/health'),
}
