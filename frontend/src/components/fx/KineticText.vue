<template>
  <component
    :is="tag"
    ref="rootRef"
    :aria-label="text"
  >
    <template v-if="!canAnimate">{{ text }}</template>
    <template v-else-if="splitBy === 'chars'">
      <template v-for="(chunk, cIdx) in wordChunks" :key="`w-${cIdx}`">
        <span v-if="chunk.isSpace" aria-hidden="true">{{ chunk.raw }}</span>
        <span
          v-else
          class="inline-block whitespace-nowrap"
          aria-hidden="true"
        >
          <span
            v-for="(ch, lIdx) in chunk.chars"
            :key="`c-${cIdx}-${lIdx}`"
            class="kinetic-token inline-block"
          >{{ ch }}</span>
        </span>
      </template>
    </template>
    <template v-else>
      <template v-for="(chunk, wIdx) in wordChunks" :key="`tok-${wIdx}`">
        <span v-if="chunk.isSpace" aria-hidden="true">{{ chunk.raw }}</span>
        <span
          v-else
          class="kinetic-token inline-block"
          aria-hidden="true"
        >{{ chunk.raw }}</span>
      </template>
    </template>
  </component>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue';
import gsap from 'gsap';
import { usePerformanceTier } from '@/composables/usePerformanceTier';

const props = defineProps({
  text: { type: String, required: true },
  tag: { type: String, default: 'span' },
  mode: {
    type: String,
    default: 'rise',
    validator: (v) => ['rise', 'blur-pop', 'stamp'].includes(v),
  },
  splitBy: {
    type: String,
    default: 'words',
    validator: (v) => ['words', 'chars'].includes(v),
  },
  delay: { type: Number, default: 0 },
  stagger: { type: Number, default: 0.045 },
  triggerOnScroll: { type: Boolean, default: false },
});

const { canAnimate } = usePerformanceTier();
const rootRef = ref(null);

let tween = null;
let observer = null;
let hasPlayed = false;

const wordChunks = computed(() => {
  const raw = String(props.text ?? '');
  if (!raw) return [];
  return raw.split(/(\s+)/).filter(Boolean).map((part) => {
    const isSpace = /^\s+$/.test(part);
    return {
      raw: part,
      isSpace,
      chars: isSpace ? [] : Array.from(part),
    };
  });
});

function cleanupAnimation() {
  if (observer) {
    observer.disconnect();
    observer = null;
  }
  if (tween) {
    tween.kill();
    tween = null;
  }
}

function getTokens() {
  if (!rootRef.value) return [];
  return Array.from(rootRef.value.querySelectorAll('.kinetic-token'));
}

function playAnimation() {
  if (!canAnimate.value || !rootRef.value) return;
  const tokens = getTokens();
  if (!tokens.length) return;

  if (tween) {
    tween.kill();
    tween = null;
  }

  let fromVars;
  let toVars;

  if (props.mode === 'blur-pop') {
    fromVars = { opacity: 0, y: 12, scale: 0.94, filter: 'blur(6px)' };
    toVars = {
      opacity: 1,
      y: 0,
      scale: 1,
      filter: 'blur(0px)',
      duration: 0.54,
      ease: 'power3.out',
    };
  } else if (props.mode === 'stamp') {
    fromVars = { opacity: 0, y: -14, scale: 1.15, rotation: -3 };
    toVars = {
      opacity: 1,
      y: 0,
      scale: 1,
      rotation: 0,
      duration: 0.44,
      ease: 'back.out(1.7)',
    };
  } else {
    fromVars = { opacity: 0, y: 20 };
    toVars = {
      opacity: 1,
      y: 0,
      duration: 0.56,
      ease: 'power3.out',
    };
  }

  hasPlayed = true;
  tween = gsap.fromTo(tokens, fromVars, {
    ...toVars,
    delay: props.delay,
    stagger: props.stagger,
    clearProps: 'transform,opacity,filter',
    onComplete: () => {
      gsap.set(tokens, { clearProps: 'transform,opacity,filter' });
      tween = null;
    },
  });
}

function setupReveal() {
  cleanupAnimation();
  if (!canAnimate.value || !rootRef.value) return;

  const tokens = getTokens();
  if (!tokens.length) return;

  if (!props.triggerOnScroll) {
    playAnimation();
    return;
  }

  // Hide initially until element enters viewport
  gsap.set(tokens, { opacity: 0 });

  const rect = rootRef.value.getBoundingClientRect();
  const viewH = window.innerHeight || document.documentElement.clientHeight;
  if (rect.top < viewH * 0.96 && rect.bottom > 0) {
    playAnimation();
    return;
  }

  observer = new IntersectionObserver(
    (entries) => {
      const entry = entries[0];
      if (!entry || !entry.isIntersecting) return;
      if (observer) {
        observer.disconnect();
        observer = null;
      }
      playAnimation();
    },
    { threshold: 0.15 }
  );
  observer.observe(rootRef.value);
}

watch(
  () => [props.text, props.mode, props.splitBy, canAnimate.value],
  async () => {
    hasPlayed = false;
    await nextTick();
    if (canAnimate.value) {
      setupReveal();
    } else {
      cleanupAnimation();
      const tokens = getTokens();
      if (tokens.length) {
        gsap.set(tokens, { clearProps: 'transform,opacity,filter' });
      }
    }
  }
);

onMounted(() => {
  if (canAnimate.value) {
    setupReveal();
  }
});

onUnmounted(() => {
  cleanupAnimation();
});
</script>
