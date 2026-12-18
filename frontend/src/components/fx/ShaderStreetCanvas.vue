<template>
  <div
    ref="rootRef"
    class="pointer-events-none absolute inset-0 overflow-hidden"
    aria-hidden="true"
  >
    <canvas
      v-if="useWebGL"
      ref="canvasRef"
      class="block h-full w-full bg-transparent transition-opacity duration-150"
      :class="isReady ? 'opacity-100' : 'opacity-0'"
    />
    <!-- Crisp static screenprint halftone fallback when tier === 'low', reduced-motion is active, or WebGL is unavailable -->
    <div
      v-else
      class="absolute inset-0"
      :style="fallbackStyle"
    />
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue';
import { Mesh, Program, Renderer, Triangle } from 'ogl';
import { themeStore } from '@/store/themeStore';
import { hexToRgb01, usePerformanceTier } from '@/composables/usePerformanceTier';

const props = defineProps({
  inkColor: { type: String, default: '#0B1536' },
  accentColor: { type: String, default: '#32E05B' },
  secondaryColor: { type: String, default: '#FF4D8D' },
  surfaceDark: { type: Boolean, default: false },
  density: { type: Number, default: 1.0 },
  intensity: { type: Number, default: 0.85 },
  speed: { type: Number, default: 0.45 },
  followMouse: { type: Boolean, default: true },
});

const {
  perfState,
  canUseWebGL,
  canUsePointerFX,
  getTargetDpr,
  getTargetFps,
  reportSlowFrameWindow,
} = usePerformanceTier();

const rootRef = ref(null);
const canvasRef = ref(null);
const webglFailed = ref(false);
const isReady = ref(false);

const useWebGL = computed(() => canUseWebGL.value && !webglFailed.value);

const resolvedColors = computed(() => {
  const dark = themeStore.isDark.value;
  const onDarkSurface = dark || props.surfaceDark;
  return {
    ink: props.inkColor === '#0B1536' && onDarkSurface ? '#E8EEFF' : props.inkColor,
    accent: props.accentColor === '#32E05B' && dark ? '#3DF066' : props.accentColor,
    secondary: props.secondaryColor === '#FF4D8D' && dark ? '#FF5C97' : props.secondaryColor,
  };
});

function rgbaStr(hex, alpha) {
  const [r, g, b] = hexToRgb01(hex).map((v) => Math.round(v * 255));
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

const fallbackStyle = computed(() => {
  const spacing = Math.max(12, Math.min(28, Math.round(20 / Math.max(0.5, props.density))));
  const half = spacing / 2;
  const dark = themeStore.isDark.value || props.surfaceDark;
  const inkAlpha = Math.min(0.16, Math.max(0.04, props.intensity * (dark ? 0.11 : 0.13))).toFixed(3);
  const accAlpha = Math.min(0.18, Math.max(0.05, props.intensity * (dark ? 0.14 : 0.16))).toFixed(3);

  return {
    backgroundImage: [
      `radial-gradient(${rgbaStr(resolvedColors.value.ink, inkAlpha)} 1.35px, transparent 1.35px)`,
      `radial-gradient(${rgbaStr(resolvedColors.value.accent, accAlpha)} 1.65px, transparent 1.65px)`,
    ].join(', '),
    backgroundSize: `${spacing}px ${spacing}px, ${spacing * 2}px ${spacing * 2}px`,
    backgroundPosition: `0 0, ${half}px ${half}px`,
    WebkitMaskImage:
      'radial-gradient(ellipse 88% 82% at 68% 36%, rgba(0,0,0,1) 25%, rgba(0,0,0,0.45) 70%, rgba(0,0,0,0.1) 100%)',
    maskImage:
      'radial-gradient(ellipse 88% 82% at 68% 36%, rgba(0,0,0,1) 25%, rgba(0,0,0,0.45) 70%, rgba(0,0,0,0.1) 100%)',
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
  uniform vec2 uMouse;
  uniform float uMouseActive;
  uniform vec3 uInk;
  uniform vec3 uAccent;
  uniform vec3 uSecondary;
  uniform float uDensity;
  uniform float uIntensity;
  uniform float uSpeed;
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

  float fbm2(vec2 p) {
    float v = 0.56 * noise2(p);
    p = mat2(0.8, -0.6, 0.6, 0.8) * p * 2.04 + vec2(3.1, 7.4);
    v += 0.34 * noise2(p);
    return v;
  }

  void main() {
    float aspect = uResolution.x / max(uResolution.y, 1.0);
    float t = uTime * uSpeed;

    // Aspect-corrected organic screenprint press wave
    vec2 p = vec2((vUv.x - 0.5) * aspect, vUv.y - 0.5);
    vec2 warp = vec2(
      fbm2(p * 1.45 + vec2(t * 0.22, -t * 0.16)),
      fbm2(p * 1.45 + vec2(-t * 0.18, t * 0.21) + 5.7)
    );
    float wave = fbm2(p * 1.8 + warp * 1.1 + vec2(t * 0.12, -t * 0.09));

    // Subtle pointer ripple on desktop
    vec2 mouseDelta = vec2((vUv.x - uMouse.x) * aspect, vUv.y - uMouse.y);
    float mouseDist = length(mouseDelta);
    float pointerFocus = exp(-mouseDist * 3.8) * uMouseActive;
    float pointerRipple = sin(mouseDist * 22.0 - uTime * 2.8) * exp(-mouseDist * 5.2) * uMouseActive;

    // Screenprint halftone matrix (offset odd rows for authentic print screen angle)
    float spacing = 20.0 / clamp(uDensity, 0.5, 2.0);
    vec2 cssPos = gl_FragCoord.xy / max(uDpr, 1.0);
    float rowIndex = floor(cssPos.y / spacing);
    float rowShift = mod(rowIndex, 2.0) * 0.5 * spacing;
    vec2 gridUv = vec2((cssPos.x + rowShift) / spacing, cssPos.y / spacing);
    vec2 cellCenter = fract(gridUv) - 0.5;
    float distDot = length(cellCenter);

    // Breathing halftone dot radius driven by wave + pointer ripple
    float ridge = smoothstep(0.50, 0.84, wave + pointerFocus * 0.22 + pointerRipple * 0.14);
    float dotRadius = mix(0.085, 0.255, ridge);
    float aa = 0.075;
    float dotMask = smoothstep(dotRadius + aa, dotRadius - aa, distDot);

    // Fine ink contour isoline along press wave crest
    float contourWave = wave + pointerRipple * 0.08;
    float contourA = exp(-abs(contourWave - 0.58) * 38.0);
    float contourB = exp(-abs(contourWave - 0.72) * 44.0);
    float contour = clamp(contourA * 0.7 + contourB * 0.5, 0.0, 1.0);

    // Color mix: deep ink base + acid lime crest highlights + crisp crimson secondary touch
    vec3 dotColor = mix(uInk, uAccent, smoothstep(0.45, 0.85, ridge));
    dotColor = mix(dotColor, uSecondary, smoothstep(0.62, 0.92, warp.x) * 0.34);

    vec3 lineColor = mix(uInk, uAccent, smoothstep(0.55, 0.88, warp.y + pointerFocus * 0.3));
    lineColor = mix(lineColor, uSecondary, contourB * 0.42);

    // Clean diagonal paper sheen (adapts cleanly to light paper vs cobalt/midnight surface)
    float sheen = smoothstep(0.32, 0.78, (vUv.x * 0.75 + vUv.y * 0.55) + (warp.x - 0.5) * 0.22);
    float sheenLine = exp(-abs(vUv.x * 0.8 + vUv.y * 0.45 - 0.72 - sin(t * 0.35) * 0.06) * 14.0);
    vec3 paperReflect = mix(vec3(0.96, 0.98, 1.0), vec3(0.32, 0.52, 1.0), uIsDark);

    // Keep right/top edge airy and left typography zone ultra-clean for 100% contrast
    float edgeVignette = smoothstep(0.0, 0.16, vUv.x) * smoothstep(1.0, 0.82, vUv.x) * 0.35 + 0.65;
    float themeGain = mix(1.0, 0.72, uIsDark);
    float dotAlpha = dotMask * (0.045 + ridge * 0.14) * uIntensity * edgeVignette * themeGain;
    float lineAlpha = contour * (0.065 + pointerFocus * 0.05) * uIntensity * edgeVignette * mix(1.0, 0.85, uIsDark);
    float reflectAlpha = (sheen * 0.02 + sheenLine * 0.035) * uIntensity * mix(1.0, 0.7, uIsDark);

    float dither = (hash21(mod(gl_FragCoord.xy, 128.0) + fract(uTime) * 37.0) - 0.5) * 0.006;

    float totalAlpha = clamp(dotAlpha + lineAlpha + reflectAlpha + dither, 0.0, 0.24);
    float weightSum = max(dotAlpha + lineAlpha + reflectAlpha, 0.0001);
    vec3 combinedColor = (dotColor * dotAlpha + lineColor * lineAlpha + paperReflect * reflectAlpha) / weightSum;
    vec3 finalRgb = clamp(combinedColor + dither, 0.0, 1.0);

    // Premultiplied-safe alpha output
    gl_FragColor = vec4(finalRgb * totalAlpha, totalAlpha);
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

const targetInk = [...hexToRgb01(resolvedColors.value.ink)];
const targetAccent = [...hexToRgb01(resolvedColors.value.accent)];
const targetSecondary = [...hexToRgb01(resolvedColors.value.secondary)];
const targetMouse = [0.65, 0.5];
let targetMouseActive = 0;

const currentInk = [...targetInk];
const currentAccent = [...targetAccent];
const currentSecondary = [...targetSecondary];
const currentMouse = [...targetMouse];
let currentMouseActive = 0;
let currentIntensity = props.intensity;

function lerpVec(curr, target, factor) {
  for (let i = 0; i < curr.length; i += 1) {
    const diff = target[i] - curr[i];
    if (Math.abs(diff) > 0.0005) {
      curr[i] += diff * factor;
    } else {
      curr[i] = target[i];
    }
  }
}

function syncTargetsFromProps() {
  const ink = hexToRgb01(resolvedColors.value.ink);
  const acc = hexToRgb01(resolvedColors.value.accent);
  const sec = hexToRgb01(resolvedColors.value.secondary);
  for (let i = 0; i < 3; i += 1) {
    targetInk[i] = ink[i];
    targetAccent[i] = acc[i];
    targetSecondary[i] = sec[i];
  }
}

watch(
  () => [props.inkColor, props.accentColor, props.secondaryColor, props.surfaceDark, themeStore.isDark.value],
  syncTargetsFromProps
);

function updateCanvasSize() {
  if (!renderer || !rootRef.value || !program) return;
  const rect = rootRef.value.getBoundingClientRect();
  const w = Math.max(1, Math.round(rect.width));
  const h = Math.max(1, Math.round(rect.height));
  const dpr = getTargetDpr();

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

  const lerpAlpha = 1 - Math.exp(-dt * 4.5);
  lerpVec(currentInk, targetInk, lerpAlpha);
  lerpVec(currentAccent, targetAccent, lerpAlpha);
  lerpVec(currentSecondary, targetSecondary, lerpAlpha);
  lerpVec(currentMouse, targetMouse, 1 - Math.exp(-dt * 7.5));
  currentMouseActive += (targetMouseActive - currentMouseActive) * (1 - Math.exp(-dt * 5.0));
  currentIntensity += (props.intensity - currentIntensity) * lerpAlpha;

  const u = program.uniforms;
  u.uTime.value = ((now - startTime - accumulatedPause) / 1000) % 3600;
  u.uMouse.value[0] = currentMouse[0];
  u.uMouse.value[1] = currentMouse[1];
  u.uMouseActive.value = currentMouseActive;
  for (let i = 0; i < 3; i += 1) {
    u.uInk.value[i] = currentInk[i];
    u.uAccent.value[i] = currentAccent[i];
    u.uSecondary.value[i] = currentSecondary[i];
  }
  u.uDensity.value = props.density;
  u.uIntensity.value = currentIntensity;
  u.uSpeed.value = props.speed;
  u.uIsDark.value = themeStore.isDark.value || props.surfaceDark ? 1.0 : 0.0;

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

function onPointerMove(e) {
  if (!props.followMouse || !canUsePointerFX.value || !rootRef.value) return;
  const rect = rootRef.value.getBoundingClientRect();
  if (rect.width <= 0 || rect.height <= 0) return;

  const inside =
    e.clientX >= rect.left &&
    e.clientX <= rect.right &&
    e.clientY >= rect.top &&
    e.clientY <= rect.bottom;

  if (!inside) {
    targetMouseActive = 0;
    return;
  }

  targetMouse[0] = Math.min(1, Math.max(0, (e.clientX - rect.left) / rect.width));
  targetMouse[1] = Math.min(1, Math.max(0, 1 - (e.clientY - rect.top) / rect.height));
  targetMouseActive = 1;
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
  isReady.value = false;
  stopLoop();

  if (boundCanvas) {
    boundCanvas.style.opacity = '0';
  }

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
  if (typeof window !== 'undefined') {
    window.removeEventListener('pointermove', onPointerMove);
  }
  if (boundCanvas) {
    boundCanvas.removeEventListener('webglcontextlost', onContextLost);
    boundCanvas.removeEventListener('webglcontextrestored', onContextRestored);
    boundCanvas = null;
  }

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
    syncTargetsFromProps();
    for (let i = 0; i < 3; i += 1) {
      currentInk[i] = targetInk[i];
      currentAccent[i] = targetAccent[i];
      currentSecondary[i] = targetSecondary[i];
    }

    boundCanvas = canvasRef.value;
    boundCanvas.addEventListener('webglcontextlost', onContextLost, false);
    boundCanvas.addEventListener('webglcontextrestored', onContextRestored, false);

    const geometry = new Triangle(gl);
    const rect = rootRef.value.getBoundingClientRect();
    const dpr = getTargetDpr();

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
        uMouse: { value: [...currentMouse] },
        uMouseActive: { value: currentMouseActive },
        uInk: { value: [...currentInk] },
        uAccent: { value: [...currentAccent] },
        uSecondary: { value: [...currentSecondary] },
        uDensity: { value: props.density },
        uIntensity: { value: currentIntensity },
        uSpeed: { value: props.speed },
        uIsDark: { value: themeStore.isDark.value || props.surfaceDark ? 1.0 : 0.0 },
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
    window.addEventListener('pointermove', onPointerMove, { passive: true });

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
