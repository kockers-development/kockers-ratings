<template>
  <component
    :is="as"
    ref="hostRef"
    class="spotlight-host relative"
  >
    <div
      v-if="canUsePointerFX"
      class="spotlight-layer pointer-events-none absolute inset-0 -z-10 overflow-hidden"
      :class="clipClass"
      :style="layerVars"
      aria-hidden="true"
    />
    <slot />
  </component>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { usePerformanceTier } from '@/composables/usePerformanceTier';

const props = defineProps({
  as: { type: String, default: 'div' },
  spotlightColor: {
    type: String,
    default: 'var(--tier-accent-soft, rgba(163, 216, 66, 0.28))',
  },
  radius: { type: Number, default: 320 },
  clipClass: { type: String, default: 'rounded-[inherit]' },
});

const { canUsePointerFX } = usePerformanceTier();
const hostRef = ref(null);

const layerVars = computed(() => ({
  '--spot-color': props.spotlightColor,
  '--spot-radius': `${Math.max(80, props.radius)}px`,
}));

let rafId = null;
let listenersBound = false;
let isHovered = false;
let lastTime = 0;

let currX = 0;
let currY = 0;
let currOp = 0;
let targetX = 0;
let targetY = 0;
let targetOp = 0;
let hasPointerCoords = false;

function stopLoop() {
  if (rafId !== null) {
    cancelAnimationFrame(rafId);
    rafId = null;
  }
  lastTime = 0;
}

function clearVars() {
  const el = hostRef.value;
  if (!el) return;
  el.style.removeProperty('--spot-x');
  el.style.removeProperty('--spot-y');
  el.style.removeProperty('--spot-opacity');
}

function writeVars() {
  const el = hostRef.value;
  if (!el) return;
  el.style.setProperty('--spot-x', `${currX.toFixed(1)}px`);
  el.style.setProperty('--spot-y', `${currY.toFixed(1)}px`);
  el.style.setProperty('--spot-opacity', currOp.toFixed(3));
}

function tick(now) {
  rafId = null;
  if (!canUsePointerFX.value || !hostRef.value) {
    stopLoop();
    clearVars();
    return;
  }

  const dt = lastTime ? Math.min(0.05, (now - lastTime) / 1000) : 0.016;
  lastTime = now;

  const posFactor = 1 - Math.exp(-dt * 18);
  const opFactor = 1 - Math.exp(-dt * 12);

  currX += (targetX - currX) * posFactor;
  currY += (targetY - currY) * posFactor;
  currOp += (targetOp - currOp) * opFactor;

  writeVars();

  if (isHovered) {
    const settledAtTarget =
      Math.abs(targetX - currX) < 0.1 &&
      Math.abs(targetY - currY) < 0.1 &&
      Math.abs(targetOp - currOp) < 0.005;

    if (settledAtTarget) {
      currX = targetX;
      currY = targetY;
      currOp = targetOp;
      writeVars();
      stopLoop();
      return;
    }
  } else if (currOp < 0.005) {
    currOp = 0;
    clearVars();
    stopLoop();
    return;
  }

  rafId = requestAnimationFrame(tick);
}

function ensureRunning() {
  if (rafId !== null || !canUsePointerFX.value) return;
  lastTime = performance.now();
  rafId = requestAnimationFrame(tick);
}

function updatePointer(e) {
  const el = hostRef.value;
  if (!el) return;
  const rect = el.getBoundingClientRect();
  targetX = e.clientX - rect.left;
  targetY = e.clientY - rect.top;
  if (!hasPointerCoords) {
    currX = targetX;
    currY = targetY;
    hasPointerCoords = true;
  }
}

function onPointerEnter(e) {
  isHovered = true;
  hasPointerCoords = false;
  updatePointer(e);
  targetOp = 1;
  ensureRunning();
}

function onPointerMove(e) {
  if (!isHovered) {
    isHovered = true;
    targetOp = 1;
  }
  updatePointer(e);
  ensureRunning();
}

function onPointerLeave() {
  isHovered = false;
  targetOp = 0;
  ensureRunning();
}

function bindListeners() {
  const el = hostRef.value;
  if (!el || listenersBound) return;
  el.addEventListener('pointerenter', onPointerEnter, { passive: true });
  el.addEventListener('pointermove', onPointerMove, { passive: true });
  el.addEventListener('pointerleave', onPointerLeave, { passive: true });
  listenersBound = true;
}

function unbindListeners() {
  const el = hostRef.value;
  if (el && listenersBound) {
    el.removeEventListener('pointerenter', onPointerEnter);
    el.removeEventListener('pointermove', onPointerMove);
    el.removeEventListener('pointerleave', onPointerLeave);
  }
  listenersBound = false;
  isHovered = false;
  hasPointerCoords = false;
  stopLoop();
  clearVars();
}

watch(canUsePointerFX, (active) => {
  if (active) {
    bindListeners();
  } else {
    unbindListeners();
  }
});

onMounted(() => {
  if (canUsePointerFX.value) {
    bindListeners();
  }
});

onUnmounted(() => {
  unbindListeners();
});
</script>
