import axios from 'axios';
import { t, translateApiError, translateApiField } from '@/i18n';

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
        const refreshStatus = refreshError?.response?.status;
        if (refreshStatus === 401 || refreshStatus === 403) {
          setAccessToken(null);
          if (typeof unauthorizedHandler === 'function') {
            unauthorizedHandler();
          }
        }
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

const RAW_GENERIC_HTTP_RE =
  /^(Request failed with status code \d+|Internal Server Error|Bad Gateway|Service Unavailable|Gateway Timeout|Not Found|Unauthorized|Forbidden|Bad Request|Method Not Allowed|Unprocessable Entity)$/i;

const TECHNICAL_NOISE_RE =
  /(Request failed with status code \d+|AxiosError|ERR_BAD_RESPONSE|ERR_BAD_REQUEST|ERR_NETWORK|ECONNABORTED|TypeError:|SyntaxError:|ReferenceError:|RangeError:|Traceback|\bSQL(?:ite|Alchemy)?\b|sqlite3\.|psycopg|SELECT\s+.+\s+FROM\s+|Internal Server Error|Bad Gateway|Service Unavailable|Gateway Timeout)/i;

const INCIDENT_ID_RE = /^[A-F0-9]{4,16}$/i;

function extractIncidentId(err) {
  const fromBody = err?.response?.data?.incident_id;
  const headers = err?.response?.headers;
  const fromHeader =
    typeof headers?.get === 'function'
      ? headers.get('x-incident-id')
      : headers?.['x-incident-id'] || headers?.['X-Incident-Id'];
  const raw = String(fromBody || fromHeader || '').trim();
  return INCIDENT_ID_RE.test(raw) ? raw.toUpperCase() : '';
}

function isTechnicalText(text) {
  if (!text || typeof text !== 'string') return true;
  const clean = text.trim();
  if (!clean) return true;
  return RAW_GENERIC_HTTP_RE.test(clean) || TECHNICAL_NOISE_RE.test(clean);
}

function sanitizeErrorMessage(candidate, fallback) {
  const safeDefault = t('errors.requestFailed');
  const safeFallback = !isTechnicalText(fallback) ? String(fallback).trim() : safeDefault;
  if (typeof candidate !== 'string') return safeFallback;
  const clean = candidate.trim();
  if (!clean || isTechnicalText(clean)) return safeFallback;
  return clean;
}

function fallbackForClientStatus(status, resolvedFallback) {
  if (status === 401) return t('errors.unauthorized');
  if (status === 403) return t('errors.forbidden');
  if (status === 404) return t('errors.notFound');
  if (status === 422) return t('errors.validation');
  return resolvedFallback;
}

export function normalizeApiError(err, fallback = '') {
  const resolvedFallback = sanitizeErrorMessage(fallback, t('errors.requestFailed'));
  if (!err) {
    return { message: resolvedFallback, incidentId: '', kind: 'unknown', retryable: false };
  }

  const rawMessage = typeof err?.message === 'string' ? err.message.trim() : '';

  if (err?.code === 'ECONNABORTED' || /timeout of \d+ms exceeded/i.test(rawMessage)) {
    return {
      message: t('errors.timeout'),
      incidentId: '',
      kind: 'timeout',
      retryable: true,
    };
  }

  if (!err?.response || rawMessage === 'Network Error' || err?.code === 'ERR_NETWORK') {
    const isOffline = typeof navigator !== 'undefined' && navigator.onLine === false;
    return {
      message: isOffline ? t('errors.offline') : t('errors.network'),
      incidentId: '',
      kind: isOffline ? 'offline' : 'network',
      retryable: true,
    };
  }

  const status = Number(err.response.status) || 0;
  const incidentId = extractIncidentId(err);

  if (status >= 500) {
    if (status === 502 || status === 503 || status === 504) {
      return {
        message: t('errors.gateway'),
        incidentId,
        kind: 'gateway',
        retryable: true,
      };
    }

    const notified = err.response.data?.notified === true;
    let message = t('errors.serverGeneric');
    if (notified && incidentId) {
      message = t('errors.serverNotified', { code: incidentId });
    } else if (incidentId) {
      message = t('errors.serverWithCode', { code: incidentId });
    }

    return {
      message,
      incidentId,
      kind: 'server',
      retryable: true,
    };
  }

  if (status === 429) {
    return {
      message: t('errors.tooManyRequests'),
      incidentId: '',
      kind: 'rate_limit',
      retryable: true,
    };
  }

  if (status === 413) {
    return {
      message: t('errors.payloadTooLarge'),
      incidentId: '',
      kind: 'payload_too_large',
      retryable: false,
    };
  }

  const clientKind =
    status === 401
      ? 'unauthorized'
      : status === 403
        ? 'forbidden'
        : status === 404
          ? 'not_found'
          : status === 422
            ? 'validation'
            : 'client';

  const detail = err.response.data?.detail;
  if (typeof detail === 'string' && detail.trim()) {
    const translated = translateApiError(detail.trim());
    if (!isTechnicalText(translated)) {
      return {
        message: translated,
        incidentId: '',
        kind: clientKind,
        retryable: false,
      };
    }
  }

  if (Array.isArray(detail) && detail.length > 0) {
    const msgs = detail
      .map((entry) => {
        if (typeof entry === 'string') {
          const translated = translateApiError(entry);
          return isTechnicalText(translated) ? null : translated;
        }
        if (entry?.msg) {
          const translated = translateApiError(entry.msg);
          if (isTechnicalText(translated)) return null;
          const rawField = Array.isArray(entry.loc) ? entry.loc[entry.loc.length - 1] : null;
          const field =
            typeof rawField === 'string' && rawField !== 'body'
              ? translateApiField(rawField)
              : '';
          return field ? `${field}: ${translated}` : translated;
        }
        return null;
      })
      .filter(Boolean);
    if (msgs.length > 0) {
      return {
        message: sanitizeErrorMessage(msgs.join(' • '), resolvedFallback),
        incidentId: '',
        kind: clientKind,
        retryable: false,
      };
    }
  }

  const responseMessage = err.response.data?.message;
  if (typeof responseMessage === 'string' && responseMessage.trim()) {
    const translated = translateApiError(responseMessage.trim());
    if (!isTechnicalText(translated)) {
      return {
        message: translated,
        incidentId: '',
        kind: clientKind,
        retryable: false,
      };
    }
  }

  const statusFallback = fallbackForClientStatus(status, resolvedFallback);
  return {
    message: sanitizeErrorMessage(statusFallback, resolvedFallback),
    incidentId: '',
    kind: clientKind,
    retryable: false,
  };
}

export function extractApiError(err, fallback = '') {
  return normalizeApiError(err, fallback).message;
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
