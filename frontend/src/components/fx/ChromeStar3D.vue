<template>
  <svg
    viewBox="0 0 44 68"
    fill="none"
    xmlns="http://www.w3.org/2000/svg"
    aria-hidden="true"
    class="pointer-events-none select-none shrink-0"
    :class="[sizeClass, animClass]"
    :style="animStyle"
  >
    <defs>
      <!-- Top-left facet: bright specular liquid chrome -->
      <linearGradient :id="`${uid}-tl`" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" :stop-color="pal.tl0" />
        <stop offset="52%" :stop-color="pal.tl1" />
        <stop offset="100%" :stop-color="pal.tl2" />
      </linearGradient>

      <!-- Top-right facet: chromatic dispersion prism reflection -->
      <linearGradient :id="`${uid}-tr`" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" :stop-color="pal.tr0" />
        <stop offset="48%" :stop-color="pal.tr1" />
        <stop offset="100%" :stop-color="pal.tr2" />
      </linearGradient>

      <!-- Bottom-left facet: deep mercury reflection + secondary tint -->
      <linearGradient :id="`${uid}-bl`" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" :stop-color="pal.bl0" />
        <stop offset="55%" :stop-color="pal.bl1" />
        <stop offset="100%" :stop-color="pal.bl2" />
      </linearGradient>

      <!-- Bottom-right facet: dark liquid metal shadow & rim highlight -->
      <linearGradient :id="`${uid}-br`" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" :stop-color="pal.br0" />
        <stop offset="60%" :stop-color="pal.br1" />
        <stop offset="100%" :stop-color="pal.br2" />
      </linearGradient>

      <!-- Sharp apex glint radial -->
      <radialGradient :id="`${uid}-glint`" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.98" />
        <stop offset="55%" :stop-color="pal.glint" stop-opacity="0.65" />
        <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0" />
      </radialGradient>
    </defs>

    <!-- 4 Sculpted 3D Facets meeting along the center ridge -->
    <path d="M 22 2 Q 19.6 29.2 2.5 34 L 22 34 Z" :fill="`url(#${uid}-tl)`" />
    <path d="M 22 2 Q 24.4 29.2 41.5 34 L 22 34 Z" :fill="`url(#${uid}-tr)`" />
    <path d="M 2.5 34 Q 19.6 38.8 22 66 L 22 34 Z" :fill="`url(#${uid}-bl)`" />
    <path d="M 41.5 34 Q 24.4 38.8 22 66 L 22 34 Z" :fill="`url(#${uid}-br)`" />

    <!-- Subtle inner white highlight rim along upper-left edge -->
    <path
      d="M 21.3 5.5 Q 19 28.8 5.8 33.4"
      stroke="#FFFFFF"
      stroke-opacity="0.85"
      stroke-width="1.2"
      stroke-linecap="round"
    />

    <!-- Crisp beveled chrome ridge axes -->
    <line
      x1="22"
      y1="4"
      x2="22"
      y2="64"
      stroke="#FFFFFF"
      stroke-opacity="0.72"
      stroke-width="1.15"
      stroke-linecap="round"
    />
    <line
      x1="5"
      y1="34"
      x2="39"
      y2="34"
      stroke="#FFFFFF"
      stroke-opacity="0.55"
      stroke-width="1.0"
      stroke-linecap="round"
    />

    <!-- Sharp central chrome ridge diamond -->
    <polygon
      points="22,27.5 25.2,34 22,40.5 18.8,34"
      fill="#FFFFFF"
      fill-opacity="0.68"
    />

    <!-- Bright apex sparkle highlight -->
    <circle cx="22" cy="11" r="4.2" :fill="`url(#${uid}-glint)`" />
    <circle cx="22" cy="34" r="2.8" fill="#FFFFFF" fill-opacity="0.82" />

    <!-- Bold Street Ink Outline -->
    <path
      d="M 22 2 Q 24.4 29.2 41.5 34 Q 24.4 38.8 22 66 Q 19.6 38.8 2.5 34 Q 19.6 29.2 22 2 Z"
      stroke="var(--kr-shadow, #0B1536)"
      :stroke-width="size === 'xs' ? 2.2 : 1.65"
      stroke-linejoin="round"
    />
  </svg>
</template>

<script setup>
import { computed, useId } from 'vue';

const PALETTES = {
  diamond: {
    tl0: '#FFFFFF',
    tl1: '#CCFBF1',
    tl2: '#67E8F9',
    tr0: '#F0ABFC',
    tr1: '#818CF8',
    tr2: '#38BDF8',
    bl0: '#E2E8F0',
    bl1: '#94A3B8',
    bl2: '#5EEAD4',
    br0: '#93C5FD',
    br1: '#6366F1',
    br2: '#4338CA',
    glint: '#8CF3EC',
  },
  platinum: {
    tl0: '#FFFFFF',
    tl1: '#EFF6FF',
    tl2: '#BAE6FD',
    tr0: '#E0F2FE',
    tr1: '#93C5FD',
    tr2: '#60A5FA',
    bl0: '#E2E8F0',
    bl1: '#94A3B8',
    bl2: '#64748B',
    br0: '#CBD5E1',
    br1: '#94A3B8',
    br2: '#475569',
    glint: '#DBEAFE',
  },
  gold: {
    tl0: '#FFFDF5',
    tl1: '#FEF08A',
    tl2: '#FACC15',
    tr0: '#FFFFFF',
    tr1: '#FBBF24',
    tr2: '#F97316',
    bl0: '#FDE68A',
    bl1: '#D97706',
    bl2: '#B45309',
    br0: '#F59E0B',
    br1: '#D97706',
    br2: '#92400E',
    glint: '#FEF9C3',
  },
  street: {
    tl0: '#FFFFFF',
    tl1: '#E6EEFF',
    tl2: '#A8F7BC',
    tr0: '#32E05B',
    tr1: '#D8E3FF',
    tr2: '#FF4D8D',
    bl0: '#C7D6F5',
    bl1: '#50679E',
    bl2: '#32E05B',
    br0: '#C7D6F5',
    br1: '#7E94C9',
    br2: '#273A6B',
    glint: '#32E05B',
  },
};

const VARIANT_MAP = {
  diamond: 'diamond',
  platinum: 'platinum',
  silver: 'platinum',
  gold: 'gold',
  bronze: 'gold',
  dirt: 'street',
  unrated: 'street',
  street: 'street',
};

const SIZE_CLASSES = {
  xs: 'h-4 w-[11px]',
  sm: 'h-7 w-[18px]',
  md: 'h-9 w-6',
  lg: 'h-12 w-8',
};

const props = defineProps({
  variant: { type: String, default: 'street' },
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['xs', 'sm', 'md', 'lg'].includes(v),
  },
  delay: { type: Number, default: 0 },
  animated: { type: Boolean, default: true },
  altMotion: { type: Boolean, default: false },
});

const uid = useId();

const pal = computed(() => {
  const key = VARIANT_MAP[String(props.variant || 'street').toLowerCase()] || 'street';
  return PALETTES[key];
});

const sizeClass = computed(() => SIZE_CLASSES[props.size] || SIZE_CLASSES.md);

const animClass = computed(() => {
  if (!props.animated) return '';
  return props.altMotion ? 'chrome-star-anim-alt' : 'chrome-star-anim';
});

const animStyle = computed(() => {
  if (!props.animated || !props.delay) return undefined;
  return { animationDelay: `${props.delay}s` };
});
</script>
