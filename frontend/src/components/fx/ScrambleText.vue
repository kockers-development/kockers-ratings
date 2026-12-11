<template>
  <span
    ref="elRef"
    class="tabular-nums"
    @mouseenter="onMouseEnter"
    @focus="onFocus"
  >{{ displayText }}</span>
</template>

<script setup>
import { onMounted, onUnmounted, ref, watch } from 'vue';
import { usePerformanceTier } from '@/composables/usePerformanceTier';

const props = defineProps({
  text: { type: String, required: true },
  trigger: {
    type: String,
    default: 'view',
    validator: (v) => ['mount', 'hover', 'view'].includes(v),
  },
  duration: { type: Number, default: 420 },
  chars: { type: String, default: '0123456789ABCDEF/+*#' },
});

const { canAnimate } = usePerformanceTier();

const elRef = ref(null);
const displayText = ref(props.text);

let rafId = null;
let observer = null;
let startTime = 0;

function stopScramble() {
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

function startScramble() {
  stopScramble();
  const targetChars = Array.from(String(props.text ?? ''));
  const pool = Array.from(props.chars || '0123456789ABCDEF/+*#');

  if (!canAnimate.value || !targetChars.length || !pool.length || props.duration <= 0) {
    displayText.value = props.text;
    return;
  }

  startTime = performance.now();
  let lastFrameSwap = 0;

  const tick = (now) => {
    rafId = null;
    const elapsed = now - startTime;
    const progress = Math.min(1, Math.max(0, elapsed / props.duration));

    if (progress >= 1) {
      displayText.value = props.text;
      return;
    }

    // Throttle glyph permutation slightly (~24fps) so characters stay legible while sweeping
    if (now - lastFrameSwap >= 34 || lastFrameSwap === 0) {
      lastFrameSwap = now;
      const revealedCount = Math.floor(progress * targetChars.length);
      let out = '';
      for (let i = 0; i < targetChars.length; i += 1) {
        const ch = targetChars[i];
        if (i < revealedCount || /\s/.test(ch)) {
          out += ch;
        } else {
          out += pool[Math.floor(Math.random() * pool.length)];
        }
      }
      displayText.value = out;
    }

    rafId = requestAnimationFrame(tick);
  };

  rafId = requestAnimationFrame(tick);
}

function onMouseEnter() {
  if (props.trigger === 'hover' && canAnimate.value) {
    startScramble();
  }
}

function onFocus() {
  if (props.trigger === 'hover' && canAnimate.value) {
    startScramble();
  }
}

function setupTrigger() {
  stopScramble();
  cleanupObserver();

  if (!canAnimate.value) {
    displayText.value = props.text;
    return;
  }

  if (props.trigger === 'mount') {
    startScramble();
    return;
  }

  if (props.trigger === 'view' && elRef.value) {
    observer = new IntersectionObserver(
      (entries) => {
        const entry = entries[0];
        if (!entry || !entry.isIntersecting) return;
        cleanupObserver();
        startScramble();
      },
      { threshold: 0.1 }
    );
    observer.observe(elRef.value);
    return;
  }

  displayText.value = props.text;
}

watch(
  () => [props.text, props.trigger, canAnimate.value],
  () => {
    if (!canAnimate.value) {
      stopScramble();
      cleanupObserver();
      displayText.value = props.text;
      return;
    }

    if (props.trigger === 'hover') {
      displayText.value = props.text;
    } else {
      setupTrigger();
    }
  }
);

onMounted(() => {
  setupTrigger();
});

onUnmounted(() => {
  stopScramble();
  cleanupObserver();
});
</script>
