<template>
  <div class="rounded-[24px] border-2 border-[#240A07] bg-[#FFFBFB] p-6 shadow-[5px_5px_0px_#240A07]">
    <div class="flex items-center justify-between gap-3 border-b-2 border-dashed border-[#240A07]/20 pb-4">
      <div class="min-w-0">
        <span class="font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-muted)]">
          COMMUNITY SIGNAL
        </span>
        <h3 class="truncate font-display text-lg font-extrabold text-[var(--tier-ink)]">
          {{ title || 'Criteria Breakdown' }}
        </h3>
      </div>

      <div
        class="inline-flex shrink-0 items-center gap-1.5 rounded-full border-2 border-[#240A07] bg-[var(--tier-surface)] px-3 py-1 shadow-[2px_2px_0px_#240A07]"
      >
        <span class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">AVG</span>
        <span class="font-mono text-sm font-bold text-[var(--tier-ink)]">{{ overallPercent }}%</span>
      </div>
    </div>

    <!-- 7 Weighted Axes (clean scannable bar rows) -->
    <div class="mt-4 space-y-3">
      <div
        v-for="row in rows"
        :key="row.key"
        class="rounded-2xl border border-[#240A07]/20 bg-[var(--tier-surface)]/75 px-3.5 py-2.5"
      >
        <div class="flex items-center justify-between gap-2">
          <div class="flex items-center gap-1.5">
            <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-ink)]">
              {{ row.label }}
            </span>
            <span class="font-mono text-[10px] text-[var(--tier-muted)]/75">
              ×{{ row.weight.toFixed(2) }}
            </span>
          </div>
          <span class="font-mono text-xs font-bold text-[var(--tier-ink)]">
            {{ row.display }}<span class="text-[var(--tier-muted)]/65">/{{ row.max }}</span>
          </span>
        </div>

        <div class="mt-1.5 h-2 w-full overflow-hidden rounded-full border border-[#240A07] bg-[#FFFBFB]">
          <div
            class="h-full rounded-full transition-all duration-500"
            :style="{
              width: `${row.percent}%`,
              backgroundColor: barColor,
            }"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { CRITERIA_CONFIG } from '@/utils/ranking';

const props = defineProps({
  avgAttributes: {
    type: Object,
    default: null,
  },
  title: {
    type: String,
    default: '',
  },
  progressColor: {
    type: String,
    default: '#A3D842',
  },
});

const barColor = computed(() => props.progressColor || '#A3D842');

const rows = computed(() => {
  const attrs = props.avgAttributes || {};
  return CRITERIA_CONFIG.map((cfg) => {
    const raw = Number(attrs[cfg.key]);
    const valid = Number.isFinite(raw) && raw > 0 ? raw : 0;
    const clamped = Math.min(cfg.max, Math.max(0, valid));
    const percent = Math.round((clamped / cfg.max) * 100);
    return {
      ...cfg,
      value: clamped,
      display: valid > 0 ? clamped.toFixed(1) : '0.0',
      percent,
    };
  });
});

const overallPercent = computed(() => {
  const active = rows.value.filter((r) => r.value > 0);
  if (active.length === 0) return 0;
  const total = rows.value.reduce((acc, row) => acc + row.percent, 0);
  return Math.round(total / rows.value.length);
});
</script>
