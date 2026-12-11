<template>
  <div
    ref="hostRef"
    class="tilt-holo-host h-full min-w-0"
  >
    <div
      ref="stageRef"
      class="relative h-full min-w-0 overflow-visible"
      :class="{
        'tilt-holo-stage': isActive,
        'is-engaged': isActive && isEngaged,
        'is-tilting': isActive && isAnimating,
      }"
    >
      <slot />
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { usePerformanceTier } from '@/composables/usePerformanceTier';

const props = defineProps({
  maxTilt: { type: Number, default: 5.5 },
  scale: { type: Number, default: 1.015 },
  glare: { type: Boolean, default: true },
  tier: { type: String, default: 'unrated' },
  disabled: { type: Boolean, default: false },
  roundedClass: { type: String, default: 'rounded-[inherit]' },
  glareClipClass: { type: String, default: '' },
});

const { canUsePointerFX } = usePerformanceTier();

const hostRef = ref(null);
const stageRef = ref(null);
const isAnimating = ref(false);
const isEngaged = ref(false);

const isActive = computed(() => canUsePointerFX.value && !props.disabled);

let rafId = null;
let listenersBound = false;
let isHovered = false;
let isPressed = false;
let lastTime = 0;

const current = {
  rx: 0,
  ry: 0,
  scale: 1,
  gx: 50,
  gy: 50,
  op: 0,
  px: 0,
  py: 0,
};

const target = {
  rx: 0,
  ry: 0,
  scale: 1,
  gx: 50,
  gy: 50,
  op: 0,
  px: 0,
  py: 0,
};

function clearStageVars() {
  const el = stageRef.value;
  if (!el) return;
  el.style.removeProperty('--tilt-rx');
  el.style.removeProperty('--tilt-ry');
  el.style.removeProperty('--tilt-scale');
  el.style.removeProperty('--glare-x');
  el.style.removeProperty('--glare-y');
  el.style.removeProperty('--glare-opacity');
  el.style.removeProperty('--parallax-x');
  el.style.removeProperty('--parallax-y');
}

function writeStageVars() {
  const el = stageRef.value;
  if (!el) return;
  el.style.setProperty('--tilt-rx', `${current.rx.toFixed(3)}deg`);
  el.style.setProperty('--tilt-ry', `${current.ry.toFixed(3)}deg`);
  el.style.setProperty('--tilt-scale', current.scale.toFixed(4));
  el.style.setProperty('--glare-x', `${current.gx.toFixed(2)}%`);
  el.style.setProperty('--glare-y', `${current.gy.toFixed(2)}%`);
  el.style.setProperty('--glare-opacity', current.op.toFixed(3));
  el.style.setProperty('--parallax-x', `${current.px.toFixed(2)}px`);
  el.style.setProperty('--parallax-y', `${current.py.toFixed(2)}px`);
}

function stopAnimation() {
  if (rafId !== null) {
    cancelAnimationFrame(rafId);
    rafId = null;
  }
  lastTime = 0;
  isAnimating.value = false;
}

function tick(now) {
  rafId = null;
  if (!isActive.value || !stageRef.value) {
    stopAnimation();
    clearStageVars();
    return;
  }

  const dt = lastTime ? Math.min(0.05, (now - lastTime) / 1000) : 0.016;
  lastTime = now;

  // Frame-rate independent spring lerp
  const factor = 1 - Math.exp(-dt * 15);
  current.rx += (target.rx - current.rx) * factor;
  current.ry += (target.ry - current.ry) * factor;
  current.scale += (target.scale - current.scale) * factor;
  current.gx += (target.gx - current.gx) * factor;
  current.gy += (target.gy - current.gy) * factor;
  current.op += (target.op - current.op) * factor;
  current.px += (target.px - current.px) * factor;
  current.py += (target.py - current.py) * factor;

  writeStageVars();

  if (isHovered || isPressed) {
    const settledAtTarget =
      Math.abs(target.rx - current.rx) < 0.02 &&
      Math.abs(target.ry - current.ry) < 0.02 &&
      Math.abs(target.scale - current.scale) < 0.0005 &&
      Math.abs(target.gx - current.gx) < 0.05 &&
      Math.abs(target.gy - current.gy) < 0.05 &&
      Math.abs(target.op - current.op) < 0.005 &&
      Math.abs(target.px - current.px) < 0.05 &&
      Math.abs(target.py - current.py) < 0.05;

    if (settledAtTarget) {
      current.rx = target.rx;
      current.ry = target.ry;
      current.scale = target.scale;
      current.gx = target.gx;
      current.gy = target.gy;
      current.op = target.op;
      current.px = target.px;
      current.py = target.py;
      writeStageVars();
      stopAnimation();
      return;
    }
  } else {
    const settledAtRest =
      Math.abs(current.rx) < 0.02 &&
      Math.abs(current.ry) < 0.02 &&
      Math.abs(current.scale - 1) < 0.0005 &&
      Math.abs(current.op) < 0.005 &&
      Math.abs(current.px) < 0.05 &&
      Math.abs(current.py) < 0.05;

    if (settledAtRest) {
      current.rx = 0;
      current.ry = 0;
      current.scale = 1;
      current.op = 0;
      current.px = 0;
      current.py = 0;
      isEngaged.value = false;
      clearStageVars();
      stopAnimation();
      return;
    }
  }

  rafId = requestAnimationFrame(tick);
}

function ensureRunning() {
  if (rafId !== null || !isActive.value) return;
  isAnimating.value = true;
  lastTime = performance.now();
  rafId = requestAnimationFrame(tick);
}

function updateTargetsFromPointer(e) {
  const el = hostRef.value;
  if (!el) return;
  const rect = el.getBoundingClientRect();
  if (rect.width <= 0 || rect.height <= 0) return;

  const nx = Math.min(0.5, Math.max(-0.5, (e.clientX - rect.left) / rect.width - 0.5));
  const ny = Math.min(0.5, Math.max(-0.5, (e.clientY - rect.top) / rect.height - 0.5));

  target.rx = -ny * 2 * props.maxTilt;
  target.ry = nx * 2 * props.maxTilt;
  target.scale = isPressed ? 0.992 : props.scale;
  target.gx = (nx + 0.5) * 100;
  target.gy = (ny + 0.5) * 100;
  target.op = props.glare ? 1 : 0;
  target.px = nx * 10;
  target.py = ny * 10;
}

function onPointerEnter(e) {
  isHovered = true;
  isEngaged.value = true;
  updateTargetsFromPointer(e);
  ensureRunning();
}

function onPointerMove(e) {
  if (!isHovered) isHovered = true;
  if (!isEngaged.value) isEngaged.value = true;
  updateTargetsFromPointer(e);
  ensureRunning();
}

function onPointerDown(e) {
  if (e.pointerType === 'mouse' && e.button !== 0) return;
  isPressed = true;
  isEngaged.value = true;
  target.scale = 0.992;
  ensureRunning();
}

function onPointerUp() {
  if (!isPressed) return;
  isPressed = false;
  target.scale = isHovered ? props.scale : 1;
  ensureRunning();
}

function onPointerLeave() {
  isHovered = false;
  isPressed = false;
  target.rx = 0;
  target.ry = 0;
  target.scale = 1;
  target.op = 0;
  target.px = 0;
  target.py = 0;
  ensureRunning();
}

function bindListeners() {
  const el = hostRef.value;
  if (!el || listenersBound) return;
  el.addEventListener('pointerenter', onPointerEnter, { passive: true });
  el.addEventListener('pointermove', onPointerMove, { passive: true });
  el.addEventListener('pointerdown', onPointerDown, { passive: true });
  el.addEventListener('pointerup', onPointerUp, { passive: true });
  el.addEventListener('pointercancel', onPointerUp, { passive: true });
  el.addEventListener('pointerleave', onPointerLeave, { passive: true });
  listenersBound = true;
}

function unbindListeners() {
  const el = hostRef.value;
  if (el && listenersBound) {
    el.removeEventListener('pointerenter', onPointerEnter);
    el.removeEventListener('pointermove', onPointerMove);
    el.removeEventListener('pointerdown', onPointerDown);
    el.removeEventListener('pointerup', onPointerUp);
    el.removeEventListener('pointercancel', onPointerUp);
    el.removeEventListener('pointerleave', onPointerLeave);
  }
  listenersBound = false;
  isHovered = false;
  isPressed = false;
  isEngaged.value = false;
  stopAnimation();
  clearStageVars();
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
