<template>
  <section class="mx-auto max-w-7xl px-5 py-12 sm:px-8 sm:py-16 lg:px-10">
    <Teleport to="body">
      <ChromeStage3D
        v-if="canUseWebGL"
        preset="tier"
        tier-key="unrated"
        class="pointer-events-none fixed inset-0 z-0 hidden h-full w-full opacity-80 lg:block"
      />
    </Teleport>
    <!-- Top ZineFoil Collectible Search Console -->
    <div class="card-zine-deck relative flex flex-row overflow-visible bg-[var(--kr-surface-soft)]">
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
          <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
          <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />
          <div class="relative z-10">
            <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
              {{ t('search.badge') }}
            </span>
            <KineticText
              :text="t('search.title')"
              tag="h1"
              mode="rise"
              class="mt-3 font-display text-3xl font-extrabold text-[var(--tier-ink)] sm:text-5xl"
            />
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

            <!-- Category Filter Pills -->
            <div class="mt-6">
              <p class="mb-2.5 font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                {{ t('search.categoryFilter') }}
              </p>
              <div class="flex flex-wrap gap-2.5">
                <button
                  type="button"
                  class="btn-street px-4 py-1.5 text-xs"
                  :class="
                    categoryId === ''
                      ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                      : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                  "
                  @click="categoryId = ''"
                >
                  {{ t('search.allCategories') }}
                </button>
                <button
                  v-for="cat in categories"
                  :key="cat.id"
                  type="button"
                  class="btn-street max-w-full px-4 py-1.5 text-xs"
                  :class="
                    categoryId === cat.id
                      ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                      : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                  "
                  @click="categoryId = categoryId === cat.id ? '' : cat.id"
                >
                  <span class="min-w-0 truncate">{{ translateSeededName(cat.name) }}</span>
                </button>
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
    <div v-else class="card-poster bg-halftone mt-6 flex flex-col items-center gap-3 p-12 text-center">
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
    </div>
  </section>
</template>

<script setup>
import { computed, defineAsyncComponent, onMounted, onUnmounted, ref, watch } from 'vue';
import { RotateCcw, Search, SearchX } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { t, tp, translateSeededName } from '@/i18n';
import { usePerformanceTier } from '@/composables/usePerformanceTier';
import { getRankTiers } from '@/utils/ranking';
import ItemCard from '@/components/ItemCard.vue';
import SkeletonCard from '@/components/SkeletonCard.vue';
import StreetSelect from '@/components/StreetSelect.vue';
import CountUpScore from '@/components/fx/CountUpScore.vue';
import KineticText from '@/components/fx/KineticText.vue';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ShaderStreetCanvas from '@/components/fx/ShaderStreetCanvas.vue';

const ChromeStage3D = defineAsyncComponent(() => import('@/components/fx/ChromeStage3D.vue'));
const { canUseWebGL } = usePerformanceTier();

const sortOptions = computed(() => [
  { value: 'top_rated', label: t('search.sortTopRated') },
  { value: 'most_rated', label: t('search.sortMostRated') },
  { value: 'newest', label: t('search.sortNewest') },
]);

const query = ref('');
const categoryId = ref('');
const rank = ref('');
const sort = ref('top_rated');
const categories = ref([]);
const items = ref([]);
const total = ref(0);
const offset = ref(0);
const limit = 24;

const loading = ref(true);
const loadingMore = ref(false);
const errorMsg = ref('');

let debounceTimer = null;

const rankTiers = computed(() => getRankTiers());

const hasActiveFilters = computed(
  () => Boolean(query.value.trim() || categoryId.value || rank.value || sort.value !== 'top_rated')
);

async function fetchCategories() {
  try {
    const { data } = await api.get('/categories');
    categories.value = Array.isArray(data) ? data : [];
  } catch {
    categories.value = [];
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
    if (rank.value) params.rank = rank.value;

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
  rank.value = '';
  sort.value = 'top_rated';
}

watch(query, () => {
  if (debounceTimer) clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {
    runSearch(true);
  }, 300);
});

watch([categoryId, rank, sort], () => {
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
