import axios from 'axios';

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 20000,
  headers: {
    Accept: 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers = config.headers || {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

let unauthorizedHandler = null;

export function setUnauthorizedHandler(fn) {
  unauthorizedHandler = fn;
}

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error?.response?.status;
    const hadAuthHeader = Boolean(error?.config?.headers?.Authorization);
    const reqUrl = String(error?.config?.url || '');
    if (status === 401 && hadAuthHeader && !reqUrl.includes('/auth/login')) {
      localStorage.removeItem('access_token');
      if (typeof unauthorizedHandler === 'function') {
        unauthorizedHandler();
      }
    }
    return Promise.reject(error);
  },
);

/**
 * Extracts a clean, human-readable message from FastAPI/Axios errors.
 */
export function extractApiError(err, fallback = 'Request failed. Please try again.') {
  if (!err) return fallback;
  const detail = err?.response?.data?.detail;
  if (typeof detail === 'string' && detail.trim()) {
    return detail.trim();
  }
  if (Array.isArray(detail) && detail.length > 0) {
    const msgs = detail
      .map((entry) => {
        if (typeof entry === 'string') return entry;
        if (entry?.msg) {
          const field = Array.isArray(entry.loc) ? entry.loc[entry.loc.length - 1] : null;
          return field && field !== 'body' ? `${field}: ${entry.msg}` : entry.msg;
        }
        return null;
      })
      .filter(Boolean);
    if (msgs.length > 0) return msgs.join(' • ');
  }
  const message = err?.response?.data?.message || err?.message;
  return typeof message === 'string' && message.trim() ? message.trim() : fallback;
}

/**
 * Ensures relative media URLs resolve against Vite proxy (/storage -> backend) cleanly.
 */
export function resolveMediaUrl(url) {
  if (!url) return '';
  if (/^(https?:|data:|blob:)/i.test(url)) return url;
  return url.startsWith('/') ? url : `/${url}`;
}

export default api;
