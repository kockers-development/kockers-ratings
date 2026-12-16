<template>
  <section class="mx-auto max-w-7xl px-5 py-12 sm:px-8 sm:py-16 lg:px-10">
    <!-- Top ZineFoil Collectible Search Console -->
    <div class="card-zine-deck relative flex flex-row overflow-visible">
      <div class="relative flex min-w-0 flex-1 flex-row overflow-hidden rounded-[22px]">
        <div class="relative min-w-0 flex-1 p-6 sm:p-9">
          <div
            class="pointer-events-none absolute inset-0 z-0"
            aria-hidden="true"
          >
            <ShaderStreetCanvas
              :intensity="0.72"
              :speed="0.38"
            />
          </div>
          <!-- Translucent Stencil Watermark -->
          <span
            class="pointer-events-none absolute right-5 top-4 z-0 select-none font-display text-[5rem] font-extrabold leading-none tracking-tighter text-[var(--tier-ink)] opacity-[0.06] dark:opacity-[0.09] sm:right-8 sm:top-5 sm:text-[8.5rem]"
            aria-hidden="true"
          >
            RAW
          </span>
          <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
          <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />
          <div class="relative z-10">
            <div class="flex flex-wrap items-center gap-2">
              <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
                {{ t('search.badge') }}
              </span>
            </div>
            <div class="mt-3 inline-flex max-w-full flex-col items-start">
              <KineticText
                :text="t('search.title')"
                tag="h1"
                mode="rise"
                class="font-display text-3xl font-extrabold text-[var(--tier-ink)] sm:text-5xl"
              />
              <GraffitiArt
                kind="underline"
                color="var(--tier-accent)"
                class="mt-1.5 h-3.5 w-full max-w-[240px]"
              />
            </div>
            <p class="mt-2.5 max-w-2xl text-sm font-medium leading-relaxed text-[var(--tier-muted)] sm:text-base">
              {{ t('search.subtitle') }}
            </p>

            <!-- Search Input + Sort Controls -->
            <div class="mt-7 grid gap-5 md:grid-cols-12">
              <div class="min-w-0 md:col-span-8">
                <label for="archive-search-input" class="mb-2 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                  {{ t('search.queryLabel') }}
                </label>
                <div class="relative">
                  <Search class="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--tier-muted)]" />
                  <input
                    id="archive-search-input"
                    v-model="query"
                    type="search"
                    :placeholder="t('search.queryPlaceholder')"
                    class="input-street pl-11"
                  />
                </div>
              </div>

              <div class="min-w-0 md:col-span-4">
                <label for="archive-sort-select" class="mb-2 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                  {{ t('search.sortLabel') }}
                </label>
                <StreetSelect
                  id="archive-sort-select"
                  v-model="sort"
                  :options="sortOptions"
                  :aria-label="t('search.sortLabel')"
                />
              </div>
            </div>

            <!-- Category & Subcategory Searchable Selectors (scales to 100+ categories) -->
            <div class="mt-6 grid gap-4 sm:grid-cols-2">
              <div class="min-w-0">
                <label for="archive-category-select" class="mb-2 block font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('search.categoryFilter') }}
                  <span v-if="categories.length" class="ml-1 text-[var(--tier-ink)]">({{ categories.length }})</span>
                </label>
                <StreetSelect
                  id="archive-category-select"
                  v-model="categoryId"
                  :options="categorySelectOptions"
                  :aria-label="t('search.categoryFilter')"
                  :searchable="true"
                  :search-placeholder="t('search.categorySearchPlaceholder')"
                />
              </div>

              <div class="min-w-0">
                <label for="archive-subcategory-select" class="mb-2 block font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('search.subcategoryFilter') }}
                  <span v-if="subcategories.length" class="ml-1 text-[var(--tier-ink)]">({{ subcategories.length }})</span>
                </label>
                <StreetSelect
                  id="archive-subcategory-select"
                  v-model="subcategoryId"
                  :options="subcategorySelectOptions"
                  :aria-label="t('search.subcategoryFilter')"
                  :searchable="true"
                  :search-placeholder="t('search.subcategorySearchPlaceholder')"
                  :class="!categoryId ? 'pointer-events-none opacity-60' : ''"
                />
              </div>
            </div>

            <!-- Rank Filter Pills -->
            <div class="mt-5">
              <p class="mb-2.5 font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                {{ t('search.rankFilter') }}
              </p>
              <div class="flex flex-wrap gap-2.5">
                <button
                  type="button"
                  class="btn-street px-4 py-1.5 text-xs"
                  :class="
                    rank === ''
                      ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                      : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                  "
                  @click="rank = ''"
                >
                  {{ t('search.anyTier') }}
                </button>
                <button
                  v-for="tier in rankTiers"
                  :key="tier.key"
                  type="button"
                  class="btn-street gap-2.5 px-4 py-1.5 text-xs uppercase"
                  :style="
                    rank === tier.key
                      ? { backgroundColor: tier.bg, color: tier.text }
                      : { backgroundColor: 'var(--kr-surface)', color: 'var(--tier-ink)' }
                  "
                  @click="rank = rank === tier.key ? '' : tier.key"
                >
                  <img :src="tier.gif" :alt="tier.label" class="medal-gif h-7 w-7 shrink-0 object-contain" />
                  <span>{{ tier.label }}</span>
                </button>
              </div>
            </div>

            <!-- Extra Filters: Score Range, Reviews, Date Period -->
            <div class="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
              <div>
                <label class="mb-1.5 block font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('search.minScoreLabel') }}
                </label>
                <input
                  v-model.number="minScore"
                  type="number"
                  step="0.5"
                  min="1"
                  max="25"
                  placeholder="1.0"
                  class="input-street"
                />
              </div>
              <div>
                <label class="mb-1.5 block font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('search.maxScoreLabel') }}
                </label>
                <input
                  v-model.number="maxScore"
                  type="number"
                  step="0.5"
                  min="0"
                  max="25"
                  placeholder="25.0"
                  class="input-street"
                />
              </div>
              <div>
                <label class="mb-1.5 block font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('search.periodLabel') }}
                </label>
                <StreetSelect v-model="period" :options="periodOptions" :aria-label="t('search.periodLabel')" />
              </div>
              <div class="flex items-end pb-2">
                <label class="inline-flex cursor-pointer items-center gap-2.5 text-xs font-bold text-[var(--tier-ink)]">
                  <input v-model="hasReviewsOnly" type="checkbox" class="checkbox-street" />
                  <span>{{ t('search.hasReviewsOnly') }}</span>
                </label>
              </div>
            </div>
          </div>
        </div>

        <!-- Hairline Divider (separate from rounded container) -->
        <div
          class="hidden w-[2px] shrink-0 bg-[var(--kr-outline)] sm:block"
          aria-hidden="true"
        />

        <!-- Vertical Right Collectible Foil Spine -->
        <div
          class="foil-sheen foil-spine-lime relative hidden w-10 shrink-0 flex-col items-center justify-between overflow-hidden py-6 select-none sm:flex"
          aria-hidden="true"
        >
          <div class="flex flex-col items-center gap-3">
            <span class="font-display text-xs font-extrabold leading-none">K</span>
            <span class="writing-vertical font-mono text-[10px] font-bold uppercase tracking-[0.24em]">
              {{ t('search.spineLabel') }}
            </span>
          </div>
          <span class="writing-vertical font-mono text-[10px] font-bold uppercase">
            {{ tp('common.items', total) }}
          </span>
        </div>
      </div>
    </div>

    <!-- Results Telemetry Bar -->
    <div class="mt-10 flex flex-wrap items-center justify-between gap-3">
      <div class="inline-flex items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-1.5 font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
        <span>
          {{ t('search.showingPrefix') }}
          <CountUpScore :value="items.length" :decimals="0" />
          {{ t('search.showingMid') }}
          <CountUpScore :value="total" :decimals="0" />
        </span>
      </div>

      <button
        v-if="hasActiveFilters"
        type="button"
        class="btn-street bg-[var(--kr-surface)] px-4 py-2 text-xs text-[var(--kr-crimson)] hover:bg-[var(--kr-danger-bg)]"
        @click="clearFilters"
      >
        <RotateCcw class="h-3.5 w-3.5" />
        <span>{{ t('search.clearFilters') }}</span>
      </button>
    </div>

    <!-- Loading Grid -->
    <div v-if="loading && items.length === 0" class="mt-8 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4">
      <SkeletonCard v-for="n in 8" :key="n" />
    </div>

    <!-- Error State -->
    <div v-else-if="errorMsg" class="card-poster mt-8 bg-[var(--kr-danger-bg)] p-10 text-center">
      <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">{{ t('search.failedTitle') }}</p>
      <p class="mt-2 text-sm text-[var(--tier-muted)] [overflow-wrap:anywhere]">{{ errorMsg }}</p>
      <button
        type="button"
        class="btn-street mt-4 bg-[var(--kr-surface)] px-5 py-2 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
        @click="runSearch(true)"
      >
        {{ t('common.retry') }}
      </button>
    </div>

    <!-- Items Grid -->
    <template v-else-if="items.length > 0">
      <div class="mt-8 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4">
        <ItemCard v-for="item in items" :key="item.id" :item="item" />
      </div>

      <div v-if="items.length < total" class="mt-10 flex justify-center">
        <MagneticWrap>
          <button
            type="button"
            :disabled="loadingMore"
            class="btn-street bg-[var(--tier-accent)] px-6 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
            @click="loadMore"
          >
            <span>{{ loadingMore ? t('common.loading') : t('common.loadMore') }}</span>
          </button>
        </MagneticWrap>
      </div>
    </template>

    <!-- Empty Results -->
    <div v-else class="card-poster bg-halftone relative mt-6 flex flex-col items-center gap-3 p-12 text-center">
      <SearchX class="h-10 w-10 text-[var(--kr-crimson)]" />
      <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">{{ t('search.nothingFound') }}</h2>
      <p class="max-w-md text-sm text-[var(--tier-muted)]">
        {{ t('search.nothingFoundHint') }}
      </p>
      <button
        v-if="hasActiveFilters"
        type="button"
        class="btn-street mt-2 bg-[var(--tier-accent)] px-5 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
        @click="clearFilters"
      >
        {{ t('search.resetFilters') }}
      </button>
      <div
        class="pointer-events-none mt-4 max-w-full text-[var(--tier-ink)] opacity-50 sm:absolute sm:bottom-4 sm:right-5 sm:mt-0"
        aria-hidden="true"
      >
        <GraffitiArt kind="stencil-stamp" />
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { RotateCcw, Search, SearchX } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { t, tp, translateSeededName } from '@/i18n';
import { getRankTiers } from '@/utils/ranking';
import { safePathSegment } from '@/utils/urlSafety';
import ItemCard from '@/components/ItemCard.vue';
import SkeletonCard from '@/components/SkeletonCard.vue';
import StreetSelect from '@/components/StreetSelect.vue';
import CountUpScore from '@/components/fx/CountUpScore.vue';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import KineticText from '@/components/fx/KineticText.vue';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ShaderStreetCanvas from '@/components/fx/ShaderStreetCanvas.vue';

const sortOptions = computed(() => [
  { value: 'top_rated', label: t('search.sortTopRated') },
  { value: 'lowest_rated', label: t('search.sortLowestRated') },
  { value: 'most_rated', label: t('search.sortMostRated') },
  { value: 'newest', label: t('search.sortNewest') },
  { value: 'oldest', label: t('search.sortOldest') },
]);

const periodOptions = computed(() => [
  { value: 'all', label: t('search.periodAll') },
  { value: 'week', label: t('search.periodWeek') },
  { value: 'month', label: t('search.periodMonth') },
  { value: 'year', label: t('search.periodYear') },
]);

const query = ref('');
const categoryId = ref('');
const subcategoryId = ref('');
const rank = ref('');
const sort = ref('top_rated');
const minScore = ref(null);
const maxScore = ref(null);
const period = ref('all');
const hasReviewsOnly = ref(false);
const categories = ref([]);
const subcategories = ref([]);
const items = ref([]);
const total = ref(0);
const offset = ref(0);
const limit = 24;

const loading = ref(true);
const loadingMore = ref(false);
const errorMsg = ref('');

let debounceTimer = null;

const rankTiers = computed(() => getRankTiers());

const categorySelectOptions = computed(() => [
  { value: '', label: t('search.allCategories') },
  ...categories.value.map((cat) => ({
    value: cat.id,
    label:
      cat.items_count != null
        ? `${translateSeededName(cat.name)} (${cat.items_count})`
        : translateSeededName(cat.name),
  })),
]);

const subcategorySelectOptions = computed(() => {
  if (!categoryId.value) {
    return [{ value: '', label: t('search.pickCategoryFirst') }];
  }
  return [
    { value: '', label: t('search.allSubcategories') },
    ...subcategories.value.map((sub) => ({
      value: sub.id,
      label:
        sub.items_count != null
          ? `${translateSeededName(sub.name)} (${sub.items_count})`
          : translateSeededName(sub.name),
    })),
  ];
});

const hasActiveFilters = computed(
  () =>
    Boolean(
      query.value.trim() ||
        categoryId.value ||
        subcategoryId.value ||
        rank.value ||
        sort.value !== 'top_rated' ||
        minScore.value !== null ||
        maxScore.value !== null ||
        period.value !== 'all' ||
        hasReviewsOnly.value
    )
);

async function fetchCategories() {
  try {
    const { data } = await api.get('/categories');
    categories.value = Array.isArray(data) ? data : [];
  } catch {
    categories.value = [];
  }
}

async function fetchSubcategories(catId) {
  if (!catId) {
    subcategories.value = [];
    return;
  }
  try {
    const { data } = await api.get(`/categories/${safePathSegment(catId)}`);
    subcategories.value = Array.isArray(data?.subcategories) ? data.subcategories : [];
  } catch {
    subcategories.value = [];
  }
}

async function runSearch(reset = true) {
  if (reset) {
    offset.value = 0;
    loading.value = true;
  } else {
    loadingMore.value = true;
  }
  errorMsg.value = '';

  try {
    const params = {
      sort: sort.value,
      limit,
      offset: offset.value,
    };
    if (query.value.trim()) params.q = query.value.trim();
    if (categoryId.value) params.category_id = categoryId.value;
    if (subcategoryId.value) params.subcategory_id = subcategoryId.value;
    if (rank.value) params.rank = rank.value;
    if (minScore.value !== null && minScore.value !== '' && !Number.isNaN(Number(minScore.value))) {
      params.min_score = Number(minScore.value);
    }
    if (maxScore.value !== null && maxScore.value !== '' && !Number.isNaN(Number(maxScore.value))) {
      params.max_score = Number(maxScore.value);
    }
    if (period.value && period.value !== 'all') params.period = period.value;
    if (hasReviewsOnly.value) params.has_reviews = true;

    const { data } = await api.get('/items/search', { params });
    const nextItems = Array.isArray(data?.items) ? data.items : [];
    total.value = Number(data?.total ?? nextItems.length);
    items.value = reset ? nextItems : [...items.value, ...nextItems];
  } catch (err) {
    errorMsg.value = extractApiError(err, t('errors.searchFailed'));
  } finally {
    loading.value = false;
    loadingMore.value = false;
  }
}

function loadMore() {
  offset.value += limit;
  runSearch(false);
}

function clearFilters() {
  query.value = '';
  categoryId.value = '';
  subcategoryId.value = '';
  subcategories.value = [];
  rank.value = '';
  sort.value = 'top_rated';
  minScore.value = null;
  maxScore.value = null;
  period.value = 'all';
  hasReviewsOnly.value = false;
}

watch([query, minScore, maxScore], () => {
  if (debounceTimer) clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {
    runSearch(true);
  }, 300);
});

watch(categoryId, (nextCat) => {
  subcategoryId.value = '';
  fetchSubcategories(nextCat);
  runSearch(true);
});

watch([subcategoryId, rank, sort, period, hasReviewsOnly], () => {
  runSearch(true);
});

onMounted(() => {
  fetchCategories();
  runSearch(true);
});

onUnmounted(() => {
  if (debounceTimer) {
    clearTimeout(debounceTimer);
    debounceTimer = null;
  }
});
</script>
