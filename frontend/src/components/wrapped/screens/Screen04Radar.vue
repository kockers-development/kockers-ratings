<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="space-y-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[#32E05B] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest text-[#0B1536]">
          <Radar class="h-3.5 w-3.5 shrink-0" />
          <span>04 // 7-AXIS RADAR</span>
        </span>
        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)]">
          Ты против комьюнити
        </span>
      </div>
      <h2 class="font-display text-3xl font-extrabold leading-tight text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl">
        ДНК твоих оценок
      </h2>
    </div>

    <div class="grid gap-6 lg:grid-cols-12">
      <!-- Left: Big 7-Axis SVG Radar -->
      <div class="card-poster flex min-w-0 flex-col items-center justify-between rounded-[28px] p-5 sm:p-7 lg:col-span-7">
        <div class="flex w-full flex-wrap items-center justify-between gap-2">
          <div class="flex flex-wrap items-center gap-2">
            <span class="inline-flex items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] bg-[#D9FCE2] px-3 py-1 font-mono text-xs font-bold text-[#0B1536]">
              <span class="h-3 w-3 rounded-full border border-[#0B1536] bg-[#32E05B]" />
              <span>Твоя паутинка</span>
            </span>
            <span
              v-if="data.hasCommunityData"
              class="inline-flex items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-1 font-mono text-xs font-bold text-[var(--tier-ink)]"
            >
              <span class="h-3 w-3 rounded-full border border-[var(--kr-outline)] bg-[#1646CE]" />
              <span>Среднее комьюнити</span>
            </span>
          </div>
        </div>

        <div class="my-2 flex w-full items-center justify-center">
          <svg
            viewBox="0 0 460 390"
            class="h-full max-h-[370px] w-full max-w-[440px] overflow-visible"
          >
            <!-- Concentric Heptagon Rings -->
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
              v-for="(ax, idx) in data.axes"
              :key="`spoke-${ax.key}`"
              :x1="cx"
              :y1="cy"
              :x2="axisPoint(idx, 1).x"
              :y2="axisPoint(idx, 1).y"
              stroke="var(--kr-outline)"
              stroke-opacity="0.22"
              stroke-width="1.5"
            />

            <!-- Community Polygon (underneath, only when community axes exist) -->
            <polygon
              v-if="data.hasCommunityData"
              :points="polygonPoints('commRatio')"
              fill="#1646CE"
              fill-opacity="0.18"
              stroke="#1646CE"
              stroke-width="2.5"
              stroke-dasharray="6 4"
              stroke-linejoin="round"
            />

            <!-- User Polygon (on top) -->
            <polygon
              :points="polygonPoints('userRatio')"
              fill="#32E05B"
              fill-opacity="0.34"
              stroke="#32E05B"
              stroke-width="3.5"
              stroke-linejoin="round"
              class="transition-all duration-700 ease-out"
            />

            <!-- Vertex Points -->
            <template v-if="data.hasCommunityData">
              <circle
                v-for="(ax, idx) in data.axes"
                :key="`pt-comm-${ax.key}`"
                :cx="valuePoint(idx, ax.commRatio).x"
                :cy="valuePoint(idx, ax.commRatio).y"
                r="4"
                fill="#1646CE"
                stroke="var(--kr-outline)"
                stroke-width="1.5"
              />
            </template>
            <circle
              v-for="(ax, idx) in data.axes"
              :key="`pt-user-${ax.key}`"
              :cx="valuePoint(idx, ax.userRatio).x"
              :cy="valuePoint(idx, ax.userRatio).y"
              :r="hoveredKey === ax.key ? 7 : 5"
              fill="#FF4D8D"
              stroke="#0B1536"
              stroke-width="2"
              class="cursor-pointer transition-all duration-150"
              @mouseenter="hoveredKey = ax.key"
              @click="hoveredKey = ax.key"
            />

            <!-- Axis Labels -->
            <text
              v-for="(ax, idx) in data.axes"
              :key="`lbl-${ax.key}`"
              :x="labelPoint(idx).x"
              :y="labelPoint(idx).y"
              text-anchor="middle"
              dominant-baseline="middle"
              class="cursor-pointer fill-[var(--tier-ink)] font-mono text-[11px] font-bold uppercase"
              @mouseenter="hoveredKey = ax.key"
              @click="hoveredKey = ax.key"
            >
              {{ ax.label }}
            </text>
          </svg>
        </div>

        <p
          v-if="activeAxis"
          class="w-full rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-2 text-center font-mono text-xs font-bold text-[var(--tier-ink)]"
        >
          {{ activeAxis.label }}: ты {{ activeAxis.userVal.toFixed(2) }} / {{ activeAxis.max }}
          <template v-if="data.hasCommunityData">
            · комьюнити {{ activeAxis.commVal.toFixed(2) }} / {{ activeAxis.max }}
          </template>
        </p>
      </div>

      <!-- Right: Main Trigger + Main Nitpick + Axis Breakdown -->
      <div class="flex min-w-0 flex-col gap-4 lg:col-span-5">
        <!-- Main Trigger -->
        <div class="card-poster rounded-[26px] bg-[#D9FCE2] p-5 text-[#0B1536]">
          <div class="flex items-center justify-between gap-2">
            <span class="inline-flex items-center gap-1.5 rounded-full border-2 border-[#0B1536] bg-[#32E05B] px-3 py-0.5 font-mono text-[10px] font-extrabold uppercase text-[#0B1536]">
              <Zap class="h-3.5 w-3.5 shrink-0" />
              <span>Главный триггер (макс. ось)</span>
            </span>
            <span class="font-mono text-sm font-extrabold tabular-nums">
              {{ data.mainTrigger.userPct }}%
            </span>
          </div>
          <h3 class="mt-3 font-display text-2xl font-extrabold">
            {{ data.mainTrigger.label }}
          </h3>
          <p class="mt-1 text-xs font-semibold leading-relaxed text-[#1E3A5F]">
            Средний балл по критерию — {{ data.mainTrigger.userVal.toFixed(2) }} из {{ data.mainTrigger.max }}. Это сильнее всего тянет твои итоговые оценки вверх.
          </p>
        </div>

        <!-- Main Nitpick -->
        <div class="card-poster rounded-[26px] bg-[#FFE2EC] p-5 text-[#0B1536]">
          <div class="flex items-center justify-between gap-2">
            <span class="inline-flex items-center gap-1.5 rounded-full border-2 border-[#0B1536] bg-[#FF4D8D] px-3 py-0.5 font-mono text-[10px] font-extrabold uppercase text-[#0B1536]">
              <AlertTriangle class="h-3.5 w-3.5 shrink-0" />
              <span>Главная придирка (мин. ось)</span>
            </span>
            <span class="font-mono text-sm font-extrabold tabular-nums">
              {{ data.mainNitpick.userPct }}%
            </span>
          </div>
          <h3 class="mt-3 font-display text-2xl font-extrabold">
            {{ data.mainNitpick.label }}
          </h3>
          <p class="mt-1 text-xs font-semibold leading-relaxed text-[#4A1C34]">
            Средний балл — {{ data.mainNitpick.userVal.toFixed(2) }} из {{ data.mainNitpick.max }}. Здесь ты судишь строже всего.
          </p>
        </div>

        <!-- Compact 7 Criteria List -->
        <div class="card-poster flex-1 space-y-2.5 rounded-[26px] p-5">
          <p class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
            Все 7 критериев
          </p>
          <button
            v-for="ax in data.axes"
            :key="`row-${ax.key}`"
            type="button"
            class="flex w-full cursor-pointer items-center justify-between gap-3 rounded-full border px-3.5 py-2 text-left transition-colors"
            :class="
              hoveredKey === ax.key
                ? 'border-[var(--kr-outline)] bg-[var(--tier-accent-soft)]'
                : 'border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)] hover:bg-[var(--tier-accent-soft)]/50'
            "
            @click="hoveredKey = ax.key"
          >
            <span class="truncate font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
              {{ ax.label }}
            </span>
            <span class="shrink-0 font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]">
              {{ ax.userVal.toFixed(2) }}
              <span v-if="data.hasCommunityData" class="text-[var(--tier-muted)]">/ {{ ax.commVal.toFixed(2) }}</span>
              <span v-else class="text-[var(--tier-muted)]">/ {{ ax.max }}</span>
            </span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { AlertTriangle, Radar, Zap } from 'lucide-vue-next';
import { normalizeRadarScreen } from '../wrappedHelpers';

const props = defineProps({
  raw: { type: Object, default: () => ({}) },
});

const cx = 230;
const cy = 195;
const radius = 128;

const data = computed(() => normalizeRadarScreen(props.raw));
const mountedReveal = ref(false);
const hoveredKey = ref('');

onMounted(() => {
  hoveredKey.value = data.value.mainTrigger?.key || 'idea';
  requestAnimationFrame(() => {
    mountedReveal.value = true;
  });
});

const activeAxis = computed(
  () => data.value.axes.find((a) => a.key === hoveredKey.value) || data.value.mainTrigger
);

function axisAngle(idx) {
  return -Math.PI / 2 + (idx * 2 * Math.PI) / data.value.axes.length;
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
    x: cx + Math.cos(angle) * (radius + 42),
    y: cy + Math.sin(angle) * (radius + 28),
  };
}

function gridPoints(ring) {
  return data.value.axes
    .map((_, idx) => {
      const p = axisPoint(idx, ring);
      return `${p.x.toFixed(1)},${p.y.toFixed(1)}`;
    })
    .join(' ');
}

function valuePoint(idx, ratio) {
  const effective = mountedReveal.value ? Math.max(0.06, ratio) : 0.04;
  return axisPoint(idx, effective);
}

function polygonPoints(field) {
  return data.value.axes
    .map((ax, idx) => {
      const p = valuePoint(idx, ax[field]);
      return `${p.x.toFixed(1)},${p.y.toFixed(1)}`;
    })
    .join(' ');
}
</script>
