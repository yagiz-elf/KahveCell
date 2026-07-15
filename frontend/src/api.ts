import axios from 'axios'

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/api/v1',
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const authApi = {
  register: (phoneNumber: string) => api.post('/auth/register', { phone_number: phoneNumber }),
  login: (phoneNumber: string) => api.post('/auth/login', { phone_number: phoneNumber }),
  verifyOtp: (phoneNumber: string, otpCode: string) =>
    api.post('/auth/verify-otp', { phone_number: phoneNumber, otp_code: otpCode }),
  me: () => api.get('/auth/me'),
  profile: (data: Record<string, unknown>) => api.patch('/auth/me/profile', data),
}

export const shopApi = {
  list: () => api.get('/shops'),
  detail: (id: string) => api.get(`/shops/${id}`),
}

export const orderApi = {
  create: (payload: { shop_id: string; items: Array<{ product_id: string; quantity: number }> }) =>
    api.post('/orders', payload),
  list: () => api.get('/orders'),
  detail: (id: string) => api.get(`/orders/${id}`),
  updateStatus: (id: string, status: string) => api.patch(`/orders/${id}/status`, { status }),
  verifyQr: (qrCode: string) => api.post('/orders/verify-qr', { qr_code: qrCode }),
}

export const subscriptionApi = {
  plans: () => api.get('/subscriptions/plans'),
  purchase: (planType: string, cardNumber: string) =>
    api.post('/subscriptions', { plan_type: planType, card_number: cardNumber }),
  me: () => api.get('/subscriptions/me'),
  cancel: () => api.delete('/subscriptions/me'),
}

export const paymentApi = {
  history: () => api.get('/payments/history'),
}

export default api
