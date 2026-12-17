import axios from 'axios';
import { t, translateApiError } from '@/i18n';

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 20000,
  withCredentials: true,
  headers: {
    Accept: 'application/json',
  },
});

let accessToken = null;
let unauthorizedHandler = null;
let tokenRefreshedHandler = null;
let activeRefreshPromise = null;

const REFRESH_EXCLUDED_PATHS = [
  '/auth/login',
  '/auth/register',
  '/auth/refresh',
  '/auth/logout',
  '/auth/forgot-password',
  '/auth/reset-password',
];

export function getAccessToken() {
  return accessToken;
}

export function setAccessToken(token) {
  accessToken = token ? String(token) : null;
}

export function setUnauthorizedHandler(fn) {
  unauthorizedHandler = fn;
}

export function setTokenRefreshedHandler(fn) {
  tokenRefreshedHandler = fn;
}

function isRefreshExcluded(url) {
  const normalized = String(url || '');
  return REFRESH_EXCLUDED_PATHS.some((path) => normalized.includes(path));
}

export function performSilentRefresh() {
  if (!activeRefreshPromise) {
    activeRefreshPromise = axios
      .post('/api/v1/auth/refresh', null, {
        withCredentials: true,
        timeout: 20000,
        headers: {
          Accept: 'application/json',
        },
      })
      .then(({ data }) => {
        if (!data?.token) {
          throw new Error('Refresh response did not include an access token');
        }
        setAccessToken(data.token);
        if (typeof tokenRefreshedHandler === 'function') {
          tokenRefreshedHandler(data.user, data.token);
        }
        return data;
      })
      .finally(() => {
        activeRefreshPromise = null;
      });
  }
  return activeRefreshPromise;
}

api.interceptors.request.use((config) => {
  const token = getAccessToken();
  if (token) {
    config.headers = config.headers || {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const status = error?.response?.status;
    const originalRequest = error?.config;
    const reqUrl = String(originalRequest?.url || '');

    if (
      status === 401 &&
      originalRequest &&
      !originalRequest._retry &&
      !isRefreshExcluded(reqUrl)
    ) {
      originalRequest._retry = true;
      try {
        const data = await performSilentRefresh();
        originalRequest.headers = originalRequest.headers || {};
        originalRequest.headers.Authorization = `Bearer ${data.token}`;
        return api(originalRequest);
      } catch (refreshError) {
        setAccessToken(null);
        if (typeof unauthorizedHandler === 'function') {
          unauthorizedHandler();
        }
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

/**
 * Extracts and translates a clean, human-readable message from FastAPI/Axios errors.
 */
export function extractApiError(err, fallback = '') {
  const resolvedFallback = fallback || t('errors.requestFailed');
  if (!err) return resolvedFallback;

  if (err?.code === 'ECONNABORTED') {
    return t('errors.timeout');
  }

  const detail = err?.response?.data?.detail;
  if (typeof detail === 'string' && detail.trim()) {
    return translateApiError(detail.trim());
  }

  if (Array.isArray(detail) && detail.length > 0) {
    const msgs = detail
      .map((entry) => {
        if (typeof entry === 'string') return translateApiError(entry);
        if (entry?.msg) {
          const translated = translateApiError(entry.msg);
          const field = Array.isArray(entry.loc) ? entry.loc[entry.loc.length - 1] : null;
          return field && field !== 'body' ? `${field}: ${translated}` : translated;
        }
        return null;
      })
      .filter(Boolean);
    if (msgs.length > 0) return msgs.join(' • ');
  }

  const message = err?.response?.data?.message || err?.message;
  if (typeof message === 'string' && message.trim()) {
    if (message.trim() === 'Network Error') {
      return t('errors.network');
    }
    if (!err?.response) {
      return translateApiError(message.trim());
    }
    return translateApiError(message.trim());
  }

  return resolvedFallback;
}

const VERCEL_BLOB_URL_RE = /^https:\/\/mwsmkvi2ckom8vlo\.public\.blob\.vercel-storage\.com\/(.+)$/i;

/**
 * Ensures relative media URLs resolve against Vite proxy (/storage -> backend) cleanly,
 * and proxies Vercel Blob assets through same-origin /media/* on production for HTTP/2 speed.
 */
export function resolveMediaUrl(url) {
  if (!url || typeof url !== 'string') return '';
  const trimmed = url.trim();
  if (!trimmed || trimmed.startsWith('//') || trimmed.startsWith('/\\')) return '';
  if (/^https?:\/\//i.test(trimmed)) {
    const blobMatch = trimmed.match(VERCEL_BLOB_URL_RE);
    if (
      blobMatch &&
      typeof window !== 'undefined' &&
      window.location.hostname !== 'localhost' &&
      window.location.hostname !== '127.0.0.1'
    ) {
      return `/media/${blobMatch[1]}`;
    }
    return trimmed;
  }
  if (/^blob:/i.test(trimmed)) return trimmed;
  if (/^data:image\/(png|jpeg|webp|gif);base64,/i.test(trimmed)) return trimmed;
  if (/^data:/i.test(trimmed)) return '';
  if (/^[a-z][a-z0-9+.-]*:/i.test(trimmed)) return '';
  return trimmed.startsWith('/') ? trimmed : `/${trimmed}`;
}

export default api;
