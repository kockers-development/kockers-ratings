const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const NUMERIC_ID_RE = /^\d+$/;
const SAFE_INTERNAL_PATH_RE = /^\/(?!\/|\\)/;

/**
 * Validates a canonical UUID string.
 */
export function isValidUuid(val) {
  const normalized = String(val ?? '').trim();
  return UUID_RE.test(normalized);
}

/**
 * Validates a positive numeric identifier string.
 */
export function isValidNumericId(val) {
  const normalized = String(val ?? '').trim();
  return NUMERIC_ID_RE.test(normalized);
}

/**
 * Validates an entity identifier (strict UUID or numeric ID).
 */
export function isValidEntityId(val) {
  return isValidUuid(val) || isValidNumericId(val);
}

/**
 * Encodes a dynamic value for safe interpolation into a URL path segment.
 */
export function safePathSegment(val) {
  return encodeURIComponent(String(val ?? '').trim());
}

/**
 * Allows only relative internal app paths and blocks open redirects or auth-loop targets.
 */
export function sanitizeInternalRedirect(target, fallback = '/') {
  if (typeof target !== 'string') return fallback;
  const trimmed = target.trim();
  if (!trimmed || /[\r\n\0]/.test(trimmed)) return fallback;
  if (!SAFE_INTERNAL_PATH_RE.test(trimmed)) return fallback;

  const pathOnly = trimmed.split(/[?#]/)[0].replace(/\/+$/, '').toLowerCase() || '/';
  if (
    pathOnly === '/login' ||
    pathOnly.startsWith('/login/') ||
    pathOnly === '/registration' ||
    pathOnly.startsWith('/registration/')
  ) {
    return fallback;
  }
  return trimmed;
}
