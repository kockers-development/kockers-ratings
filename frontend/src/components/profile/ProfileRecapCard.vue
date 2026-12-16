<template>
  <ScrollReveal :y="18" class="mt-8">
    <section class="grid gap-5 lg:grid-cols-12">
      <!-- Personal Recap Dashboard -->
      <div class="card-poster relative overflow-hidden rounded-[26px] p-6 lg:col-span-8">
        <div class="bg-halftone pointer-events-none absolute inset-0 opacity-30" aria-hidden="true" />
        <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
        <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />

        <div class="relative z-10 flex flex-wrap items-center justify-between gap-3">
          <div>
            <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
              {{ t('recap.eyebrow') }}
            </span>
            <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
              {{ period === 'year' ? t('recap.titleYear') : t('recap.titleMonth') }}
            </h2>
          </div>

          <div class="flex gap-1.5">
            <button
              type="button"
              class="btn-street px-3.5 py-1.5 text-xs"
              :class="
                period === 'month'
                  ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                  : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
              "
              @click="loadRecap('month')"
            >
              {{ t('recap.periodMonth') }}
            </button>
            <button
              type="button"
              class="btn-street px-3.5 py-1.5 text-xs"
              :class="
                period === 'year'
                  ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                  : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
              "
              @click="loadRecap('year')"
            >
              {{ t('recap.periodYear') }}
            </button>
          </div>
        </div>

        <div v-if="recap && recap.ratings_count > 0" class="relative z-10 mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3.5">
            <p class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
              {{ t('recap.ratingsLabel') }}
            </p>
            <p class="mt-1 font-display text-2xl font-extrabold tabular-nums text-[var(--tier-ink)]">
              {{ recap.ratings_count }}
            </p>
          </div>
          <div class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3.5">
            <p class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
              {{ t('recap.avgRankLabel') }}
            </p>
            <p class="mt-1 font-display text-lg font-extrabold uppercase text-[var(--tier-ink)]">
              {{ formatScore(recap.avg_score) }} · {{ getRankMeta(recap.avg_rank).label }}
            </p>
          </div>
          <div class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3.5">
            <p class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
              {{ t('recap.topCategoryLabel') }}
            </p>
            <p class="mt-1 truncate text-sm font-extrabold text-[var(--tier-ink)]">
              {{ recap.favorite_category ? translateSeededName(recap.favorite_category) : '—' }}
            </p>
          </div>
          <div class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3.5">
            <p class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
              {{ t('recap.maxMinLabel') }}
            </p>
            <p class="mt-1 font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]">
              {{ recap.highest_rated ? recap.highest_rated.score.toFixed(2) : '—' }} /
              {{ recap.lowest_rated ? recap.lowest_rated.score.toFixed(2) : '—' }}
            </p>
          </div>
        </div>
        <p v-else class="relative z-10 mt-4 text-sm font-medium text-[var(--tier-muted)]">
          {{ t('recap.emptyPeriod') }}
        </p>
      </div>

      <!-- Quick Production Controls: Public Link, Export JSON/CSV, Low-FX Mode -->
      <div class="card-poster relative flex flex-col justify-between gap-4 overflow-hidden rounded-[26px] p-6 lg:col-span-4">
        <div class="bg-halftone pointer-events-none absolute inset-0 opacity-25" aria-hidden="true" />

        <div class="relative z-10">
          <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
            {{ t('recap.settingsEyebrow') }}
          </span>
          <h2 class="font-display text-lg font-extrabold text-[var(--tier-ink)]">
            {{ t('recap.settingsTitle') }}
          </h2>

          <label class="mt-4 flex cursor-pointer items-center justify-between gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-3">
            <div class="min-w-0">
              <p class="text-xs font-extrabold text-[var(--tier-ink)]">
                {{ t('recap.lowFxTitle') }}
              </p>
              <p class="text-[11px] font-medium text-[var(--tier-muted)]">
                {{ t('recap.lowFxDesc') }}
              </p>
            </div>
            <input
              type="checkbox"
              class="checkbox-street shrink-0"
              :checked="perfState.lowFxMode"
              @change="toggleLowFx($event.target.checked)"
            />
          </label>
        </div>

        <div class="relative z-10 space-y-2.5">
          <div class="flex flex-wrap gap-2">
            <button
              type="button"
              class="btn-street flex-1 bg-[var(--kr-surface-soft)] px-3 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
              @click="downloadExport('json')"
            >
              {{ t('recap.exportJson') }}
            </button>
            <button
              type="button"
              class="btn-street flex-1 bg-[var(--kr-surface-soft)] px-3 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
              @click="downloadExport('csv')"
            >
              {{ t('recap.exportCsv') }}
            </button>
          </div>

          <router-link
            v-if="wrappedOpen"
            to="/wrapped"
            class="btn-street w-full bg-[var(--tier-accent)] px-4 py-2 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
          >
            <Sparkles class="h-3.5 w-3.5 shrink-0" />
            <span>{{ t('profile.wrappedBtn') }}</span>
          </router-link>

          <router-link
            v-if="username"
            :to="`/u/${username}`"
            class="btn-street w-full bg-[var(--kr-surface-soft)] px-4 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
          >
            {{ t('recap.openPublicProfile', { username }) }}
          </router-link>
        </div>
      </div>
    </section>
  </ScrollReveal>
</template>

<script setup>
import { ref, watch } from 'vue';
import { Sparkles } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { t, translateSeededName } from '@/i18n';
import { formatScore, getRankMeta } from '@/utils/ranking';
import { isWrappedAvailable } from '@/utils/wrappedAvailability';
import { setLowFxMode, usePerformanceTier } from '@/composables/usePerformanceTier';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';

const props = defineProps({
  initialRecap: { type: Object, default: null },
  username: { type: String, default: '' },
});

const { perfState } = usePerformanceTier();
const wrappedOpen = isWrappedAvailable();
const period = ref('month');
const recap = ref(props.initialRecap);

watch(
  () => props.initialRecap,
  (val) => {
    if (val && period.value === 'month') recap.value = val;
  }
);

async function loadRecap(nextPeriod) {
  period.value = nextPeriod;
  try {
    const { data } = await api.get('/auth/profile/recap', {
      params: { period: nextPeriod },
    });
    recap.value = data;
  } catch (err) {
    toast.error(extractApiError(err, t('recap.loadFailed')));
  }
}

async function toggleLowFx(enabled) {
  setLowFxMode(enabled);
  try {
    const { data } = await api.patch('/auth/profile', { low_fx_mode: enabled });
    authStore.updateUser(data);
    toast.success(enabled ? t('toast.lowFxOn') : t('toast.lowFxOff'));
  } catch {
    // Still kept locally even if offline
  }
}

async function downloadExport(format) {
  try {
    const response = await api.get('/auth/profile/export', {
      params: { format },
      responseType: 'blob',
    });
    const url = URL.createObjectURL(response.data);
    const a = document.createElement('a');
    a.href = url;
    a.download = `kockers-ratings-export.${format}`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    toast.success(t('toast.recapExported', { format: format.toUpperCase() }));
  } catch (err) {
    toast.error(extractApiError(err, t('recap.exportFailed')));
  }
}
</script>
