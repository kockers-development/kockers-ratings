const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const UUID_EXTRACT_RE = /[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/gi;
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
 * Extracts an entity ID from a raw UUID/numeric ID or from a pasted item/catalog URL.
 */
export function extractEntityId(val) {
  const trimmed = String(val ?? '').trim();
  if (!trimmed) return '';
  if (isValidEntityId(trimmed)) return trimmed;

  // Item pages use /categories/<cat_id>/<sub_id>/<item_id>/rate, so the target ID is the last UUID in the path.
  const pathPart = trimmed.split(/[?#]/)[0];
  const pathMatches = pathPart.match(UUID_EXTRACT_RE);
  if (pathMatches && pathMatches.length > 0) {
    return pathMatches[pathMatches.length - 1];
  }

  const anyMatches = trimmed.match(UUID_EXTRACT_RE);
  return anyMatches ? anyMatches[anyMatches.length - 1] : '';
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
