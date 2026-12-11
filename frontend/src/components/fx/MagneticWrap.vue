<template>
  <component
    :is="as"
    ref="wrapRef"
    class="inline-flex"
  >
    <slot />
  </component>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { usePerformanceTier } from '@/composables/usePerformanceTier';

const props = defineProps({
  strength: { type: Number, default: 0.24 },
  maxOffset: { type: Number, default: 8 },
  disabled: { type: Boolean, default: false },
  as: { type: String, default: 'div' },
});

const { canUsePointerFX } = usePerformanceTier();
const wrapRef = ref(null);
const isActive = computed(() => canUsePointerFX.value && !props.disabled);

let rafId = null;
let listenersBound = false;
let isHovered = false;
let lastTime = 0;

let currX = 0;
let currY = 0;
let targetX = 0;
let targetY = 0;

function stopLoop() {
  if (rafId !== null) {
    cancelAnimationFrame(rafId);
    rafId = null;
  }
  if (wrapRef.value) {
    wrapRef.value.style.willChange = '';
  }
  lastTime = 0;
}

function resetTransform() {
  const el = wrapRef.value;
  if (el) {
    el.style.transform = '';
    el.style.willChange = '';
  }
  currX = 0;
  currY = 0;
  targetX = 0;
  targetY = 0;
}

function tick(now) {
  rafId = null;
  const el = wrapRef.value;
  if (!el || !isActive.value) {
    stopLoop();
    resetTransform();
    return;
  }

  const dt = lastTime ? Math.min(0.05, (now - lastTime) / 1000) : 0.016;
  lastTime = now;

  const factor = 1 - Math.exp(-dt * 15);
  currX += (targetX - currX) * factor;
  currY += (targetY - currY) * factor;

  if (isHovered) {
    const settledAtTarget =
      Math.abs(targetX - currX) < 0.05 && Math.abs(targetY - currY) < 0.05;

    if (settledAtTarget) {
      currX = targetX;
      currY = targetY;
      el.style.transform = `translate3d(${currX.toFixed(2)}px, ${currY.toFixed(2)}px, 0)`;
      stopLoop();
      return;
    }
  } else if (Math.abs(currX) < 0.05 && Math.abs(currY) < 0.05) {
    stopLoop();
    resetTransform();
    return;
  }

  el.style.transform = `translate3d(${currX.toFixed(2)}px, ${currY.toFixed(2)}px, 0)`;
  rafId = requestAnimationFrame(tick);
}

function ensureRunning() {
  if (rafId !== null || !isActive.value) return;
  if (wrapRef.value) {
    wrapRef.value.style.willChange = 'transform';
  }
  lastTime = performance.now();
  rafId = requestAnimationFrame(tick);
}

function clampOffset(val) {
  const limit = Math.max(0, props.maxOffset);
  return Math.max(-limit, Math.min(limit, val));
}

function updateTarget(e) {
  const el = wrapRef.value;
  if (!el) return;
  const rect = el.getBoundingClientRect();
  if (rect.width <= 0 || rect.height <= 0) return;

  const baseCenterX = rect.left + rect.width / 2 - currX;
  const baseCenterY = rect.top + rect.height / 2 - currY;
  const dx = (e.clientX - baseCenterX) * props.strength;
  const dy = (e.clientY - baseCenterY) * props.strength;
  targetX = clampOffset(dx);
  targetY = clampOffset(dy);
}

function onPointerEnter(e) {
  isHovered = true;
  updateTarget(e);
  ensureRunning();
}

function onPointerMove(e) {
  if (!isHovered) isHovered = true;
  updateTarget(e);
  ensureRunning();
}

function onPointerLeave() {
  isHovered = false;
  targetX = 0;
  targetY = 0;
  ensureRunning();
}

function bindListeners() {
  const el = wrapRef.value;
  if (!el || listenersBound) return;
  el.addEventListener('pointerenter', onPointerEnter, { passive: true });
  el.addEventListener('pointermove', onPointerMove, { passive: true });
  el.addEventListener('pointerleave', onPointerLeave, { passive: true });
  listenersBound = true;
}

function unbindListeners() {
  const el = wrapRef.value;
  if (el && listenersBound) {
    el.removeEventListener('pointerenter', onPointerEnter);
    el.removeEventListener('pointermove', onPointerMove);
    el.removeEventListener('pointerleave', onPointerLeave);
  }
  listenersBound = false;
  isHovered = false;
  stopLoop();
  resetTransform();
}

watch(isActive, (active) => {
  if (active) {
    bindListeners();
  } else {
    unbindListeners();
  }
});

onMounted(() => {
  if (isActive.value) {
    bindListeners();
  }
});

onUnmounted(() => {
  unbindListeners();
});
</script>
