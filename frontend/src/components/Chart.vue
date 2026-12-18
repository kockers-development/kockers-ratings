<template>
  <div
    ref="rootRef"
    class="rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[5px_5px_0px_var(--kr-shadow)]"
  >
    <div class="flex flex-wrap items-center justify-between gap-3 border-b-2 border-dashed border-[var(--kr-outline)]/40 pb-4">
      <div class="min-w-0">
        <span class="font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-muted)]">
          {{ t('criteria.signalBadge') }}
        </span>
        <h3 class="font-display text-lg font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere]">
          {{ title || t('criteria.sectionTitle') }}
        </h3>
      </div>

      <div
        class="inline-flex shrink-0 items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-1 shadow-[2px_2px_0px_var(--kr-shadow)]"
      >
        <span class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">{{ t('common.avg') }}</span>
        <CountUpScore
          :value="overallPercent"
          :decimals="0"
          suffix="%"
          class="font-mono text-sm font-bold text-[var(--tier-ink)]"
        />
      </div>
    </div>

    <!-- 7 Weighted Axes (clean scannable bar rows) -->
    <div class="mt-4 space-y-3">
      <div
        v-for="(row, idx) in rows"
        :key="row.key"
        class="rounded-[20px] border border-[var(--kr-outline)]/40 bg-[var(--kr-surface-soft)] px-3.5 py-2.5"
      >
        <div class="flex items-center justify-between gap-2">
          <div class="flex items-center gap-1.5">
            <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-ink)]">
              {{ row.label }}
            </span>
            <span class="font-mono text-[10px] tabular-nums text-[var(--tier-muted)]/75">
              ×{{ row.weight.toFixed(2) }}
            </span>
          </div>
          <span class="font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]">
            <template v-if="row.hasValue || !hasAnyValue">
              {{ row.display }}<span class="text-[var(--tier-muted)]/65">/{{ row.max }}</span>
            </template>
            <span v-else class="text-[var(--tier-muted)]">{{ t('rate.naShort') }}</span>
          </span>
        </div>

        <div class="mt-1.5 h-2 w-full overflow-hidden rounded-full border border-[var(--kr-outline)] bg-[var(--kr-bg)]">
          <div
            class="h-full rounded-full transition-all duration-500 ease-out"
            :style="{
              width: isBarActive ? `${row.percent}%` : '0%',
              backgroundColor: barColor,
              transitionDelay: staggerActive && canAnimate ? `${idx * 45}ms` : '0ms',
            }"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue';
import { getCriteriaConfigForCategory } from '@/utils/ranking';
import { t } from '@/i18n';
import { usePerformanceTier } from '@/composables/usePerformanceTier';
import CountUpScore from '@/components/fx/CountUpScore.vue';

const props = defineProps({
  avgAttributes: {
    type: Object,
    default: null,
  },
  category: {
    type: Object,
    default: null,
  },
  title: {
    type: String,
    default: '',
  },
  progressColor: {
    type: String,
    default: '',
  },
});

const { canAnimate } = usePerformanceTier();
const rootRef = ref(null);
const revealed = ref(!canAnimate.value);
const staggerActive = ref(true);

let observer = null;
let staggerTimer = null;

const barColor = computed(() => props.progressColor || 'var(--tier-accent, #32E05B)');
const isBarActive = computed(() => revealed.value || !canAnimate.value);

const rows = computed(() => {
  const attrs = props.avgAttributes || {};
  return getCriteriaConfigForCategory(props.category).map((cfg) => {
    const rawVal = attrs[cfg.key];
    const raw = rawVal === null || rawVal === undefined ? 0 : Number(rawVal);
    const valid = Number.isFinite(raw) && raw > 0 ? raw : 0;
    const clamped = Math.min(cfg.max, Math.max(0, valid));
    const percent = Math.round((clamped / cfg.max) * 100);
    return {
      ...cfg,
      hasValue: valid > 0,
      value: clamped,
      display: valid > 0 ? clamped.toFixed(1) : '0.0',
      percent,
    };
  });
});

const hasAnyValue = computed(() => rows.value.some((r) => r.hasValue));

const overallPercent = computed(() => {
  const active = rows.value.filter((r) => r.value > 0);
  if (active.length === 0) return 0;
  const total = active.reduce((acc, row) => acc + row.percent, 0);
  return Math.round(total / active.length);
});

function triggerReveal() {
  revealed.value = true;
  if (staggerTimer) clearTimeout(staggerTimer);
  staggerTimer = setTimeout(() => {
    staggerActive.value = false;
  }, 650);
}

onMounted(() => {
  if (!canAnimate.value || !rootRef.value) {
    revealed.value = true;
    staggerActive.value = false;
    return;
  }

  const rect = rootRef.value.getBoundingClientRect();
  const viewH = window.innerHeight || document.documentElement.clientHeight;
  if (rect.top < viewH * 0.96) {
    triggerReveal();
    return;
  }

  observer = new IntersectionObserver(
    (entries) => {
      const entry = entries[0];
      if (!entry || !entry.isIntersecting) return;
      observer?.disconnect();
      observer = null;
      triggerReveal();
    },
    { threshold: 0.15 }
  );
  observer.observe(rootRef.value);
});

onUnmounted(() => {
  if (observer) {
    observer.disconnect();
    observer = null;
  }
  if (staggerTimer) {
    clearTimeout(staggerTimer);
    staggerTimer = null;
  }
});
</script>
