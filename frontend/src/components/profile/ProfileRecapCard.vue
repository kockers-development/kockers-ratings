<template>
  <ScrollReveal :y="18" class="mt-8">
    <section class="grid gap-5 lg:grid-cols-12">
      <!-- Personal Recap Dashboard -->
      <div class="card-poster relative flex flex-col justify-between overflow-hidden rounded-[24px] p-5 sm:p-6 lg:col-span-8">
        <div class="bg-halftone pointer-events-none absolute inset-0 opacity-30" aria-hidden="true" />
        <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
        <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />

        <div class="relative z-10 flex flex-wrap items-center justify-between gap-3">
          <div class="min-w-0">
            <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
              {{ t('recap.eyebrow') }}
            </span>
            <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)] sm:text-2xl">
              {{ period === 'year' ? t('recap.titleYear') : t('recap.titleMonth') }}
            </h2>
          </div>

          <div class="inline-flex items-center gap-1 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-1 shadow-[var(--kr-shadow-sm)]">
            <button
              type="button"
              class="cursor-pointer rounded-full px-3.5 py-1.5 font-mono text-xs font-bold transition-colors"
              :class="
                period === 'month'
                  ? 'border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                  : 'border-2 border-transparent text-[var(--tier-muted)] hover:text-[var(--tier-ink)]'
              "
              @click="loadRecap('month')"
            >
              {{ t('recap.periodMonth') }}
            </button>
            <button
              type="button"
              class="cursor-pointer rounded-full px-3.5 py-1.5 font-mono text-xs font-bold transition-colors"
              :class="
                period === 'year'
                  ? 'border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                  : 'border-2 border-transparent text-[var(--tier-muted)] hover:text-[var(--tier-ink)]'
              "
              @click="loadRecap('year')"
            >
              {{ t('recap.periodYear') }}
            </button>
          </div>
        </div>

        <div v-if="recap && recap.ratings_count > 0" class="relative z-10 mt-5 space-y-3">
          <!-- Primary Bento Row: Average Score Hero + Count & Favorite Topic -->
          <div class="grid gap-3 sm:grid-cols-12">
            <!-- Hero Average Score & Rank -->
            <div class="flex flex-col justify-between gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-4 sm:col-span-7">
              <div class="flex items-center justify-between gap-2">
                <span class="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('recap.avgRankLabel') }}
                </span>
                <span
                  class="inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase shadow-[var(--kr-shadow-sm)]"
                  :style="{
                    backgroundColor: avgRankMeta.bg,
                    color: avgRankMeta.text,
                  }"
                >
                  <Award class="h-3 w-3 shrink-0" />
                  <span>{{ avgRankMeta.label }}</span>
                </span>
              </div>

              <div class="flex items-baseline gap-2">
                <span class="font-display text-3xl font-extrabold leading-none tabular-nums text-[var(--tier-ink)] sm:text-4xl">
                  {{ formatScore(recap.avg_score) }}
                </span>
                <span class="font-mono text-xs font-bold text-[var(--tier-muted)]">/ 25.00</span>
              </div>

              <div class="h-2.5 w-full overflow-hidden rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)]">
                <div
                  class="h-full rounded-full transition-all duration-500"
                  :style="{
                    width: `${avgScorePercent}%`,
                    backgroundColor: avgRankBarColor,
                  }"
                />
              </div>
            </div>

            <!-- Compact Stacked Stats: Ratings Count & Favorite Category -->
            <div class="grid grid-cols-2 gap-3 sm:col-span-5 sm:grid-cols-1">
              <div class="flex items-center justify-between gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-3">
                <div class="min-w-0">
                  <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                    {{ t('recap.ratingsLabel') }}
                  </p>
                  <p class="mt-0.5 font-display text-2xl font-extrabold leading-tight tabular-nums text-[var(--tier-ink)]">
                    {{ recap.ratings_count }}
                  </p>
                </div>
                <span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]">
                  <BarChart3 class="h-4 w-4" />
                </span>
              </div>

              <div class="flex items-center justify-between gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-3">
                <div class="min-w-0">
                  <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                    {{ t('recap.topCategoryLabel') }}
                  </p>
                  <p class="mt-0.5 truncate text-base font-extrabold leading-tight text-[var(--tier-ink)]">
                    {{ recap.favorite_category ? translateSeededName(recap.favorite_category) : '—' }}
                  </p>
                </div>
                <span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] text-[var(--tier-ink)]">
                  <Flame class="h-4 w-4" />
                </span>
              </div>
            </div>
          </div>

          <!-- Highlights Row: Highest & Lowest Rated Objects -->
          <div v-if="recap.highest_rated || recap.lowest_rated" class="grid gap-3 sm:grid-cols-2">
            <component
              :is="recapItemRoute(recap.highest_rated) ? 'router-link' : 'div'"
              v-if="recap.highest_rated"
              :to="recapItemRoute(recap.highest_rated)"
              class="group flex min-w-0 items-center gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3.5 py-2.5 transition-transform hover:-translate-y-0.5"
            >
              <img
                v-if="recap.highest_rated.thumbnail_url"
                :src="recap.highest_rated.thumbnail_url"
                :alt="recap.highest_rated.title"
                class="h-10 w-10 shrink-0 rounded-full border-2 border-[var(--kr-outline)] object-cover"
              />
              <span
                v-else
                class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] text-[var(--tier-ink)]"
              >
                <TrendingUp class="h-4 w-4" />
              </span>
              <div class="min-w-0 flex-1">
                <p class="flex items-center gap-1 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  <TrendingUp class="h-3 w-3 shrink-0" />
                  <span>MAX</span>
                </p>
                <p class="truncate text-sm font-extrabold text-[var(--tier-ink)] group-hover:underline">
                  {{ recap.highest_rated.title }}
                </p>
              </div>
              <span class="shrink-0 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] px-2.5 py-0.5 font-mono text-xs font-bold tabular-nums text-[var(--tier-contrast-ink)]">
                {{ recap.highest_rated.score.toFixed(2) }}
              </span>
            </component>

            <component
              :is="recapItemRoute(recap.lowest_rated) ? 'router-link' : 'div'"
              v-if="recap.lowest_rated"
              :to="recapItemRoute(recap.lowest_rated)"
              class="group flex min-w-0 items-center gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3.5 py-2.5 transition-transform hover:-translate-y-0.5"
            >
              <img
                v-if="recap.lowest_rated.thumbnail_url"
                :src="recap.lowest_rated.thumbnail_url"
                :alt="recap.lowest_rated.title"
                class="h-10 w-10 shrink-0 rounded-full border-2 border-[var(--kr-outline)] object-cover"
              />
              <span
                v-else
                class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] text-[var(--tier-muted)]"
              >
                <TrendingDown class="h-4 w-4" />
              </span>
              <div class="min-w-0 flex-1">
                <p class="flex items-center gap-1 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  <TrendingDown class="h-3 w-3 shrink-0" />
                  <span>MIN</span>
                </p>
                <p class="truncate text-sm font-extrabold text-[var(--tier-ink)] group-hover:underline">
                  {{ recap.lowest_rated.title }}
                </p>
              </div>
              <span class="shrink-0 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]">
                {{ recap.lowest_rated.score.toFixed(2) }}
              </span>
            </component>
          </div>

          <!-- Compact Tier Distribution Bar -->
          <div v-if="tierSegments.length" class="flex h-2.5 w-full overflow-hidden rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)]">
            <div
              v-for="seg in tierSegments"
              :key="seg.tier"
              class="h-full transition-all duration-500"
              :style="{ width: `${seg.pct}%`, backgroundColor: seg.color }"
              :aria-label="`${seg.label}: ${seg.count}`"
            />
          </div>
        </div>
        <div
          v-else
          class="relative z-10 mt-5 rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/40 bg-[var(--kr-surface-soft)]/60 p-5 text-center"
        >
          <p class="text-sm font-bold text-[var(--tier-muted)]">
            {{ t('recap.emptyPeriod') }}
          </p>
        </div>
      </div>

      <!-- Quick Production Controls: Public Link, Export JSON/CSV, Low-FX Mode -->
      <div class="card-poster relative flex flex-col justify-between gap-4 overflow-hidden rounded-[24px] p-5 sm:p-6 lg:col-span-4">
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
import { computed, ref, watch } from 'vue';
import { Award, BarChart3, Flame, Sparkles, TrendingDown, TrendingUp } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { t, translateSeededName } from '@/i18n';
import { formatScore, getRankMeta } from '@/utils/ranking';
import { isWrappedAvailable } from '@/utils/wrappedAvailability';
import { setLowFxMode, usePerformanceTier } from '@/composables/usePerformanceTier';
import { safePathSegment } from '@/utils/urlSafety';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';

const TIER_BAR_COLORS = {
  diamond: '#38BDF8',
  platinum: '#A78BFA',
  gold: '#FACC15',
  silver: '#CBD5E1',
  bronze: '#F97316',
  dirt: '#A8A29E',
};

const TIER_ORDER = ['diamond', 'platinum', 'gold', 'silver', 'bronze', 'dirt'];

const props = defineProps({
  initialRecap: { type: Object, default: null },
  username: { type: String, default: '' },
});

const { perfState } = usePerformanceTier();
const wrappedOpen = isWrappedAvailable();
const period = ref('month');
const recap = ref(props.initialRecap);

const avgRankMeta = computed(() => getRankMeta(recap.value?.avg_rank || recap.value?.avg_score));
const avgRankBarColor = computed(
  () => TIER_BAR_COLORS[avgRankMeta.value?.key] || 'var(--tier-accent)'
);
const avgScorePercent = computed(() => {
  const score = Number(recap.value?.avg_score ?? 0);
  if (!Number.isFinite(score) || score <= 0) return 0;
  return Math.max(4, Math.min(100, Math.round((score / 25) * 100)));
});

const tierSegments = computed(() => {
  const dist = recap.value?.rank_distribution;
  if (!dist || typeof dist !== 'object') return [];
  const total = TIER_ORDER.reduce((sum, key) => sum + Number(dist[key] || 0), 0);
  if (total <= 0) return [];
  return TIER_ORDER.filter((key) => Number(dist[key] || 0) > 0).map((key) => ({
    tier: key,
    count: Number(dist[key]),
    pct: (Number(dist[key]) / total) * 100,
    color: TIER_BAR_COLORS[key],
    label: getRankMeta(key).label,
  }));
});

function recapItemRoute(entry) {
  if (!entry?.category_id || !entry?.subcategory_id || !entry?.item_id) return null;
  return `/categories/${safePathSegment(entry.category_id)}/${safePathSegment(entry.subcategory_id)}/${safePathSegment(entry.item_id)}/rate`;
}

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
