import { reactive } from 'vue';
import { isNavigationFailure } from 'vue-router';
import { getAccessToken } from '@/api/client';
import { t } from '@/i18n';
import { toast } from '@/store/toastStore';

const CHUNK_LOAD_RE =
  /(Failed to fetch dynamically imported module|Importing a module script failed|error loading dynamically imported module|Loading chunk \d+ failed|ChunkLoadError)/i;

const IGNORED_NOISE_RE = /(ResizeObserver loop|Script error\.?$)/i;

const TOAST_COOLDOWN_MS = 4000;
let lastNonFatalToastAt = 0;
let reportInFlight = false;

export const crashStore = reactive({
  hasCrash: false,
  isChunkUpdate: false,
  incidentId: '',
  notified: false,
});

export function generateClientIncidentId() {
  if (typeof crypto !== 'undefined' && typeof crypto.getRandomValues === 'function') {
    const bytes = new Uint8Array(3);
    crypto.getRandomValues(bytes);
    return Array.from(bytes, (b) => b.toString(16).padStart(2, '0')).join('').toUpperCase();
  }
  return Math.floor(Math.random() * 0xffffff)
    .toString(16)
    .padStart(6, '0')
    .toUpperCase();
}

export function isChunkLoadError(err) {
  const text = extractRawErrorText(err);
  return CHUNK_LOAD_RE.test(text);
}

export function shouldIgnoreGlobalError(err) {
  if (!err) return true;
  if (err.isAxiosError) return true;
  if (err.name === 'AbortError' || err.code === 'ERR_CANCELED') return true;
  if (isNavigationFailure(err)) return true;
  const text = extractRawErrorText(err);
  if (IGNORED_NOISE_RE.test(text)) return true;
  return false;
}

function extractRawErrorText(err) {
  if (!err) return '';
  if (typeof err === 'string') return err;
  return [err.name, err.message].filter(Boolean).join(': ');
}

function buildClientErrorPayload(err, { incidentId, component = '', info = '' } = {}) {
  const errorName = String(err?.name || 'Error').trim().slice(0, 120) || 'Error';
  const rawMessage =
    typeof err?.message === 'string' && err.message.trim()
      ? err.message.trim()
      : extractRawErrorText(err) || 'Unknown client error';
  const stack = typeof err?.stack === 'string' && err.stack.trim() ? err.stack.slice(0, 4000) : null;
  const route =
    typeof window !== 'undefined'
      ? `${window.location.pathname || '/'}${window.location.hash || ''}`.slice(0, 300) || '/'
      : '/';
  const compLabel = String(component || info || '').trim().slice(0, 120) || null;
  return {
    incident_id: incidentId,
    error_name: errorName,
    message: rawMessage.slice(0, 500),
    stack,
    route,
    component: compLabel,
    release: null,
  };
}

export async function sendClientErrorReport(payload, { force = false } = {}) {
  if (typeof fetch !== 'function' || (!force && reportInFlight)) {
    return { notified: false };
  }
  if (!force) {
    reportInFlight = true;
  }
  try {
    const headers = {
      'Content-Type': 'application/json',
      Accept: 'application/json',
    };
    const token = getAccessToken();
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }
    const resp = await fetch('/api/v1/client-errors', {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
      credentials: 'same-origin',
      keepalive: true,
    });
    if (!resp.ok) {
      return { notified: false };
    }
    const data = await resp.json().catch(() => null);
    return { notified: Boolean(data?.notified) };
  } catch {
    return { notified: false };
  } finally {
    if (!force) {
      reportInFlight = false;
    }
  }
}

export function triggerCrash(err, context = {}) {
  if (crashStore.hasCrash) return;

  if (isChunkLoadError(err)) {
    if (typeof navigator !== 'undefined' && navigator.onLine === false) {
      toast.error(t('errors.offline'));
      return;
    }
    crashStore.hasCrash = true;
    crashStore.isChunkUpdate = true;
    crashStore.incidentId = '';
    crashStore.notified = false;
    return;
  }

  const incidentId = generateClientIncidentId();
  crashStore.hasCrash = true;
  crashStore.isChunkUpdate = false;
  crashStore.incidentId = incidentId;
  crashStore.notified = false;

  const payload = buildClientErrorPayload(err, { ...context, incidentId });
  sendClientErrorReport(payload, { force: true })
    .then((result) => {
      if (result?.notified === true && crashStore.incidentId === incidentId) {
        crashStore.notified = true;
      }
    })
    .catch(() => {});
}

export function reportNonFatalError(err, context = {}) {
  if (shouldIgnoreGlobalError(err)) return;
  if (isChunkLoadError(err)) {
    triggerCrash(err, context);
    return;
  }

  const now = Date.now();
  if (now - lastNonFatalToastAt < TOAST_COOLDOWN_MS) return;
  lastNonFatalToastAt = now;

  const incidentId = generateClientIncidentId();
  const payload = buildClientErrorPayload(err, { ...context, incidentId });
  sendClientErrorReport(payload).catch(() => {});

  try {
    toast.error(t('errors.unhandledWithCode', { code: incidentId }));
  } catch {
    toast.error(`Неожиданный сбой — попробуй ещё раз (код #${incidentId})`);
  }
}

export function resetCrash() {
  crashStore.hasCrash = false;
  crashStore.isChunkUpdate = false;
  crashStore.incidentId = '';
  crashStore.notified = false;
}
