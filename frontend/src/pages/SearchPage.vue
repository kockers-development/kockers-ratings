<template>
  <section class="mx-auto max-w-7xl px-5 py-12 sm:px-8 sm:py-16 lg:px-10">
    <!-- Top ZineFoil Collectible Search Console -->
    <div class="card-zine-deck relative flex flex-row overflow-visible bg-[#FAF3EE]">
      <!-- Subtle Floating Sparkle -->
      <svg
        class="animate-sparkle pointer-events-none absolute -right-3 -top-3 z-30 h-7 w-7 drop-shadow-[1px_2px_0px_#240A07]"
        viewBox="0 0 32 32"
        aria-hidden="true"
      >
        <path
          d="M16 1 C17.2 10.5 21.5 14.8 31 16 C21.5 17.2 17.2 21.5 16 31 C14.8 21.5 10.5 17.2 1 16 C10.5 14.8 14.8 10.5 16 1 Z"
          fill="#A3D842"
          stroke="#240A07"
          stroke-width="1.6"
          stroke-linejoin="round"
        />
      </svg>

      <div class="relative min-w-0 flex-1 overflow-hidden rounded-l-[22px] p-6 sm:p-9">
        <div class="relative z-10">
          <span class="inline-block rounded-full border border-[#240A07] bg-[#A3D842] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[#240A07]">
            EXPLORE ALL
          </span>
          <h1 class="mt-3 font-display text-3xl font-extrabold text-[#240A07] sm:text-5xl">
            Search &amp; Filter
          </h1>
          <p class="mt-2.5 max-w-2xl text-sm font-medium leading-relaxed text-[#4E140E] sm:text-base">
            Search anything rated on Kockers by keyword, category, or rank tier.
          </p>

          <!-- Search Input + Sort Controls -->
          <div class="mt-7 grid gap-5 md:grid-cols-12">
            <div class="min-w-0 md:col-span-8">
              <label for="archive-search-input" class="mb-2 block font-mono text-xs font-bold uppercase tracking-wider text-[#240A07]">
                Keyword Query
              </label>
              <div class="relative">
                <Search class="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-[#4E140E]" />
                <input
                  id="archive-search-input"
                  v-model="query"
                  type="search"
                  placeholder="Search title or description..."
                  class="input-street pl-11"
                />
              </div>
            </div>

            <div class="min-w-0 md:col-span-4">
              <label for="archive-sort-select" class="mb-2 block font-mono text-xs font-bold uppercase tracking-wider text-[#240A07]">
                Sort Order
              </label>
              <StreetSelect
                id="archive-sort-select"
                v-model="sort"
                :options="sortOptions"
                aria-label="Sort order"
              />
            </div>
          </div>

          <!-- Category Filter Pills -->
          <div class="mt-6">
            <p class="mb-2.5 font-mono text-[11px] font-bold uppercase tracking-wider text-[#4E140E]">
              Category Filter
            </p>
            <div class="flex flex-wrap gap-2.5">
              <button
                type="button"
                class="btn-street px-4 py-1.5 text-xs"
                :class="categoryId === '' ? 'bg-[#A3D842] text-[#240A07]' : 'bg-[#FFFBFB] text-[#240A07]'"
                @click="categoryId = ''"
              >
                All Categories
              </button>
              <button
                v-for="cat in categories"
                :key="cat.id"
                type="button"
                class="btn-street max-w-full px-4 py-1.5 text-xs"
                :class="categoryId === cat.id ? 'bg-[#A3D842] text-[#240A07]' : 'bg-[#FFFBFB] text-[#240A07]'"
                @click="categoryId = categoryId === cat.id ? '' : cat.id"
              >
                <span class="min-w-0 truncate">{{ cat.name }}</span>
              </button>
            </div>
          </div>

          <!-- Rank Filter Pills -->
          <div class="mt-5">
            <p class="mb-2.5 font-mono text-[11px] font-bold uppercase tracking-wider text-[#4E140E]">
              Rank Tier
            </p>
            <div class="flex flex-wrap gap-2.5">
              <button
                type="button"
                class="btn-street px-4 py-1.5 text-xs"
                :class="rank === '' ? 'bg-[#A3D842] text-[#240A07]' : 'bg-[#FFFBFB] text-[#240A07]'"
                @click="rank = ''"
              >
                Any Tier
              </button>
              <button
                v-for="tier in rankTiers"
                :key="tier.key"
                type="button"
                class="btn-street gap-2.5 px-4 py-1.5 text-xs uppercase"
                :style="rank === tier.key ? { backgroundColor: tier.bg, color: tier.text } : { backgroundColor: '#FFFBFB', color: '#240A07' }"
                @click="rank = rank === tier.key ? '' : tier.key"
              >
                <img :src="tier.gif" :alt="tier.label" class="medal-gif h-7 w-7 shrink-0 object-contain" />
                <span>{{ tier.label }}</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Vertical Right Collectible Foil Spine -->
      <div
        class="foil-sheen foil-spine-lime relative hidden w-10 shrink-0 flex-col items-center justify-between overflow-hidden rounded-r-[22px] border-l-2 border-[#240A07] py-6 select-none sm:flex"
        aria-hidden="true"
      >
        <div class="flex flex-col items-center gap-3">
          <span class="font-display text-xs font-extrabold leading-none">K</span>
          <span class="writing-vertical font-mono text-[10px] font-bold uppercase tracking-[0.24em]">
            SEARCH // ALL
          </span>
        </div>
        <span class="writing-vertical font-mono text-[10px] font-bold">
          {{ total }} ITEMS
        </span>
      </div>
    </div>

    <!-- Results Telemetry Bar -->
    <div class="mt-10 flex flex-wrap items-center justify-between gap-3">
      <div class="inline-flex items-center gap-2 rounded-full border-2 border-[#240A07] bg-[#FAF3EE] px-4 py-1.5 font-mono text-xs font-bold uppercase text-[#240A07]">
        <span>SHOWING {{ items.length }} OF {{ total }} ITEMS</span>
      </div>

      <button
        v-if="hasActiveFilters"
        type="button"
        class="btn-street bg-[#FFFBFB] px-4 py-2 text-xs text-[#A8362C] hover:bg-[#FBE2DF]"
        @click="clearFilters"
      >
        <RotateCcw class="h-3.5 w-3.5" />
        <span>Clear Filters</span>
      </button>
    </div>

    <!-- Loading Grid -->
    <div v-if="loading && items.length === 0" class="mt-8 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4">
      <SkeletonCard v-for="n in 8" :key="n" />
    </div>

    <!-- Error State -->
    <div v-else-if="errorMsg" class="card-poster mt-8 bg-[#FBE2DF] p-10 text-center">
      <p class="font-display text-xl font-extrabold text-[#240A07]">Search Request Failed</p>
      <p class="mt-2 text-sm text-[#4E140E] [overflow-wrap:anywhere]">{{ errorMsg }}</p>
      <button type="button" class="btn-street mt-4 bg-[#FFFBFB] px-5 py-2 text-sm text-[#240A07]" @click="runSearch(true)">
        Retry
      </button>
    </div>

    <!-- Items Grid -->
    <template v-else-if="items.length > 0">
      <div class="mt-8 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4">
        <ItemCard v-for="item in items" :key="item.id" :item="item" />
      </div>

      <div v-if="items.length < total" class="mt-10 flex justify-center">
        <button
          type="button"
          :disabled="loadingMore"
          class="btn-street bg-[#A3D842] px-6 py-3 text-sm text-[#240A07]"
          @click="loadMore"
        >
          <span>{{ loadingMore ? 'Loading...' : 'Load More' }}</span>
        </button>
      </div>
    </template>

    <!-- Empty Results -->
    <div v-else class="card-poster bg-halftone mt-6 flex flex-col items-center gap-3 p-12 text-center">
      <SearchX class="h-10 w-10 text-[#A8362C]" />
      <h2 class="font-display text-2xl font-extrabold text-[#240A07]">Nothing Found</h2>
      <p class="max-w-md text-sm text-[#4E140E]">
        Try loosening your keyword or clearing one of the active rank/category filters.
      </p>
      <button
        v-if="hasActiveFilters"
        type="button"
        class="btn-street mt-2 bg-[#A3D842] px-5 py-2.5 text-sm text-[#240A07]"
        @click="clearFilters"
      >
        Reset All Filters
      </button>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { RotateCcw, Search, SearchX } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { RANK_META } from '@/utils/ranking';
import ItemCard from '@/components/ItemCard.vue';
import SkeletonCard from '@/components/SkeletonCard.vue';
import StreetSelect from '@/components/StreetSelect.vue';

const sortOptions = [
  { value: 'top_rated', label: 'Top Rated First' },
  { value: 'most_rated', label: 'Most Rated First' },
  { value: 'newest', label: 'Newest First' },
];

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

const rankTiers = computed(() => [
  RANK_META.diamond,
  RANK_META.platinum,
  RANK_META.gold,
  RANK_META.silver,
  RANK_META.bronze,
  RANK_META.dirt,
]);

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
    errorMsg.value = extractApiError(err, 'Could not query search endpoint.');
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
</script>
