<template>
  <component
    :is="tag"
    ref="rootRef"
  >
    <slot />
  </component>
</template>

<script setup>
import { onMounted, onUnmounted, ref, watch } from 'vue';
import gsap from 'gsap';
import { usePerformanceTier } from '@/composables/usePerformanceTier';

const props = defineProps({
  tag: { type: String, default: 'div' },
  y: { type: Number, default: 26 },
  delay: { type: Number, default: 0 },
  duration: { type: Number, default: 0.58 },
  scale: { type: Number, default: 0.985 },
  once: { type: Boolean, default: true },
});

const { canAnimate } = usePerformanceTier();
const rootRef = ref(null);

let observer = null;
let tween = null;
let hasRevealed = false;

function cleanup() {
  if (observer) {
    observer.disconnect();
    observer = null;
  }
  if (tween) {
    tween.kill();
    tween = null;
  }
}

function playReveal() {
  const el = rootRef.value;
  if (!el) return;

  if (!canAnimate.value) {
    gsap.set(el, { clearProps: 'transform,opacity' });
    hasRevealed = true;
    return;
  }

  if (tween) {
    tween.kill();
    tween = null;
  }

  hasRevealed = true;
  tween = gsap.fromTo(
    el,
    {
      opacity: 0,
      y: props.y,
      scale: props.scale,
    },
    {
      opacity: 1,
      y: 0,
      scale: 1,
      duration: props.duration,
      delay: props.delay,
      ease: 'power3.out',
      clearProps: 'transform,opacity',
      onComplete: () => {
        gsap.set(el, { clearProps: 'transform,opacity' });
        tween = null;
      },
    }
  );
}

function setupObserver() {
  cleanup();
  const el = rootRef.value;
  if (!el) return;

  if (!canAnimate.value) {
    gsap.set(el, { clearProps: 'transform,opacity' });
    return;
  }

  const rect = el.getBoundingClientRect();
  const viewH = window.innerHeight || document.documentElement.clientHeight;
  if (rect.top < viewH * 0.96) {
    playReveal();
    if (props.once) return;
  } else {
    gsap.set(el, { opacity: 0 });
  }

  observer = new IntersectionObserver(
    (entries) => {
      const entry = entries[0];
      if (!entry) return;

      if (entry.isIntersecting) {
        if (props.once && hasRevealed) {
          observer?.disconnect();
          observer = null;
          return;
        }
        playReveal();
        if (props.once && observer) {
          observer.disconnect();
          observer = null;
        }
      } else if (!props.once && hasRevealed) {
        if (tween) {
          tween.kill();
          tween = null;
        }
        hasRevealed = false;
        gsap.set(el, { opacity: 0 });
      }
    },
    {
      threshold: 0.08,
      rootMargin: '0px 0px -24px 0px',
    }
  );

  observer.observe(el);
}

watch(canAnimate, (enabled) => {
  if (!enabled) {
    cleanup();
    if (rootRef.value) {
      gsap.set(rootRef.value, { clearProps: 'transform,opacity' });
    }
  }
});

onMounted(() => {
  setupObserver();
});

onUnmounted(() => {
  cleanup();
});
</script>
