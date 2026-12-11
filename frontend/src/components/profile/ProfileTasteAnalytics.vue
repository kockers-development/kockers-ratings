<template>
  <section class="mt-10 grid gap-6 lg:grid-cols-12">
    <!-- Module 1: Taste DNA (5 cols on lg) -->
    <article class="card-poster flex min-w-0 flex-col justify-between p-6 sm:p-7 lg:col-span-5">
      <div>
        <!-- Header -->
        <div class="flex flex-wrap items-start justify-between gap-3 border-b-2 border-dashed border-[var(--kr-outline)]/30 pb-4">
          <div class="min-w-0">
            <span class="inline-flex items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-ink)]">
              <SlidersHorizontal class="h-3 w-3 shrink-0" />
              <span>{{ tasteBadgeLabel }}</span>
            </span>
            <h2 class="mt-2 font-display text-2xl font-extrabold leading-tight text-[var(--tier-ink)] [overflow-wrap:anywhere]">
              {{ t('profile.tasteDnaTitle') }}
            </h2>
            <p class="mt-0.5 text-xs font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
              {{ t('profile.tasteDnaSubtitle') }}
            </p>
          </div>
        </div>

        <!-- Populated Taste DNA -->
        <template v-if="hasRatings">
          <!-- Highlights: Top Criterion, Scoring Style, Score Records -->
          <div class="mt-4 grid grid-cols-1 gap-2.5 sm:grid-cols-2">
            <div class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-3.5 py-2.5">
              <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                {{ t('profile.topCriterion') }}
              </p>
              <div class="mt-1 flex items-center justify-between gap-2">
                <span class="truncate font-display text-sm font-extrabold text-[var(--tier-ink)]">
                  {{ topCriterion ? topCriterion.label : '—' }}
                </span>
                <span
                  v-if="topCriterion"
                  class="shrink-0 rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-2 py-0.5 font-mono text-[10px] font-bold tabular-nums text-[var(--tier-contrast-ink)]"
                >
                  {{ topCriterion.percent }}%
                </span>
              </div>
            </div>

            <div class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3.5 py-2.5">
              <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                {{ t('profile.strictnessLabel') }}
              </p>
              <p class="mt-1 font-display text-sm font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                {{ strictnessProfile }}
              </p>
            </div>
          </div>

          <!-- High / Low Records -->
          <div
            v-if="hasRecords"
            class="mt-3 flex flex-wrap items-center gap-2"
          >
            <span
              v-if="highestScore !== null"
              class="inline-flex items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-1 font-mono text-[11px] font-bold tabular-nums text-[var(--tier-ink)]"
            >
              <ArrowUp class="h-3 w-3 shrink-0 text-[var(--tier-bar)]" />
              <span>{{ highLabel }}: {{ formatScore(highestScore) }}</span>
            </span>

            <span
              v-if="lowestScore !== null"
              class="inline-flex items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-1 font-mono text-[11px] font-bold tabular-nums text-[var(--tier-ink)]"
            >
              <ArrowDown class="h-3 w-3 shrink-0 text-[var(--kr-crimson)]" />
              <span>{{ lowLabel }}: {{ formatScore(lowestScore) }}</span>
            </span>
          </div>

          <!-- 7 Criteria Progress Bars -->
          <div class="mt-5 space-y-2.5">
            <div
              v-for="row in criteriaRows"
              :key="row.key"
              class="rounded-[20px] border px-3.5 py-2.5 transition-colors"
              :class="
                row.isTop
                  ? 'border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)]/70'
                  : 'border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)]'
              "
            >
              <div class="flex items-center justify-between gap-2">
                <div class="flex min-w-0 items-center gap-1.5">
                  <Sparkles
                    v-if="row.isTop"
                    class="h-3.5 w-3.5 shrink-0 text-[var(--tier-ink)]"
                  />
                  <span class="truncate font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                    {{ row.label }}
                  </span>
                  <span class="shrink-0 font-mono text-[10px] tabular-nums text-[var(--tier-muted)]">
                    ×{{ row.weight.toFixed(2) }}
                  </span>
                </div>

                <div class="flex shrink-0 items-center gap-2 font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]">
                  <span>
                    {{ row.display }}<span class="text-[var(--tier-muted)]">/{{ row.max }}</span>
                  </span>
                  <span class="rounded-full border border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] px-2 py-0.5 text-[10px] text-[var(--tier-muted)]">
                    {{ row.percent }}%
                  </span>
                </div>
              </div>

              <div class="mt-2 h-2.5 w-full overflow-hidden rounded-full border border-[var(--kr-outline)] bg-[var(--kr-bg)]">
                <div
                  class="h-full rounded-full transition-all duration-500 ease-out"
                  :style="{
                    width: `${row.percent}%`,
                    backgroundColor: row.isTop ? 'var(--tier-accent)' : 'var(--tier-bar)',
                  }"
                />
              </div>
            </div>
          </div>
        </template>

        <!-- Honest Empty State (0 ratings) -->
        <div
          v-else
          class="mt-6 flex flex-col items-center justify-center rounded-[22px] border-2 border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] px-5 py-10 text-center"
        >
          <BarChart3 class="h-9 w-9 text-[var(--tier-muted)]" />
          <p class="mt-3 max-w-xs text-sm font-semibold leading-relaxed text-[var(--tier-muted)] [overflow-wrap:anywhere]">
            {{ t('profile.tasteDnaEmpty') }}
          </p>
        </div>
      </div>
    </article>

    <!-- Module 2: Tier Breakdown & Collector Stamps (7 cols on lg) -->
    <article class="card-poster flex min-w-0 flex-col justify-between gap-6 p-6 sm:p-7 lg:col-span-7">
      <!-- Top Section: Interactive Tier Distribution -->
      <div>
        <div class="flex flex-wrap items-start justify-between gap-3">
          <div class="min-w-0">
            <span class="inline-flex items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-muted)]">
              <Filter class="h-3 w-3 shrink-0" />
              <span>{{ tierSectionHint }}</span>
            </span>
            <h2 class="mt-2 font-display text-2xl font-extrabold leading-tight text-[var(--tier-ink)] [overflow-wrap:anywhere]">
              {{ tierSectionTitle }}
            </h2>
          </div>

          <button
            v-if="activeTierFilter"
            type="button"
            class="btn-street bg-[var(--kr-surface-soft)] px-3.5 py-1.5 text-xs text-[var(--kr-crimson)] hover:bg-[var(--kr-danger-bg)]"
            @click="emit('toggle-tier-filter', activeTierFilter)"
          >
            <RotateCcw class="h-3.5 w-3.5 shrink-0" />
            <span>{{ resetFilterLabel }}</span>
          </button>
        </div>

        <!-- Segmented Tier Distribution Bar -->
        <div class="mt-4">
          <div
            v-if="totalDistributed > 0"
            class="flex h-4 w-full overflow-hidden rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] shadow-[2px_2px_0px_var(--kr-shadow)]"
            role="group"
            :aria-label="tierSectionTitle"
          >
            <button
              v-for="seg in activeSegments"
              :key="seg.key"
              type="button"
              class="h-full cursor-pointer transition-opacity duration-150 hover:opacity-85 focus-visible:outline-none"
              :class="activeTierFilter && activeTierFilter !== seg.key ? 'opacity-35' : 'opacity-100'"
              :style="{
                width: `${seg.percent}%`,
                backgroundColor: seg.bg,
              }"
              :aria-label="`${seg.label}: ${seg.count} (${Math.round(seg.percent)}%)`"
              @click="emit('toggle-tier-filter', seg.key)"
            />
          </div>
          <div
            v-else
            class="h-4 w-full rounded-full border-2 border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)]"
          />
        </div>

        <!-- 6 Clickable Tier Pills -->
        <div class="mt-4 grid grid-cols-2 gap-2.5 sm:grid-cols-3">
          <button
            v-for="tier in tierBreakdown"
            :key="tier.key"
            type="button"
            class="flex min-w-0 cursor-pointer items-center justify-between gap-2 rounded-full border-2 border-[var(--kr-outline)] px-3 py-2 text-left transition-all duration-150"
            :class="[
              activeTierFilter === tier.key
                ? '-translate-y-0.5 shadow-[3px_3px_0px_var(--kr-shadow)]'
                : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:-translate-y-0.5 hover:bg-[var(--tier-accent-soft)]',
              tier.count === 0 && activeTierFilter !== tier.key ? 'opacity-60' : '',
            ]"
            :style="
              activeTierFilter === tier.key
                ? { backgroundColor: tier.bg, color: tier.text }
                : undefined
            "
            :aria-pressed="activeTierFilter === tier.key"
            @click="emit('toggle-tier-filter', tier.key)"
          >
            <span class="flex min-w-0 items-center gap-2">
              <img
                :src="tier.gif"
                :alt="tier.label"
                class="h-6 w-6 shrink-0 object-contain"
              />
              <span class="truncate font-mono text-[11px] font-bold uppercase tracking-wider">
                {{ tier.label }}
              </span>
            </span>

            <span
              class="shrink-0 rounded-full border border-[var(--kr-outline)]/40 px-2 py-0.5 font-mono text-[11px] font-bold tabular-nums"
              :class="
                activeTierFilter === tier.key
                  ? 'bg-black/15 text-current'
                  : 'bg-[var(--kr-surface)] text-[var(--tier-ink)]'
              "
            >
              {{ tier.count }}
            </span>
          </button>
        </div>
      </div>

      <!-- Dashed Section Divider -->
      <div class="border-t-2 border-dashed border-[var(--kr-outline)]/30" />

      <!-- Bottom Section: 7 Collector Stamps (Achievements) -->
      <div>
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div class="min-w-0">
            <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
              {{ t('profile.achievementsTitle') }}
            </h3>
            <p class="mt-0.5 text-xs font-medium text-[var(--tier-muted)]">
              {{ t('profile.achievementsSubtitle') }}
            </p>
          </div>

          <span class="inline-flex shrink-0 items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3.5 py-1 font-mono text-xs font-bold tabular-nums text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]">
            <Award class="h-3.5 w-3.5 shrink-0" />
            <span>{{ unlockedBadgeText }}</span>
          </span>
        </div>

        <div class="mt-4 grid grid-cols-1 gap-2.5 sm:grid-cols-2">
          <div
            v-for="stamp in achievements"
            :key="stamp.id"
            class="flex min-w-0 items-center gap-3 rounded-[22px] border-2 px-3.5 py-3 transition-all duration-200"
            :class="
              stamp.unlocked
                ? 'border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] shadow-[3px_3px_0px_var(--kr-shadow)]'
                : 'border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] opacity-75'
            "
          >
            <!-- Round Icon Bubble -->
            <div
              class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)]"
              :class="
                stamp.unlocked
                  ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                  : 'bg-[var(--kr-surface)] text-[var(--tier-muted)]'
              "
            >
              <component :is="stamp.icon" class="h-4 w-4" />
            </div>

            <!-- Text & Progress -->
            <div class="min-w-0 flex-1">
              <div class="flex items-start justify-between gap-2">
                <p class="font-display text-sm font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ stamp.title }}
                </p>
                <span
                  v-if="stamp.unlocked"
                  class="inline-flex shrink-0 items-center gap-0.5 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2 py-0.5 font-mono text-[10px] font-bold text-[var(--tier-ink)]"
                  :aria-label="t('profile.achievementUnlocked')"
                >
                  <Check class="h-3 w-3 text-[var(--tier-bar)]" />
                </span>
                <span
                  v-else
                  class="shrink-0 rounded-full border border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] px-2 py-0.5 font-mono text-[10px] font-bold tabular-nums text-[var(--tier-muted)]"
                >
                  {{ stamp.current }}/{{ stamp.target }}
                </span>
              </div>
              <p class="mt-0.5 text-xs font-medium leading-snug text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                {{ stamp.desc }}
              </p>
            </div>
          </div>
        </div>
      </div>
    </article>
  </section>
</template>

<script setup>
import { computed } from 'vue';
import {
  ArrowDown,
  ArrowUp,
  Award,
  BarChart3,
  Check,
  Crown,
  Feather,
  Filter,
  Flame,
  Gem,
  Heart,
  PackagePlus,
  RotateCcw,
  SlidersHorizontal,
  Sparkles,
} from 'lucide-vue-next';
import { localeStore, t } from '@/i18n';
import { formatScore, getCriteriaConfig, getRankTiers } from '@/utils/ranking';

const props = defineProps({
  stats: {
    type: Object,
    default: () => ({}),
  },
  activeTierFilter: {
    type: String,
    default: '',
  },
});

const emit = defineEmits(['toggle-tier-filter']);

const hasRatings = computed(() => Number(props.stats?.ratings_count || 0) > 0);

const tasteBadgeLabel = computed(() =>
  localeStore.isRu.value ? 'Анализ оценок' : 'Scoring DNA'
);

const highLabel = computed(() => (localeStore.isRu.value ? 'Макс. балл' : 'Highest'));
const lowLabel = computed(() => (localeStore.isRu.value ? 'Мин. балл' : 'Lowest'));

const highestScore = computed(() => {
  const val = props.stats?.highest_score;
  return val !== null && val !== undefined && Number.isFinite(Number(val)) ? Number(val) : null;
});

const lowestScore = computed(() => {
  const val = props.stats?.lowest_score;
  return val !== null && val !== undefined && Number.isFinite(Number(val)) ? Number(val) : null;
});

const hasRecords = computed(() => highestScore.value !== null || lowestScore.value !== null);

const criteriaRows = computed(() => {
  const attrs = props.stats?.avg_attributes || {};
  const mapped = getCriteriaConfig().map((cfg) => {
    const raw = Number(attrs[cfg.key]);
    const valid = Number.isFinite(raw) && raw > 0 ? raw : 0;
    const clamped = Math.min(cfg.max, Math.max(0, valid));
    const percent = Math.round((clamped / cfg.max) * 100);
    return {
      ...cfg,
      value: clamped,
      display: valid > 0 ? clamped.toFixed(1) : '0.0',
      percent,
      isTop: false,
    };
  });

  let bestIdx = -1;
  let bestPercent = 0;
  mapped.forEach((row, idx) => {
    if (row.percent > bestPercent) {
      bestPercent = row.percent;
      bestIdx = idx;
    }
  });
  if (bestIdx >= 0) {
    mapped[bestIdx].isTop = true;
  }

  return mapped;
});

const topCriterion = computed(() => criteriaRows.value.find((r) => r.isTop) || null);

const strictnessProfile = computed(() => {
  const avg = Number(props.stats?.avg_score_given || 0);
  if (avg < 13) return t('profile.strictCritic');
  if (avg < 19) return t('profile.balancedCritic');
  return t('profile.generousCritic');
});

const tierSectionTitle = computed(() =>
  localeStore.isRu.value ? 'Распределение рангов' : 'Tier Breakdown'
);
const tierSectionHint = computed(() =>
  localeStore.isRu.value
    ? 'Клик по рангу фильтрует оценки ниже'
    : 'Click a tier to filter verdicts below'
);
const resetFilterLabel = computed(() =>
  localeStore.isRu.value ? 'Сбросить фильтр' : 'Clear filter'
);

const tierBreakdown = computed(() => {
  const dist = props.stats?.tier_distribution || {};
  return getRankTiers().map((tier) => ({
    ...tier,
    count: Math.max(0, Number(dist[tier.key] || 0)),
  }));
});

const totalDistributed = computed(() =>
  tierBreakdown.value.reduce((sum, item) => sum + item.count, 0)
);

const activeSegments = computed(() => {
  const total = totalDistributed.value;
  if (total <= 0) return [];
  return tierBreakdown.value
    .filter((tItem) => tItem.count > 0)
    .map((tItem) => ({
      ...tItem,
      percent: (tItem.count / total) * 100,
    }));
});

const achievements = computed(() => {
  const ratingsCount = Math.max(0, Number(props.stats?.ratings_count || 0));
  const reviewsWritten = Math.max(0, Number(props.stats?.reviews_written_count || 0));
  const diamondCount = Math.max(0, Number(props.stats?.tier_distribution?.diamond || 0));
  const createdCount = Math.max(0, Number(props.stats?.created_items_count || 0));
  const favoritesCount = Math.max(0, Number(props.stats?.favorites_count || 0));

  return [
    {
      id: 'firstVerdict',
      title: t('profile.achievements.firstVerdict.title'),
      desc: t('profile.achievements.firstVerdict.desc'),
      icon: Sparkles,
      current: Math.min(ratingsCount, 1),
      target: 1,
      unlocked: ratingsCount >= 1,
    },
    {
      id: 'fiveVerdicts',
      title: t('profile.achievements.fiveVerdicts.title'),
      desc: t('profile.achievements.fiveVerdicts.desc'),
      icon: Flame,
      current: Math.min(ratingsCount, 5),
      target: 5,
      unlocked: ratingsCount >= 5,
    },
    {
      id: 'tenVerdicts',
      title: t('profile.achievements.tenVerdicts.title'),
      desc: t('profile.achievements.tenVerdicts.desc'),
      icon: Crown,
      current: Math.min(ratingsCount, 10),
      target: 10,
      unlocked: ratingsCount >= 10,
    },
    {
      id: 'wordsmith',
      title: t('profile.achievements.wordsmith.title'),
      desc: t('profile.achievements.wordsmith.desc'),
      icon: Feather,
      current: Math.min(reviewsWritten, 3),
      target: 3,
      unlocked: reviewsWritten >= 3,
    },
    {
      id: 'diamondHunter',
      title: t('profile.achievements.diamondHunter.title'),
      desc: t('profile.achievements.diamondHunter.desc'),
      icon: Gem,
      current: Math.min(diamondCount, 1),
      target: 1,
      unlocked: diamondCount >= 1,
    },
    {
      id: 'curator',
      title: t('profile.achievements.curator.title'),
      desc: t('profile.achievements.curator.desc'),
      icon: PackagePlus,
      current: Math.min(createdCount, 1),
      target: 1,
      unlocked: createdCount >= 1,
    },
    {
      id: 'collector',
      title: t('profile.achievements.collector.title'),
      desc: t('profile.achievements.collector.desc'),
      icon: Heart,
      current: Math.min(favoritesCount, 3),
      target: 3,
      unlocked: favoritesCount >= 3,
    },
  ];
});

const unlockedCount = computed(
  () => achievements.value.filter((item) => item.unlocked).length
);

const unlockedBadgeText = computed(() =>
  t('profile.unlockedCount', {
    unlocked: unlockedCount.value,
    total: achievements.value.length,
  })
);
</script>
