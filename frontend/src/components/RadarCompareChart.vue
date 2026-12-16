<template>
  <div class="flex w-full flex-col items-center">
    <svg
      viewBox="0 0 420 380"
      class="h-full max-h-[360px] w-full max-w-[380px] overflow-visible"
    >
      <!-- Concentric heptagon grid -->
      <polygon
        v-for="ring in [0.25, 0.5, 0.75, 1]"
        :key="ring"
        :points="gridPoints(ring)"
        fill="none"
        stroke="var(--kr-outline)"
        stroke-opacity="0.24"
        stroke-width="1.5"
      />
      <!-- Spokes -->
      <line
        v-for="(axis, idx) in axes"
        :key="axis.key"
        :x1="cx"
        :y1="cy"
        :x2="axisPoint(idx, 1).x"
        :y2="axisPoint(idx, 1).y"
        stroke="var(--kr-outline)"
        stroke-opacity="0.22"
        stroke-width="1.5"
      />
      <!-- Overlaid item polygons with smooth transitions -->
      <g
        v-for="(item, itemIdx) in items"
        :key="item.id"
        class="transition-opacity duration-300"
      >
        <polygon
          :points="itemPolygon(item)"
          :fill="palette[itemIdx % palette.length]"
          fill-opacity="0.22"
          :stroke="palette[itemIdx % palette.length]"
          stroke-width="3"
          stroke-linejoin="round"
          class="transition-all duration-500 ease-out"
        />
        <circle
          v-for="(axis, idx) in axes"
          :key="`${item.id}-${axis.key}`"
          :cx="itemPoint(item, idx).x"
          :cy="itemPoint(item, idx).y"
          r="4.5"
          :fill="palette[itemIdx % palette.length]"
          stroke="var(--kr-outline)"
          stroke-width="1.5"
          class="transition-all duration-500 ease-out"
        />
      </g>
      <!-- Localized Axis Labels -->
      <text
        v-for="(axis, idx) in axes"
        :key="`lbl-${axis.key}`"
        :x="labelPoint(idx).x"
        :y="labelPoint(idx).y"
        text-anchor="middle"
        dominant-baseline="middle"
        class="fill-[var(--tier-ink)] font-mono text-[11px] font-bold uppercase"
      >
        {{ axis.label }}
      </text>
    </svg>

    <div class="mt-3 flex flex-wrap justify-center gap-2">
      <span
        v-for="(item, idx) in items"
        :key="`leg-${item.id}`"
        class="inline-flex max-w-full items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-1 text-xs font-bold text-[var(--tier-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]"
      >
        <span
          class="h-3 w-3 shrink-0 rounded-full border border-[var(--kr-outline)]"
          :style="{ backgroundColor: palette[idx % palette.length] }"
        />
        <span class="truncate">{{ item.title }}</span>
      </span>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { getCriteriaConfig } from '@/utils/ranking';

const props = defineProps({
  items: { type: Array, default: () => [] },
});

const cx = 210;
const cy = 190;
const radius = 122;
const palette = ['#1646CE', '#FF4D8D', '#32E05B'];

const mountedReveal = ref(false);

const axes = computed(() =>
  getCriteriaConfig().map((cfg) => ({
    key: cfg.key,
    label: cfg.label,
    max: cfg.max,
  }))
);

function axisAngle(idx) {
  return -Math.PI / 2 + (idx * 2 * Math.PI) / axes.value.length;
}

function axisPoint(idx, ratio) {
  const angle = axisAngle(idx);
  return {
    x: cx + Math.cos(angle) * radius * ratio,
    y: cy + Math.sin(angle) * radius * ratio,
  };
}

function labelPoint(idx) {
  const angle = axisAngle(idx);
  return {
    x: cx + Math.cos(angle) * (radius + 36),
    y: cy + Math.sin(angle) * (radius + 26),
  };
}

function gridPoints(ring) {
  return axes.value
    .map((_, idx) => {
      const p = axisPoint(idx, ring);
      return `${p.x.toFixed(1)},${p.y.toFixed(1)}`;
    })
    .join(' ');
}

function itemPoint(item, idx) {
  if (!mountedReveal.value) {
    return { x: cx, y: cy };
  }
  const axis = axes.value[idx];
  const raw = Number(item?.avg_attributes?.[axis.key] || 0);
  const ratio = Math.max(0.06, Math.min(1, raw / axis.max));
  return axisPoint(idx, ratio);
}

function itemPolygon(item) {
  return axes.value
    .map((_, idx) => {
      const p = itemPoint(item, idx);
      return `${p.x.toFixed(1)},${p.y.toFixed(1)}`;
    })
    .join(' ');
}

onMounted(() => {
  requestAnimationFrame(() => {
    mountedReveal.value = true;
  });
});
</script>
