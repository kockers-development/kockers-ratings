<template>
  <div
    ref="rootRef"
    class="pointer-events-none fixed inset-0 z-0 overflow-hidden transition-[background-color] duration-700 ease-out"
    :style="{ backgroundColor: resolvedBgColor }"
    aria-hidden="true"
  >
    <canvas
      v-if="useWebGL"
      ref="canvasRef"
      class="block h-full w-full bg-transparent transition-opacity duration-150"
      :class="isReady ? 'opacity-100' : 'opacity-0'"
    />
    <!-- Lightweight static CSS silk + screenprint fallback when WebGL is disabled or tier === 'low' -->
    <div
      v-else
      class="absolute inset-0"
      :style="fallbackGradientStyle"
    />
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue';
import { Mesh, Program, Renderer, Triangle } from 'ogl';
import { themeStore } from '@/store/themeStore';
import { hexToRgb01, usePerformanceTier } from '@/composables/usePerformanceTier';

const props = defineProps({
  tierKey: { type: String, default: 'unrated' },
  bgColor: { type: String, default: '' },
  accentColor: { type: String, default: '' },
  logoColor: { type: String, default: '' },
  barColor: { type: String, default: '' },
});

const TIER_SHADER_PALETTES_LIGHT = {
  diamond: {
    bg: '#E9F4FA',
    colorA: '#54F0E8',
    colorB: '#9A80FF',
    colorC: '#32E05B',
    rayColor: '#CCF8F5',
  },
  platinum: {
    bg: '#ECF2FA',
    colorA: '#78B0F2',
    colorB: '#A8BCEB',
    colorC: '#527CB8',
    rayColor: '#E2EEFD',
  },
  gold: {
    bg: '#FBF5E2',
    colorA: '#F8CE48',
    colorB: '#F2983E',
    colorC: '#FFEB88',
    rayColor: '#FFF6C8',
  },
  silver: {
    bg: '#F0F4F9',
    colorA: '#A8BEDC',
    colorB: '#D0DCEE',
    colorC: '#829ABA',
    rayColor: '#F3F7FD',
  },
  bronze: {
    bg: '#FAF0E6',
    colorA: '#DE8E54',
    colorB: '#F0BC8A',
    colorC: '#A65E30',
    rayColor: '#FBE5CF',
  },
  dirt: {
    bg: '#F2EAE1',
    colorA: '#9A7658',
    colorB: '#BA9878',
    colorC: '#684E38',
    rayColor: '#EADACE',
  },
  unrated: {
    bg: '#F3F6FF',
    colorA: '#32E05B',
    colorB: '#93B2FF',
    colorC: '#FF4D8D',
    rayColor: '#E6EEFF',
  },
};

const TIER_SHADER_PALETTES_DARK = {
  diamond: {
    bg: '#0C141C',
    colorA: '#1A767C',
    colorB: '#3E2B7A',
    colorC: '#246644',
    rayColor: '#48D4CD',
  },
  platinum: {
    bg: '#0F1521',
    colorA: '#284B78',
    colorB: '#3A4A75',
    colorC: '#1B3357',
    rayColor: '#6C9DE0',
  },
  gold: {
    bg: '#17130B',
    colorA: '#7E5912',
    colorB: '#6E3F14',
    colorC: '#4C360C',
    rayColor: '#CFA02E',
  },
  silver: {
    bg: '#12151C',
    colorA: '#3A4A60',
    colorB: '#4E607A',
    colorC: '#263142',
    rayColor: '#829CBE',
  },
  bronze: {
    bg: '#18110D',
    colorA: '#724022',
    colorB: '#56331E',
    colorC: '#3E2213',
    rayColor: '#BA764A',
  },
  dirt: {
    bg: '#15120F',
    colorA: '#503C2B',
    colorB: '#3E2F23',
    colorC: '#291F18',
    rayColor: '#8A6E55',
  },
  unrated: {
    bg: '#0A1330',
    colorA: '#17753C',
    colorB: '#1646CE',
    colorC: '#80234E',
    rayColor: '#3DF066',
  },
};

const {
  perfState,
  canUseWebGL,
  getTargetDpr,
  getTargetFps,
  reportSlowFrameWindow,
} = usePerformanceTier();

const rootRef = ref(null);
const canvasRef = ref(null);
const webglFailed = ref(false);
const isReady = ref(false);

const useWebGL = computed(() => canUseWebGL.value && !webglFailed.value);

function getActivePaletteMap() {
  return themeStore.isDark.value ? TIER_SHADER_PALETTES_DARK : TIER_SHADER_PALETTES_LIGHT;
}

function getNormalizedTier() {
  const map = getActivePaletteMap();
  const key = String(props.tierKey || 'unrated').toLowerCase();
  return map[key] ? key : 'unrated';
}

const resolvedBgColor = computed(() => {
  if (props.bgColor) return props.bgColor;
  return getActivePaletteMap()[getNormalizedTier()].bg;
});

function resolveTargetPalette() {
  const tier = getNormalizedTier();
  const base = getActivePaletteMap()[tier];

  if (tier === 'unrated' && props.accentColor) {
    const aHex = props.accentColor || base.colorA;
    const bHex = props.barColor || props.accentColor || base.colorB;
    const cHex = props.logoColor || base.colorC;
    return {
      colorA: hexToRgb01(aHex),
      colorB: hexToRgb01(bHex),
      colorC: hexToRgb01(cHex),
      rayColor: hexToRgb01(base.rayColor),
    };
  }

  return {
    colorA: hexToRgb01(base.colorA),
    colorB: hexToRgb01(base.colorB),
    colorC: hexToRgb01(base.colorC),
    rayColor: hexToRgb01(base.rayColor),
  };
}

function rgbArrayToRgba(rgb, alpha) {
  const r = Math.round(rgb[0] * 255);
  const g = Math.round(rgb[1] * 255);
  const b = Math.round(rgb[2] * 255);
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

const fallbackGradientStyle = computed(() => {
  const pal = resolveTargetPalette();
  const dark = themeStore.isDark.value;
  const dotColor = dark ? 'rgba(147, 179, 255, 0.08)' : 'rgba(22, 70, 206, 0.09)';
  return {
    backgroundImage: [
      `radial-gradient(ellipse 75% 48% at 50% 0%, ${rgbArrayToRgba(pal.rayColor, dark ? 0.34 : 0.56)} 0%, transparent 72%)`,
      `radial-gradient(circle at 14% 22%, ${rgbArrayToRgba(pal.colorA, dark ? 0.28 : 0.34)} 0%, transparent 56%)`,
      `radial-gradient(circle at 86% 28%, ${rgbArrayToRgba(pal.colorB, dark ? 0.26 : 0.3)} 0%, transparent 56%)`,
      `radial-gradient(circle at 46% 92%, ${rgbArrayToRgba(pal.colorC, dark ? 0.2 : 0.22)} 0%, transparent 58%)`,
      `radial-gradient(${dotColor} 1px, transparent 1px)`,
    ].join(', '),
    backgroundSize: '100% 100%, 100% 100%, 100% 100%, 100% 100%, 18px 18px',
  };
});

const VERTEX_SHADER = `
  attribute vec2 position;
  attribute vec2 uv;
  varying vec2 vUv;

  void main() {
    vUv = uv;
    gl_Position = vec4(position, 0.0, 1.0);
  }
`;

const FRAGMENT_SHADER = `
  #ifdef GL_FRAGMENT_PRECISION_HIGH
    precision highp float;
  #else
    precision mediump float;
  #endif

  varying vec2 vUv;

  uniform float uTime;
  uniform vec2 uResolution;
  uniform float uDpr;
  uniform vec3 uColorA;
  uniform vec3 uColorB;
  uniform vec3 uColorC;
  uniform vec3 uRayColor;
  uniform float uIsDark;

  float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
  }

  float noise2(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);

    float a = hash21(i);
    float b = hash21(i + vec2(1.0, 0.0));
    float c = hash21(i + vec2(0.0, 1.0));
    float d = hash21(i + vec2(1.0, 1.0));

    return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
  }

  // 2-octave FBM for liquid-chrome silk waves
  float fbm2(vec2 p) {
    float v = 0.55 * noise2(p);
    p = mat2(0.8, -0.6, 0.6, 0.8) * p * 2.02 + vec2(1.7, 9.2);
    v += 0.35 * noise2(p);
    return v;
  }

  void main() {
    float aspect = uResolution.x / max(uResolution.y, 1.0);
    vec2 p = vec2((vUv.x - 0.5) * aspect, vUv.y - 0.5);
    float t = uTime * 0.16;

    // Liquid-chrome prismatic silk domain warp
    vec2 warp1 = vec2(
      fbm2(p * 1.35 + vec2(t * 0.72, -t * 0.42)),
      fbm2(p * 1.35 + vec2(-t * 0.52, t * 0.62) + 4.2)
    );
    vec2 warp2 = vec2(
      fbm2(p * 1.95 + warp1 * 1.45 + vec2(t * 0.38, 2.8)),
      fbm2(p * 1.95 + warp1 * 1.45 + vec2(-t * 0.32, 7.1))
    );

    float silkWave = fbm2(p * 1.55 + warp2 * 1.25 - vec2(0.0, t * 0.45));
    float ribbon = smoothstep(0.24, 0.84, silkWave);
    float chromeCrest = smoothstep(0.56, 0.88, silkWave) * smoothstep(0.35, 0.86, warp1.x * 0.5 + warp2.y * 0.5);

    vec3 silkColor = mix(uColorA, uColorB, clamp(warp2.x * 1.15, 0.0, 1.0));
    silkColor = mix(silkColor, uColorC, clamp(warp1.y * 0.62, 0.0, 0.65));
    silkColor = mix(silkColor, uRayColor, clamp(chromeCrest * 0.65, 0.0, 0.72));

    // Fine animated screenprint halftone texture embedded inside the silk waves
    float spacing = 18.0;
    vec2 cssPos = gl_FragCoord.xy / max(uDpr, 1.0);
    float rowShift = mod(floor(cssPos.y / spacing), 2.0) * 0.5 * spacing;
    vec2 dotGrid = fract(vec2((cssPos.x + rowShift) / spacing, cssPos.y / spacing)) - 0.5;
    float dotDist = length(dotGrid);
    float dotRadius = mix(0.06, 0.19, ribbon);
    float halftoneDot = smoothstep(dotRadius + 0.07, dotRadius - 0.07, dotDist);

    // Subtle halftone highlight along silk crests
    vec3 finalColor = mix(silkColor, mix(silkColor, uRayColor, 0.35), halftoneDot * chromeCrest * 0.55);

    // Gentle anti-banding dither (+-0.0045)
    float grain = (hash21(mod(gl_FragCoord.xy, 128.0) + fract(uTime) * 43.0) - 0.5) * 0.009;

    float silkAlpha = (0.18 + ribbon * 0.28 + chromeCrest * 0.08) * (0.76 + 0.24 * smoothstep(-0.25, 0.85, vUv.y));
    float dotAlpha = halftoneDot * (0.025 + ribbon * 0.045);
    float alpha = clamp((silkAlpha + dotAlpha) * mix(1.0, 0.85, uIsDark) + grain, 0.0, 0.52);

    vec3 rgb = clamp(finalColor + grain, 0.0, 1.0);
    gl_FragColor = vec4(rgb * alpha, alpha);
  }
`;

let renderer = null;
let gl = null;
let program = null;
let mesh = null;
let boundCanvas = null;
let rafId = null;
let resizeObserver = null;
let intersectionObserver = null;
let isIntersecting = true;
let isTabHidden = typeof document !== 'undefined' ? document.hidden : false;
let contextLost = false;
let isUnmounted = false;
let initToken = 0;

let lastRenderTime = 0;
let nextAllowedTime = 0;
let startTime = 0;
let pausedAt = 0;
let accumulatedPause = 0;
let fpsWindowStart = 0;
let fpsFrameCount = 0;

const initialPal = resolveTargetPalette();
const targetA = [...initialPal.colorA];
const targetB = [...initialPal.colorB];
const targetC = [...initialPal.colorC];
const targetRay = [...initialPal.rayColor];

const currentA = [...targetA];
const currentB = [...targetB];
const currentC = [...targetC];
const currentRay = [...targetRay];

function syncPaletteTargets() {
  const pal = resolveTargetPalette();
  for (let i = 0; i < 3; i += 1) {
    targetA[i] = pal.colorA[i];
    targetB[i] = pal.colorB[i];
    targetC[i] = pal.colorC[i];
    targetRay[i] = pal.rayColor[i];
  }
}

watch(
  () => [props.tierKey, props.accentColor, props.logoColor, props.barColor, themeStore.isDark.value],
  syncPaletteTargets
);

function lerpVec3(curr, target, factor) {
  for (let i = 0; i < 3; i += 1) {
    const diff = target[i] - curr[i];
    if (Math.abs(diff) > 0.0005) {
      curr[i] += diff * factor;
    } else {
      curr[i] = target[i];
    }
  }
}

function getEffectiveDpr() {
  const base = getTargetDpr();
  if (perfState.tier === 'balanced') {
    return Math.min(base, 0.85);
  }
  return base;
}

function updateCanvasSize() {
  if (!renderer || !rootRef.value || !program) return;
  const rect = rootRef.value.getBoundingClientRect();
  const w = Math.max(1, Math.round(rect.width));
  const h = Math.max(1, Math.round(rect.height));
  const dpr = getEffectiveDpr();

  renderer.dpr = dpr;
  renderer.setSize(w, h);
  program.uniforms.uResolution.value[0] = w * dpr;
  program.uniforms.uResolution.value[1] = h * dpr;
  program.uniforms.uDpr.value = dpr;
}

function shouldRunLoop() {
  return Boolean(renderer && program && mesh && useWebGL.value && isIntersecting && !isTabHidden && !contextLost);
}

function stopLoop() {
  if (rafId !== null) {
    cancelAnimationFrame(rafId);
    rafId = null;
  }
  if (!pausedAt && startTime) {
    pausedAt = performance.now();
  }
}

function resetFpsCounters(now) {
  fpsWindowStart = now;
  fpsFrameCount = 0;
  lastRenderTime = now;
  nextAllowedTime = now;
}

function renderTick(now) {
  rafId = null;
  if (!shouldRunLoop()) return;

  const targetFps = getTargetFps();
  if (targetFps <= 0) return;

  const minInterval = 1000 / targetFps;
  if (nextAllowedTime && now + 1.0 < nextAllowedTime) {
    rafId = requestAnimationFrame(renderTick);
    return;
  }

  if (!nextAllowedTime || now - nextAllowedTime > minInterval * 2.5) {
    nextAllowedTime = now + minInterval;
  } else {
    nextAllowedTime += minInterval;
  }

  const dt = lastRenderTime ? Math.min(0.1, (now - lastRenderTime) / 1000) : 0.016;
  lastRenderTime = now;

  const morphAlpha = 1 - Math.exp(-dt * 3.4);
  lerpVec3(currentA, targetA, morphAlpha);
  lerpVec3(currentB, targetB, morphAlpha);
  lerpVec3(currentC, targetC, morphAlpha);
  lerpVec3(currentRay, targetRay, morphAlpha);

  const u = program.uniforms;
  u.uTime.value = ((now - startTime - accumulatedPause) / 1000) % 3600;
  u.uIsDark.value = themeStore.isDark.value ? 1.0 : 0.0;
  for (let i = 0; i < 3; i += 1) {
    u.uColorA.value[i] = currentA[i];
    u.uColorB.value[i] = currentB[i];
    u.uColorC.value[i] = currentC[i];
    u.uRayColor.value[i] = currentRay[i];
  }

  renderer.render({ scene: mesh });

  fpsFrameCount += 1;
  if (!fpsWindowStart) {
    fpsWindowStart = now;
  } else {
    const windowElapsed = now - fpsWindowStart;
    if (windowElapsed >= 2200) {
      const avgFps = (fpsFrameCount * 1000) / windowElapsed;
      fpsWindowStart = now;
      fpsFrameCount = 0;
      if (avgFps < 30) {
        reportSlowFrameWindow();
      }
    }
  }

  if (shouldRunLoop()) {
    rafId = requestAnimationFrame(renderTick);
  }
}

function startLoop() {
  if (!shouldRunLoop() || rafId !== null) return;
  const now = performance.now();
  if (!startTime) {
    startTime = now;
  } else if (pausedAt) {
    accumulatedPause += now - pausedAt;
    pausedAt = 0;
  }
  resetFpsCounters(now);
  rafId = requestAnimationFrame(renderTick);
}

function onVisibilityChange() {
  isTabHidden = document.hidden;
  if (isTabHidden) {
    stopLoop();
  } else {
    startLoop();
  }
}

function onContextLost(e) {
  e.preventDefault();
  contextLost = true;
  stopLoop();
}

function onContextRestored() {
  contextLost = false;
  startLoop();
}

function destroyWebGL() {
  initToken += 1;
  stopLoop();

  if (resizeObserver) {
    resizeObserver.disconnect();
    resizeObserver = null;
  }
  if (intersectionObserver) {
    intersectionObserver.disconnect();
    intersectionObserver = null;
  }
  if (typeof document !== 'undefined') {
    document.removeEventListener('visibilitychange', onVisibilityChange);
  }
  if (boundCanvas) {
    boundCanvas.style.opacity = '0';
    boundCanvas.removeEventListener('webglcontextlost', onContextLost);
    boundCanvas.removeEventListener('webglcontextrestored', onContextRestored);
    boundCanvas = null;
  }

  isReady.value = false;

  if (gl) {
    try {
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.getExtension('WEBGL_lose_context')?.loseContext();
    } catch {
      // Ignore context disposal errors
    }
  }

  mesh = null;
  program = null;
  gl = null;
  renderer = null;
}

async function initWebGL() {
  if (isUnmounted || !useWebGL.value || renderer) return;
  const myToken = ++initToken;
  await nextTick();
  if (
    isUnmounted ||
    myToken !== initToken ||
    !useWebGL.value ||
    renderer ||
    !canvasRef.value ||
    !rootRef.value
  ) {
    return;
  }

  contextLost = false;
  isIntersecting = true;
  isTabHidden = typeof document !== 'undefined' ? document.hidden : false;

  try {
    const powerPreference = perfState.tier === 'balanced' ? 'low-power' : 'default';
    renderer = new Renderer({
      canvas: canvasRef.value,
      alpha: true,
      antialias: false,
      depth: false,
      stencil: false,
      premultipliedAlpha: true,
      powerPreference,
    });
    gl = renderer.gl;
    if (!gl) {
      throw new Error('WebGL context unavailable');
    }
    gl.clearColor(0, 0, 0, 0);

    boundCanvas = canvasRef.value;
    boundCanvas.addEventListener('webglcontextlost', onContextLost, false);
    boundCanvas.addEventListener('webglcontextrestored', onContextRestored, false);

    const geometry = new Triangle(gl);
    const rect = rootRef.value.getBoundingClientRect();
    const dpr = getEffectiveDpr();

    program = new Program(gl, {
      vertex: VERTEX_SHADER,
      fragment: FRAGMENT_SHADER,
      transparent: true,
      depthTest: false,
      depthWrite: false,
      uniforms: {
        uTime: { value: 0 },
        uResolution: { value: [Math.max(1, rect.width) * dpr, Math.max(1, rect.height) * dpr] },
        uDpr: { value: dpr },
        uColorA: { value: [...currentA] },
        uColorB: { value: [...currentB] },
        uColorC: { value: [...currentC] },
        uRayColor: { value: [...currentRay] },
        uIsDark: { value: themeStore.isDark.value ? 1.0 : 0.0 },
      },
    });

    if (!program.program || !gl.getProgramParameter(program.program, gl.LINK_STATUS)) {
      throw new Error('Shader link failed');
    }

    mesh = new Mesh(gl, { geometry, program });
    updateCanvasSize();
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    renderer.render({ scene: mesh });
    isReady.value = true;

    resizeObserver = new ResizeObserver(() => {
      updateCanvasSize();
    });
    resizeObserver.observe(rootRef.value);

    intersectionObserver = new IntersectionObserver(
      (entries) => {
        const entry = entries[0];
        if (!entry) return;
        isIntersecting = entry.isIntersecting;
        if (isIntersecting) {
          startLoop();
        } else {
          stopLoop();
        }
      },
      { threshold: 0.01 }
    );
    intersectionObserver.observe(rootRef.value);

    document.addEventListener('visibilitychange', onVisibilityChange);

    startLoop();
  } catch {
    webglFailed.value = true;
    destroyWebGL();
  }
}

watch(
  () => perfState.tier,
  (newTier) => {
    if (newTier === 'low' || !useWebGL.value) {
      destroyWebGL();
    } else if (renderer) {
      updateCanvasSize();
      resetFpsCounters(performance.now());
    }
  }
);

watch(useWebGL, (enabled) => {
  if (enabled && !renderer) {
    initWebGL();
  } else if (!enabled && renderer) {
    destroyWebGL();
  }
});

onMounted(() => {
  if (useWebGL.value) {
    initWebGL();
  }
});

onUnmounted(() => {
  isUnmounted = true;
  destroyWebGL();
});
</script>
