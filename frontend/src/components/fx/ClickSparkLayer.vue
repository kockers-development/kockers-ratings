<template>
  <canvas
    v-if="isEnabled"
    ref="canvasRef"
    class="pointer-events-none fixed inset-0 z-[70]"
    aria-hidden="true"
  />
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue';
import { themeStore } from '@/store/themeStore';
import { usePerformanceTier } from '@/composables/usePerformanceTier';

const MAX_PARTICLES = 96;

const { perfState, canAnimate, getTargetDpr } = usePerformanceTier();
const canvasRef = ref(null);

const isEnabled = computed(() => canAnimate.value && perfState.tier !== 'low');

let ctx = null;
let dpr = 1;
let width = 0;
let height = 0;
let rafId = null;
let listenersBound = false;
let isUnmounted = false;
let sparks = [];
let lastPointer = { x: 0, y: 0 };

function readThemeColors() {
  const dark = themeStore.isDark.value;
  if (typeof document === 'undefined') {
    return {
      accent: dark ? '#3DF066' : '#32E05B',
      ink: dark ? '#040818' : '#0B1536',
      starLight: dark ? '#F5F8FF' : '#FFFFFF',
    };
  }
  const styles = getComputedStyle(document.documentElement);
  const accent = styles.getPropertyValue('--tier-accent').trim() || (dark ? '#3DF066' : '#32E05B');
  const ink = dark ? '#040818' : styles.getPropertyValue('--tier-ink').trim() || '#0B1536';
  const starLight = dark ? '#F5F8FF' : '#FFFFFF';
  return { accent, ink, starLight };
}

function resizeCanvas() {
  const canvas = canvasRef.value;
  if (!canvas || typeof window === 'undefined') return;
  dpr = getTargetDpr();
  width = window.innerWidth;
  height = window.innerHeight;
  canvas.width = Math.max(1, Math.floor(width * dpr));
  canvas.height = Math.max(1, Math.floor(height * dpr));
  canvas.style.width = `${width}px`;
  canvas.style.height = `${height}px`;
  ctx = canvas.getContext('2d');
  if (ctx) {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
}

function stopLoop() {
  if (rafId !== null) {
    cancelAnimationFrame(rafId);
    rafId = null;
  }
}

function clearCanvas() {
  if (ctx && width > 0 && height > 0) {
    ctx.clearRect(0, 0, width, height);
  }
}

function drawFourPointStar(context, radius) {
  const inner = radius * 0.28;
  context.beginPath();
  context.moveTo(0, -radius);
  context.quadraticCurveTo(inner * 0.55, -inner * 0.55, radius, 0);
  context.quadraticCurveTo(inner * 0.55, inner * 0.55, 0, radius);
  context.quadraticCurveTo(-inner * 0.55, inner * 0.55, -radius, 0);
  context.quadraticCurveTo(-inner * 0.55, -inner * 0.55, 0, -radius);
  context.closePath();
}

function drawGraphicRay(context, length, thickness) {
  const halfT = thickness * 0.5;
  context.beginPath();
  context.moveTo(0, -halfT * 0.65);
  context.lineTo(length, 0);
  context.lineTo(0, halfT * 0.65);
  context.lineTo(-length * 0.18, 0);
  context.closePath();
}

function easeOutCubic(t) {
  return 1 - Math.pow(1 - t, 3);
}

function renderFrame(now) {
  rafId = null;
  if (!isEnabled.value || !ctx || document.hidden) {
    sparks = [];
    clearCanvas();
    return;
  }

  clearCanvas();
  const nextSparks = [];

  for (let i = 0; i < sparks.length; i += 1) {
    const p = sparks[i];
    const age = now - p.start;
    if (age >= p.duration) continue;

    const t = Math.max(0, Math.min(1, age / p.duration));
    const eased = easeOutCubic(t);
    const dist = p.distance * eased;
    const x = p.x + Math.cos(p.angle) * dist;
    const y = p.y + Math.sin(p.angle) * dist + p.gravity * t * t;
    const alpha = t < 0.72 ? 1 : 1 - (t - 0.72) / 0.28;
    const scale = 1 - t * 0.45;

    ctx.save();
    ctx.globalAlpha = Math.max(0, Math.min(1, alpha));
    ctx.translate(x, y);

    if (p.kind === 'star') {
      ctx.rotate(p.spinStart + p.spinSpeed * t);
      drawFourPointStar(ctx, p.size * scale);
    } else {
      ctx.rotate(p.angle);
      drawGraphicRay(ctx, p.size * (1.15 - t * 0.6), p.thickness * scale);
    }

    ctx.fillStyle = p.fill;
    ctx.fill();
    ctx.lineWidth = p.strokeWidth;
    ctx.lineJoin = 'round';
    ctx.strokeStyle = p.ink;
    ctx.stroke();
    ctx.restore();

    nextSparks.push(p);
  }

  sparks = nextSparks;

  // 0% CPU in idle: stop RAF immediately when no sparks remain
  if (sparks.length > 0 && isEnabled.value) {
    rafId = requestAnimationFrame(renderFrame);
  } else {
    clearCanvas();
  }
}

function startLoop() {
  if (rafId !== null || !isEnabled.value || !sparks.length) return;
  if (!ctx) {
    resizeCanvas();
  }
  rafId = requestAnimationFrame(renderFrame);
}

function spawnBurst({ x, y, count = 8, color = '', boost = false }) {
  if (!isEnabled.value || document.hidden) return;

  const { accent, ink, starLight } = readThemeColors();
  const baseFill = color || accent;
  const clampedCount = Math.max(4, Math.min(24, Math.round(count)));
  const now = performance.now();
  const baseAngleOffset = Math.random() * Math.PI * 2;

  for (let i = 0; i < clampedCount; i += 1) {
    const jitter = (Math.random() - 0.5) * 0.34;
    const angle = baseAngleOffset + (i / clampedCount) * Math.PI * 2 + jitter;
    const isStar = boost ? i % 2 === 0 : i % 4 === 0;

    const speedDistance = boost
      ? 36 + Math.random() * 44
      : 22 + Math.random() * 24;

    const duration = boost
      ? 420 + Math.random() * 200
      : 320 + Math.random() * 140;

    const starFill = i % 3 === 0 ? starLight : baseFill;

    sparks.push({
      x,
      y,
      angle,
      distance: speedDistance,
      gravity: boost ? 16 : 6,
      duration,
      start: now,
      kind: isStar ? 'star' : 'ray',
      size: isStar ? (boost ? 7.5 + Math.random() * 3.5 : 5.5 + Math.random() * 2.5) : boost ? 13 + Math.random() * 6 : 9 + Math.random() * 5,
      thickness: boost ? 5.2 : 4.2,
      strokeWidth: boost ? 1.7 : 1.45,
      spinStart: Math.random() * Math.PI,
      spinSpeed: (Math.random() > 0.5 ? 1 : -1) * (1.4 + Math.random() * 1.8),
      fill: isStar ? starFill : baseFill,
      ink,
    });
  }

  if (sparks.length > MAX_PARTICLES) {
    sparks.splice(0, sparks.length - MAX_PARTICLES);
  }

  startLoop();
}

function onPointerDown(e) {
  if (e.pointerType === 'mouse' && e.button !== 0) return;
  lastPointer = { x: e.clientX, y: e.clientY };
  spawnBurst({
    x: e.clientX,
    y: e.clientY,
    count: 8,
    boost: false,
  });
}

function onCustomSpark(e) {
  const detail = e?.detail || {};
  const fallbackX = lastPointer.x || (typeof window !== 'undefined' ? window.innerWidth * 0.5 : 0);
  const fallbackY = lastPointer.y || (typeof window !== 'undefined' ? window.innerHeight * 0.35 : 0);
  const x = Number.isFinite(detail.x) ? detail.x : fallbackX;
  const y = Number.isFinite(detail.y) ? detail.y : fallbackY;
  const boost = Boolean(detail.boost);
  const count = Number.isFinite(detail.count) ? detail.count : boost ? 16 : 10;

  spawnBurst({
    x,
    y,
    count,
    color: typeof detail.color === 'string' ? detail.color : '',
    boost,
  });
}

function onVisibilityChange() {
  if (document.hidden) {
    sparks = [];
    stopLoop();
    clearCanvas();
  }
}

function bindListeners() {
  if (listenersBound || typeof window === 'undefined') return;
  window.addEventListener('pointerdown', onPointerDown, { passive: true });
  window.addEventListener('kockers:spark', onCustomSpark);
  window.addEventListener('resize', resizeCanvas, { passive: true });
  document.addEventListener('visibilitychange', onVisibilityChange);
  listenersBound = true;
}

function unbindListeners() {
  if (listenersBound && typeof window !== 'undefined') {
    window.removeEventListener('pointerdown', onPointerDown);
    window.removeEventListener('kockers:spark', onCustomSpark);
    window.removeEventListener('resize', resizeCanvas);
    document.removeEventListener('visibilitychange', onVisibilityChange);
  }
  listenersBound = false;
  sparks = [];
  stopLoop();
  clearCanvas();
  ctx = null;
}

watch(isEnabled, async (active) => {
  if (active) {
    await nextTick();
    if (isUnmounted || !isEnabled.value) return;
    resizeCanvas();
    bindListeners();
  } else {
    unbindListeners();
  }
});

watch(
  () => perfState.tier,
  () => {
    if (isEnabled.value && canvasRef.value) {
      resizeCanvas();
    }
  }
);

onMounted(async () => {
  if (isEnabled.value) {
    await nextTick();
    if (isUnmounted || !isEnabled.value) return;
    resizeCanvas();
    bindListeners();
  }
});

onUnmounted(() => {
  isUnmounted = true;
  unbindListeners();
});
</script>
