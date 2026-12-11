<template>
  <span
    ref="elRef"
    class="tabular-nums"
  >{{ prefix }}{{ formattedValue }}{{ suffix }}</span>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { usePerformanceTier } from '@/composables/usePerformanceTier';

const props = defineProps({
  value: { type: Number, required: true },
  decimals: { type: Number, default: 2 },
  duration: { type: Number, default: 460 },
  prefix: { type: String, default: '' },
  suffix: { type: String, default: '' },
  animateOnMount: { type: Boolean, default: true },
});

const { canAnimate } = usePerformanceTier();
const elRef = ref(null);

function safeNumber(val) {
  const num = Number(val);
  return Number.isFinite(num) ? num : 0;
}

const currentValue = ref(props.animateOnMount && canAnimate.value ? 0 : safeNumber(props.value));
let rafId = null;
let observer = null;
let hasMountedRevealed = !props.animateOnMount;

const formattedValue = computed(() => {
  const digits = Math.max(0, Math.min(6, Math.trunc(props.decimals)));
  return currentValue.value.toFixed(digits);
});

function easeOutExpo(t) {
  return t >= 1 ? 1 : 1 - Math.pow(2, -10 * t);
}

function stopAnimation() {
  if (rafId !== null) {
    cancelAnimationFrame(rafId);
    rafId = null;
  }
}

function cleanupObserver() {
  if (observer) {
    observer.disconnect();
    observer = null;
  }
}

function animateTo(targetRaw, fromOverride = null) {
  stopAnimation();
  const target = safeNumber(targetRaw);

  if (!canAnimate.value || props.duration <= 0) {
    currentValue.value = target;
    return;
  }

  const startVal = fromOverride !== null ? safeNumber(fromOverride) : currentValue.value;
  if (Math.abs(target - startVal) < 0.00001) {
    currentValue.value = target;
    return;
  }

  const startTime = performance.now();
  const tick = (now) => {
    rafId = null;
    const progress = Math.min(1, Math.max(0, (now - startTime) / props.duration));
    const eased = easeOutExpo(progress);
    currentValue.value = startVal + (target - startVal) * eased;

    if (progress < 1) {
      rafId = requestAnimationFrame(tick);
    } else {
      currentValue.value = target;
    }
  };

  rafId = requestAnimationFrame(tick);
}

watch(
  () => props.value,
  (newVal) => {
    if (!canAnimate.value) {
      stopAnimation();
      currentValue.value = safeNumber(newVal);
      return;
    }
    if (hasMountedRevealed) {
      animateTo(newVal);
    }
  }
);

watch(canAnimate, (enabled) => {
  if (!enabled) {
    stopAnimation();
    cleanupObserver();
    hasMountedRevealed = true;
    currentValue.value = safeNumber(props.value);
  }
});

onMounted(() => {
  if (!canAnimate.value || !props.animateOnMount) {
    currentValue.value = safeNumber(props.value);
    hasMountedRevealed = true;
    return;
  }

  const el = elRef.value;
  if (!el) {
    hasMountedRevealed = true;
    animateTo(props.value, 0);
    return;
  }

  const rect = el.getBoundingClientRect();
  const viewH = window.innerHeight || document.documentElement.clientHeight;
  if (rect.top < viewH * 0.98 && rect.bottom > 0) {
    hasMountedRevealed = true;
    animateTo(props.value, 0);
    return;
  }

  observer = new IntersectionObserver(
    (entries) => {
      const entry = entries[0];
      if (!entry || !entry.isIntersecting) return;
      cleanupObserver();
      hasMountedRevealed = true;
      animateTo(props.value, 0);
    },
    { threshold: 0.1 }
  );
  observer.observe(el);
});

onUnmounted(() => {
  stopAnimation();
  cleanupObserver();
});
</script>
