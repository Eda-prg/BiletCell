/* ============================================================
   BiletCell — API Client
   ============================================================ */

const API_BASE = 'http://localhost:15000/api/v1';

const api = {
  _getHeaders() {
    const token = localStorage.getItem('access_token');
    return {
      'Content-Type': 'application/json',
      ...(token ? { 'Authorization': `Bearer ${token}` } : {})
    };
  },

  async _request(method, path, body = null) {
    const opts = { method, headers: this._getHeaders() };
    if (body) opts.body = JSON.stringify(body);
    
    const res = await fetch(`${API_BASE}${path}`, opts);
    
    // Auto-refresh token if expired
    if (res.status === 401) {
      const refreshed = await this._tryRefresh();
      if (refreshed) {
        opts.headers = this._getHeaders();
        const retry = await fetch(`${API_BASE}${path}`, opts);
        if (!retry.ok) {
          const err = await retry.json().catch(() => ({ detail: 'Hata oluştu' }));
          throw new Error(err.detail || 'Hata');
        }
        return retry.json();
      } else {
        authManager.logout();
        throw new Error('Oturum süresi doldu');
      }
    }

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Sunucu hatası' }));
      throw new Error(err.detail || 'İşlem başarısız');
    }

    return res.status === 204 ? null : res.json();
  },

  async _tryRefresh() {
    const rToken = localStorage.getItem('refresh_token');
    if (!rToken) return false;
    try {
      const res = await fetch(`${API_BASE}/auth/refresh`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh_token: rToken })
      });
      if (!res.ok) return false;
      const data = await res.json();
      localStorage.setItem('access_token', data.access_token);
      localStorage.setItem('refresh_token', data.refresh_token);
      return true;
    } catch { return false; }
  },

  get: (path) => api._request('GET', path),
  post: (path, body) => api._request('POST', path, body),
  put: (path, body) => api._request('PUT', path, body),
  delete: (path, body) => api._request('DELETE', path, body),

  // Auth
  auth: {
    checkUser: (identifier) => api.post('/auth/check-user', { identifier }),
    register: (data) => api.post('/auth/register', data),
    verifyOtp: (data) => api.post('/auth/verify-otp', data),
    login: (data) => api.post('/auth/login', data),
    refresh: (token) => api.post('/auth/refresh', { refresh_token: token }),
    me: () => api.get('/auth/me'),
    updateMe: (data) => api.put('/auth/me', data),
  },

  // Events
  events: {
    list: (params = {}) => {
      const q = new URLSearchParams(params).toString();
      return api.get(`/events${q ? '?' + q : ''}`);
    },
    get: (id) => api.get(`/events/${id}`),
    create: (data) => api.post('/events', data),
    update: (id, data) => api.put(`/events/${id}`, data),
    seats: (id) => api.get(`/events/${id}/seats`),
    toggleInterest: (id) => api.post(`/events/${id}/interest`),
  },

  // Venues
  venues: {
    list: () => api.get('/venues'),
    sectors: (id) => api.get(`/venues/${id}/sectors`),
  },

  // Seats & Orders
  seats: {
    lock: (data) => api.post('/seats/lock', data),
    unlock: (data) => api.delete('/seats/unlock', data),
  },
  orders: {
    create: (data) => api.post('/orders', data),
    me: () => api.get('/orders/me'),
    cancel: (id) => api.delete(`/orders/${id}`),
  },
  payments: {
    process: (data) => api.post('/payments/process', data),
  },
  tickets: {
    get: (id) => api.get(`/tickets/${id}`),
    verify: (qr_code) => api.post('/tickets/verify', { qr_code }),
  },

  // Admin
  admin: {
    stats: () => api.get('/admin/stats'),
    users: () => api.get('/admin/users'),
    updateUserRole: (id, role) => api.put(`/admin/users/${id}/role`, { role }),
    toggleUser: (id) => api.put(`/admin/users/${id}/toggle`),
    events: () => api.get('/admin/events'),
    deleteEvent: (id) => api.delete(`/admin/events/${id}`),
  },

  // Organizer
  organizer: {
    events: () => api.get('/organizer/events'),
    analytics: (id) => api.get(`/organizer/events/${id}/analytics`),
  },
};
