import { computed, reactive } from 'vue';

const SOFT_RENDERER_RE = /SwiftShader|llvmpipe|Software|Microsoft Basic Render Driver/i;
const SLOW_WINDOW_INTERVAL_MIN_MS = 1800;
const SLOW_WINDOW_INTERVAL_MAX_MS = 6500;

/**
 * Converts a CSS hex color (#RGB, #RRGGBB, #RRGGBBAA) into normalized [r, g, b] floats (0..1).
 */
export function hexToRgb01(hex) {
  if (typeof hex !== 'string') return [1, 1, 1];
  let clean = hex.trim().replace(/^#/, '');

  if (clean.length === 3 || clean.length === 4) {
    clean = clean
      .slice(0, 3)
      .split('')
      .map((ch) => ch + ch)
      .join('');
  } else if (clean.length === 8) {
    clean = clean.slice(0, 6);
  }

  if (!/^[0-9a-fA-F]{6}$/.test(clean)) {
    return [1, 1, 1];
  }

  const num = parseInt(clean, 16);
  return [
    ((num >> 16) & 255) / 255,
    ((num >> 8) & 255) / 255,
    (num & 255) / 255,
  ];
}

function detectWebGLSupport() {
  if (typeof document === 'undefined') return false;
  let canvas = null;
  let gl = null;

  try {
    canvas = document.createElement('canvas');
    const attrs = {
      alpha: true,
      antialias: false,
      depth: false,
      stencil: false,
      powerPreference: 'low-power',
    };
    gl = canvas.getContext('webgl2', attrs) || canvas.getContext('webgl', attrs);
    if (!gl) return false;

    const debugInfo = gl.getExtension('WEBGL_debug_renderer_info');
    if (debugInfo) {
      const unmaskedRenderer = gl.getParameter(debugInfo.UNMASKED_RENDERER_WEBGL);
      if (typeof unmaskedRenderer === 'string' && SOFT_RENDERER_RE.test(unmaskedRenderer)) {
        return false;
      }
    }

    const basicRenderer = gl.getParameter(gl.RENDERER);
    if (typeof basicRenderer === 'string' && SOFT_RENDERER_RE.test(basicRenderer)) {
      return false;
    }

    return true;
  } catch {
    return false;
  } finally {
    if (gl) {
      try {
        gl.getExtension('WEBGL_lose_context')?.loseContext();
      } catch {
        // Ignore cleanup failures during capability probing
      }
    }
    canvas = null;
    gl = null;
  }
}

function readReducedMotion() {
  if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return false;
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

function readCoarsePointer() {
  if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return false;
  return window.matchMedia('(pointer: coarse)').matches;
}

function readSaveData() {
  if (typeof navigator === 'undefined') return false;
  return Boolean(navigator.connection?.saveData);
}

function computeBaselineTier({ isReducedMotion, saveData, webglSupported, isCoarsePointer }) {
  if (isReducedMotion || saveData || !webglSupported) {
    return 'low';
  }

  const cores = typeof navigator !== 'undefined' ? Number(navigator.hardwareConcurrency || 0) : 0;
  const memory = typeof navigator !== 'undefined' ? Number(navigator.deviceMemory || 0) : 0;

  if ((cores > 0 && cores <= 2) || (memory > 0 && memory <= 2)) {
    return 'low';
  }

  if ((cores > 0 && cores <= 4) || (memory > 0 && memory <= 4) || isCoarsePointer) {
    return 'balanced';
  }

  return 'high';
}

const initialReducedMotion = readReducedMotion();
const initialCoarsePointer = readCoarsePointer();
const initialSaveData = readSaveData();
const initialWebglSupported = detectWebGLSupport();

let downgradedTierCap = null;
let slowWindowStreak = 0;
let lastSlowWindowAt = 0;

const LOW_FX_STORAGE_KEY = 'kockers_low_fx';

function readStoredLowFx() {
  if (typeof window === 'undefined') return false;
  try {
    return localStorage.getItem(LOW_FX_STORAGE_KEY) === '1';
  } catch {
    return false;
  }
}

function applyLowFxDomClass(enabled) {
  if (typeof document === 'undefined') return;
  document.documentElement.classList.toggle('low-fx', Boolean(enabled));
}

const initialLowFxMode = readStoredLowFx();
applyLowFxDomClass(initialLowFxMode);

const perfState = reactive({
  tier: initialLowFxMode
    ? 'low'
    : computeBaselineTier({
        isReducedMotion: initialReducedMotion,
        saveData: initialSaveData,
        webglSupported: initialWebglSupported,
        isCoarsePointer: initialCoarsePointer,
      }),
  isReducedMotion: initialReducedMotion,
  isCoarsePointer: initialCoarsePointer,
  saveData: initialSaveData,
  webglSupported: initialWebglSupported,
  lowFxMode: initialLowFxMode,
  downgraded: false,
});

const TIER_ORDER = { low: 0, balanced: 1, high: 2 };

function recalculateTier() {
  if (perfState.lowFxMode) {
    perfState.tier = 'low';
    applyLowFxDomClass(true);
    return;
  }
  applyLowFxDomClass(false);
  const baseline = computeBaselineTier({
    isReducedMotion: perfState.isReducedMotion,
    saveData: perfState.saveData,
    webglSupported: perfState.webglSupported,
    isCoarsePointer: perfState.isCoarsePointer,
  });

  if (downgradedTierCap && TIER_ORDER[downgradedTierCap] < TIER_ORDER[baseline]) {
    perfState.tier = downgradedTierCap;
  } else {
    perfState.tier = baseline;
  }
}

export function setLowFxMode(enabled) {
  const next = Boolean(enabled);
  perfState.lowFxMode = next;
  if (typeof window !== 'undefined') {
    try {
      localStorage.setItem(LOW_FX_STORAGE_KEY, next ? '1' : '0');
    } catch {
      // Ignore storage quota errors
    }
  }
  recalculateTier();
}

let listenersAttached = false;

function attachSystemListeners() {
  if (listenersAttached || typeof window === 'undefined') return;
  listenersAttached = true;

  if (typeof window.matchMedia === 'function') {
    const motionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
    const onMotionChange = (e) => {
      perfState.isReducedMotion = Boolean(e.matches);
      recalculateTier();
    };
    if (typeof motionQuery.addEventListener === 'function') {
      motionQuery.addEventListener('change', onMotionChange);
    } else if (typeof motionQuery.addListener === 'function') {
      motionQuery.addListener(onMotionChange);
    }

    const pointerQuery = window.matchMedia('(pointer: coarse)');
    const onPointerChange = (e) => {
      perfState.isCoarsePointer = Boolean(e.matches);
      recalculateTier();
    };
    if (typeof pointerQuery.addEventListener === 'function') {
      pointerQuery.addEventListener('change', onPointerChange);
    } else if (typeof pointerQuery.addListener === 'function') {
      pointerQuery.addListener(onPointerChange);
    }
  }

  if (typeof navigator !== 'undefined' && navigator.connection?.addEventListener) {
    navigator.connection.addEventListener('change', () => {
      perfState.saveData = Boolean(navigator.connection?.saveData);
      recalculateTier();
    });
  }
}

attachSystemListeners();

const canUseWebGL = computed(
  () =>
    !perfState.lowFxMode &&
    perfState.tier !== 'low' &&
    perfState.webglSupported &&
    !perfState.isReducedMotion
);

const canUsePointerFX = computed(
  () =>
    !perfState.lowFxMode &&
    perfState.tier !== 'low' &&
    !perfState.isCoarsePointer &&
    !perfState.isReducedMotion
);

const canAnimate = computed(() => !perfState.lowFxMode && !perfState.isReducedMotion);
const isLowFx = computed(
  () => perfState.lowFxMode || perfState.tier === 'low' || !canUseWebGL.value
);

function getTargetDpr() {
  const dpr = typeof window !== 'undefined' ? window.devicePixelRatio || 1 : 1;
  if (perfState.tier === 'high') return Math.min(dpr, 1.5);
  if (perfState.tier === 'balanced') return Math.min(dpr, 1.0);
  return 1;
}

function getTargetFps() {
  if (perfState.tier === 'high') return 60;
  if (perfState.tier === 'balanced') return 36;
  return 0;
}

/**
 * Registers a 2.2s window with sub-30 FPS performance.
 * Two consecutive slow windows gracefully step down: high -> balanced -> low.
 */
function reportSlowFrameWindow() {
  if (perfState.tier === 'low') return;

  const now = typeof performance !== 'undefined' ? performance.now() : Date.now();
  const elapsed = now - lastSlowWindowAt;

  // Deduplicate simultaneous reports from multiple mounted shaders in the same window
  if (lastSlowWindowAt > 0 && elapsed < SLOW_WINDOW_INTERVAL_MIN_MS) {
    return;
  }

  if (lastSlowWindowAt > 0 && elapsed <= SLOW_WINDOW_INTERVAL_MAX_MS) {
    slowWindowStreak += 1;
  } else {
    slowWindowStreak = 1;
  }
  lastSlowWindowAt = now;

  if (slowWindowStreak >= 2) {
    slowWindowStreak = 0;
    lastSlowWindowAt = 0;
    if (perfState.tier === 'high') {
      downgradedTierCap = 'balanced';
      perfState.downgraded = true;
      recalculateTier();
    } else if (perfState.tier === 'balanced') {
      downgradedTierCap = 'low';
      perfState.downgraded = true;
      recalculateTier();
    }
  }
}

export function usePerformanceTier() {
  return {
    perfState,
    canUseWebGL,
    canUsePointerFX,
    canAnimate,
    isLowFx,
    setLowFxMode,
    getTargetDpr,
    getTargetFps,
    reportSlowFrameWindow,
    hexToRgb01,
  };
}
