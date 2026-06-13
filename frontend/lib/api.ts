import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: `${API_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add request interceptor for auth tokens if needed
api.interceptors.request.use((config) => {
  // TODO: Add auth token from localStorage or context
  return config
})

export default api

// API functions
export const warmIntroApi = {
  find: (data: any) => api.post('/warm-intro/find', data),
}

export const expertiseApi = {
  discover: (params: { expertise: string[], domain?: string, min_confidence?: number }) =>
    api.get('/expertise/discover', { params }),
}

export const outreachApi = {
  generate: (data: any) => api.post('/outreach/generate', data),
}

export const marketplaceApi = {
  getProfiles: (params: any) => api.get('/marketplace/profiles', { params }),
  updateOptIn: (data: any) => api.post('/marketplace/opt-in', data),
  optOut: () => api.post('/marketplace/opt-out'),
}

export const eventsApi = {
  getMatches: (limit?: number) => api.get('/events/matches', { params: { limit } }),
  create: (data: any) => api.post('/events/', data),
}

export const connectionsApi = {
  getAll: () => api.get('/connections/'),
  create: (data: any) => api.post('/connections/', data),
  uploadCSV: (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/connections/upload-csv', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

export const profilesApi = {
  get: (id: string) => api.get(`/profiles/${id}`),
  optOut: (id: string) => api.post(`/profiles/opt-out/${id}`),
}

