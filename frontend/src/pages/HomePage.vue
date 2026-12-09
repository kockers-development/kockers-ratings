<template>
  <div>
    <!-- Split Street-Poster Hero -->
    <section class="relative overflow-hidden border-b-2 border-[#240A07] bg-[#FFFBFB]">
      <div class="mx-auto grid max-w-7xl items-center gap-14 px-5 py-20 sm:px-8 sm:py-28 lg:grid-cols-12 lg:gap-20 lg:px-10 lg:py-32">
        <!-- Left Hero Copy -->
        <div class="relative z-10 lg:col-span-7">
          <h1 class="flex flex-col items-start">
            <img
              :src="rateGraphic"
              alt="RATE"
              class="h-32 w-auto select-none drop-shadow-[5px_5px_0px_#240A07] sm:h-44 lg:h-52 xl:h-56"
            />
            <span class="-mt-2 font-display text-7xl font-extrabold leading-[0.85] tracking-tight text-[#240A07] sm:-mt-3 sm:text-[6.5rem] lg:text-[7.75rem] xl:text-[8.75rem]">
              ME.
            </span>
          </h1>

          <p class="mt-8 max-w-xl text-base font-medium leading-relaxed text-[#4E140E] sm:mt-10 sm:text-xl">
            Rate literally anything — movies, music, food, games, places, gadgets, or everyday things — using our weighted
            <span class="inline-block rounded-full border border-[#240A07] bg-[#A3D842] px-3 py-0.5 font-mono text-sm font-bold leading-none text-[#240A07]">25.00</span>
            point system. No hidden algorithms—only honest community scores.
          </p>

          <!-- CTA Strip -->
          <div class="mt-10 flex flex-wrap items-center gap-4 sm:mt-12 sm:gap-5">
            <router-link
              to="/categories"
              class="btn-street bg-[#A3D842] px-7 py-3.5 text-sm text-[#240A07] hover:bg-[#8FC837]"
            >
              <span>Explore Catalog</span>
              <ArrowRight class="h-4 w-4" />
            </router-link>

            <router-link
              to="/search"
              class="btn-street bg-[#FFFBFB] px-6 py-3.5 text-sm text-[#240A07] hover:bg-[#FAF3EE]"
            >
              <Search class="h-4 w-4" />
              <span>Search All</span>
            </router-link>

            <router-link
              :to="authStore.isAuth.value ? '/categories/create' : '/registration'"
              class="btn-street bg-[#240A07] px-6 py-3.5 text-sm text-[#FFFBFB] hover:bg-[#4E140E]"
            >
              <Plus class="h-4 w-4" />
              <span>{{ authStore.isAuth.value ? 'Add Category' : 'Join & Rate' }}</span>
            </router-link>
          </div>
        </div>

        <!-- Right Hero: Featured Popular Object Poster -->
        <div class="relative flex min-w-0 justify-center lg:col-span-5 lg:justify-end">
          <!-- Loading Skeleton (Arch / Vertical Pill) -->
          <div
            v-if="loading"
            class="card-tier-arch-host relative z-10 w-full max-w-sm sm:max-w-[380px]"
          >
            <div
              class="card-tier-arch animate-pulse overflow-hidden border-2 border-[#240A07]/30 bg-[#FAF3EE] p-4 shadow-[6px_6px_0px_rgba(36,10,7,0.18)] sm:p-5"
            >
              <div class="aspect-[4/4.8] w-full rounded-full border-2 border-[#240A07]/15 bg-[#EADCD4]" />
              <div class="mt-5 flex items-center gap-2">
                <div class="h-5 w-20 rounded-full bg-[#EADCD4]" />
                <div class="h-5 w-24 rounded-full bg-[#EADCD4]" />
              </div>
              <div class="mt-3 h-6 w-2/3 rounded-full bg-[#EADCD4]" />
              <div class="mt-2 h-4 w-1/2 rounded-full bg-[#EADCD4]" />
            </div>
          </div>

          <!-- Popular Item Arch / Vertical Pill Collectible -->
          <div v-else-if="popularItem" class="card-tier-arch-host relative w-full max-w-sm sm:max-w-[380px]">
            <!-- Floating 4-Point Sparkles on Hero Collectible Card -->
            <svg
              v-if="popularHasScore && popularRankMeta.sparkles >= 1"
              class="animate-sparkle pointer-events-none absolute -right-1 top-10 z-30 h-8 w-8 drop-shadow-[2px_2px_0px_#240A07]"
              viewBox="0 0 32 32"
              aria-hidden="true"
            >
              <path
                d="M16 1 C17.2 10.5 21.5 14.8 31 16 C21.5 17.2 17.2 21.5 16 31 C14.8 21.5 10.5 17.2 1 16 C10.5 14.8 14.8 10.5 16 1 Z"
                :fill="popularTierKey === 'diamond' ? '#9CF7F1' : popularTierKey === 'platinum' ? '#DCEBFF' : '#FFE97D'"
                stroke="#240A07"
                stroke-width="1.6"
                stroke-linejoin="round"
              />
            </svg>
            <svg
              v-if="popularHasScore && popularRankMeta.sparkles >= 2"
              class="animate-sparkle-delay pointer-events-none absolute -bottom-3.5 -left-3 z-30 h-7 w-7 drop-shadow-[2px_2px_0px_#240A07]"
              viewBox="0 0 32 32"
              aria-hidden="true"
            >
              <path
                d="M16 1 C17.2 10.5 21.5 14.8 31 16 C21.5 17.2 17.2 21.5 16 31 C14.8 21.5 10.5 17.2 1 16 C10.5 14.8 14.8 10.5 16 1 Z"
                :fill="popularTierKey === 'diamond' ? '#E5B4FF' : '#A5C7F0'"
                stroke="#240A07"
                stroke-width="1.6"
                stroke-linejoin="round"
              />
            </svg>

            <router-link
              :to="popularItemRoute"
              class="card-tier card-tier-arch group relative z-10 flex min-w-0 rotate-1 flex-col overflow-visible hover:rotate-0"
              :class="`card-tier-${popularTierKey}`"
            >
              <!-- Top Apex #1 Leader Crown Pill -->
              <span class="absolute -top-3.5 left-1/2 z-30 inline-flex -translate-x-1/2 items-center gap-1.5 whitespace-nowrap rounded-full border-2 border-[#240A07] bg-[#A3D842] px-3.5 py-1 font-mono text-[11px] font-bold uppercase tracking-wider text-[#240A07] shadow-[3px_3px_0px_#240A07]">
                <template v-if="popularHasScore">
                  <Crown class="h-3.5 w-3.5 shrink-0" />
                  <span>#1 TOP RATED</span>
                </template>
                <template v-else>
                  <Sparkles class="h-3.5 w-3.5 shrink-0" />
                  <span>FEATURED</span>
                </template>
              </span>

              <!-- Inner Clipped Tier Texture Layer -->
              <div
                class="pointer-events-none absolute inset-0 overflow-hidden rounded-[inherit]"
                aria-hidden="true"
              >
                <div
                  v-if="popularTierKey === 'diamond' || popularTierKey === 'platinum'"
                  class="foil-glitter-light h-full w-full opacity-35"
                />
                <div
                  v-else-if="popularTierKey === 'gold'"
                  class="foil-glitter-gold h-full w-full opacity-70"
                />
                <div
                  v-else-if="popularTierKey === 'dirt'"
                  class="bg-halftone h-full w-full opacity-45"
                />
              </div>

              <!-- Upper Arch Dome: Tall Vertical Pill Cover + Score + Giant 3D Medal -->
              <div class="relative z-10 px-4 pt-5 sm:px-5 sm:pt-5">
                <div class="relative mx-auto aspect-[4/4.8] w-full">
                  <div
                    class="foil-sheen absolute inset-0 overflow-hidden rounded-full border-2 border-[#240A07] bg-[#FAF3EE]"
                    :class="
                      popularTierKey === 'diamond'
                        ? 'cover-ring-diamond'
                        : popularTierKey === 'platinum'
                          ? 'cover-ring-platinum'
                          : popularTierKey === 'gold'
                            ? 'cover-ring-gold'
                            : ''
                    "
                  >
                    <img
                      v-if="popularCoverUrl && !heroImgError"
                      :src="popularCoverUrl"
                      :alt="popularItem.title"
                      class="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
                      @error="heroImgError = true"
                    />
                    <div v-else class="bg-halftone flex h-full w-full items-center justify-center p-6 text-center">
                      <span class="font-display text-2xl font-extrabold text-[#240A07]/40">NO COVER</span>
                    </div>

                    <!-- Subtle bottom scrim for clean badge/medal contrast -->
                    <div
                      class="pointer-events-none absolute inset-x-0 bottom-0 h-28 bg-gradient-to-t from-[#140A12]/65 via-[#140A12]/15 to-transparent"
                    />
                  </div>

                  <!-- Score Stamp Pill (bottom-left) -->
                  <div
                    class="absolute bottom-2 left-0 z-20 rounded-full border-2 border-[#240A07] px-4 py-1.5 shadow-[3px_3px_0px_#240A07]"
                    :style="
                      popularHasScore
                        ? { backgroundColor: popularRankMeta.bg, color: popularRankMeta.text }
                        : { backgroundColor: '#FFFBFB', color: '#240A07' }
                    "
                  >
                    <p class="font-mono text-[10px] font-bold uppercase opacity-80">
                      {{ popularHasScore ? `${popularRankMeta.label} TIER` : 'OPEN VOTE' }}
                    </p>
                    <p class="font-mono text-lg font-bold leading-none">
                      {{ popularHasScore ? formatScore(popularItem.avg_result) : 'UNRATED' }}
                    </p>
                  </div>

                  <!-- Signature Floating 3D Spinning Medal + Starburst (bottom-right) -->
                  <div
                    v-if="popularHasScore"
                    class="pointer-events-none absolute -bottom-4 -right-2 z-30 flex h-28 w-28 items-center justify-center sm:h-32 sm:w-32"
                  >
                    <img
                      :src="popularRankMeta.svg"
                      alt=""
                      aria-hidden="true"
                      class="animate-spin-slow group-hover-spin-fast absolute inset-0 h-full w-full object-contain"
                      :class="
                        popularTierKey === 'platinum'
                          ? 'drop-shadow-[0_0_8px_rgba(185,214,248,0.65)]'
                          : 'drop-shadow-[3px_3px_0px_#240A07]'
                      "
                    />
                    <img
                      :src="popularRankMeta.gif"
                      :alt="popularRankMeta.label"
                      class="medal-gif medal-gif-hover relative z-10 h-24 w-24 object-contain sm:h-28 sm:w-28"
                    />
                  </div>
                </div>
              </div>

              <!-- Lower Content Area -->
              <div class="relative z-10 flex min-w-0 flex-col gap-3 px-5 pb-5 pt-5">
                <div class="flex flex-wrap items-center gap-1.5">
                  <span
                    v-if="popularItem.subcategory?.name"
                    class="max-w-[min(100%,170px)] truncate rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
                    :class="
                      popularIsDarkCard
                        ? 'border-white/30 bg-white/10 text-[#E6F7FF]'
                        : 'border-[#240A07] bg-[#FFFBFB]/85 text-[#4E140E]'
                    "
                  >
                    {{ popularItem.subcategory.name }}
                  </span>
                  <span
                    class="inline-flex items-center gap-1 rounded-full border border-[#240A07] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
                    :class="`foil-spine-${popularTierKey}`"
                  >
                    {{ popularHasScore ? `#1 LEADER · ${popularRankMeta.label}` : 'OPEN' }}
                  </span>
                </div>

                <div class="flex items-center justify-between gap-3">
                  <div class="min-w-0">
                    <h2
                      class="line-clamp-2 font-display text-xl font-extrabold leading-tight transition-colors [overflow-wrap:anywhere] sm:text-2xl"
                      :class="
                        popularIsDarkCard
                          ? 'text-[#FFFBFB] group-hover:text-[#A4FBF4]'
                          : 'text-[#240A07] group-hover:text-[#A8362C]'
                      "
                    >
                      {{ popularItem.title }}
                    </h2>
                    <p
                      class="mt-1 font-mono text-xs"
                      :class="popularIsDarkCard ? 'text-white/75' : 'text-[#4E140E]'"
                    >
                      {{ popularItem.ratings_count || 0 }} community verdicts
                    </p>
                  </div>
                  <div class="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border-2 border-[#240A07] bg-[#A3D842] shadow-[2px_2px_0px_#240A07] transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5">
                    <ArrowUpRight class="h-5 w-5 text-[#240A07]" />
                  </div>
                </div>
              </div>
            </router-link>
          </div>

          <!-- Graceful Empty Featured Poster -->
          <div v-else class="card-poster relative w-full max-w-sm -rotate-1 p-6 text-center">
            <div
              class="street-tape pointer-events-none absolute -top-3 left-1/2 h-5 w-24 -translate-x-1/2 rounded-full"
              aria-hidden="true"
            />
            <span class="mt-1 inline-block rounded-full border border-[#240A07] bg-[#A3D842] px-3 py-0.5 font-mono text-xs font-bold uppercase">
              READY TO START
            </span>
            <h2 class="mt-3 font-display text-2xl font-extrabold text-[#240A07]">
              Add the First Item
            </h2>
            <p class="mt-2 text-sm text-[#4E140E]">
              Pick any category and add the first item for everyone to rate.
            </p>
            <router-link
              to="/categories"
              class="btn-street mt-5 w-full bg-[#A3D842] px-4 py-2.5 text-sm text-[#240A07]"
            >
              Browse Categories
            </router-link>
          </div>
        </div>
      </div>
    </section>

    <!-- Interactive Category Stamp Strip -->
    <section class="border-b-2 border-[#240A07] bg-[#FAF3EE] py-12 sm:py-14">
      <div class="mx-auto max-w-7xl px-5 sm:px-8 lg:px-10">
        <div class="flex flex-wrap items-center justify-between gap-4">
          <div class="flex items-center gap-2">
            <Layers class="h-4 w-4 text-[#A8362C]" />
            <span class="font-mono text-xs font-bold uppercase tracking-widest text-[#240A07]">
              CATEGORIES
            </span>
          </div>
          <router-link
            to="/categories"
            class="inline-flex items-center gap-1 font-mono text-xs font-bold uppercase text-[#A8362C] hover:underline"
          >
            All Categories
            <ArrowRight class="h-3.5 w-3.5" />
          </router-link>
        </div>

        <div class="mt-6 flex flex-wrap gap-3.5 sm:mt-7 sm:gap-4">
          <button
            type="button"
            class="btn-street px-5 py-2 text-xs uppercase"
            :class="selectedCategoryId === '' ? 'bg-[#A3D842] text-[#240A07]' : 'bg-[#FFFBFB] text-[#240A07]'"
            @click="selectedCategoryId = ''"
          >
            All Featured
          </button>

          <button
            v-for="cat in categories"
            :key="cat.id"
            type="button"
            class="btn-street max-w-full px-5 py-2 text-xs"
            :class="selectedCategoryId === cat.id ? 'bg-[#A3D842] text-[#240A07]' : 'bg-[#FFFBFB] text-[#240A07]'"
            @click="selectedCategoryId = selectedCategoryId === cat.id ? '' : cat.id"
          >
            <span class="min-w-0 truncate">{{ cat.name }}</span>
            <span class="shrink-0 rounded-full border border-[#240A07]/40 bg-[#FAF3EE] px-2 py-0.5 font-mono text-[10px]">
              {{ cat.items_count ?? 0 }}
            </span>
          </button>
        </div>
      </div>
    </section>

    <!-- Popular Categories Showcase -->
    <section class="mx-auto max-w-7xl px-5 py-20 sm:px-8 sm:py-28 lg:px-10">
      <!-- Skeleton State -->
      <div v-if="loading" class="space-y-24">
        <div v-for="n in 2" :key="n">
          <div class="mb-10 h-8 w-56 animate-pulse rounded-full bg-[#EADCD4]" />
          <div class="grid grid-cols-1 gap-8 sm:grid-cols-2 sm:gap-9 lg:grid-cols-4">
            <SkeletonCard v-for="k in 4" :key="k" />
          </div>
        </div>
      </div>

      <!-- Error Banner -->
      <div
        v-else-if="loadError"
        class="card-poster flex flex-col items-center gap-4 bg-[#FBE2DF] p-10 text-center"
      >
        <p class="font-display text-2xl font-extrabold text-[#240A07]">Connection Interrupted</p>
        <p class="max-w-md text-sm font-medium text-[#4E140E] [overflow-wrap:anywhere]">{{ loadError }}</p>
        <button
          type="button"
          class="btn-street bg-[#FFFBFB] px-6 py-2.5 text-sm text-[#240A07]"
          @click="fetchHomeData"
        >
          Retry
        </button>
      </div>

      <!-- Category Sections -->
      <div v-else-if="visibleSections.length > 0" class="space-y-24 sm:space-y-28">
        <div
          v-for="(cat, idx) in visibleSections"
          :key="cat.id"
          class="animate-poster-in relative"
          :style="{ animationDelay: `${idx * 70}ms` }"
        >
          <div class="mb-10 flex flex-wrap items-end justify-between gap-5 border-b-2 border-[#240A07] pb-6 sm:mb-12">
            <div class="flex min-w-0 max-w-full items-center gap-4">
              <span
                class="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border-2 border-[#240A07] bg-[#A3D842] font-mono text-sm font-bold text-[#240A07] shadow-[3px_3px_0px_#240A07]"
              >
                0{{ idx + 1 }}
              </span>
              <div class="min-w-0">
                <span class="font-mono text-[11px] font-bold uppercase tracking-widest text-[#4E140E]">
                  POPULAR
                </span>
                <h2 class="font-display text-2xl font-extrabold text-[#240A07] [overflow-wrap:anywhere] sm:text-3xl">
                  {{ cat.name }}
                </h2>
              </div>
            </div>

            <router-link
              :to="`/categories/${cat.id}`"
              class="btn-street max-w-full bg-[#FFFBFB] px-5 py-2.5 text-xs font-bold text-[#240A07] hover:bg-[#A3D842]"
            >
              <span class="min-w-0 truncate">Open {{ cat.name }}</span>
              <ArrowUpRight class="h-4 w-4 shrink-0" />
            </router-link>
          </div>

          <div
            v-if="flattenCategoryItems(cat).length > 0"
            class="grid grid-cols-1 gap-8 sm:grid-cols-2 sm:gap-9 lg:grid-cols-4"
          >
            <ItemCard
              v-for="item in flattenCategoryItems(cat)"
              :key="item.id"
              :item="item"
              :category-id="cat.id"
            />
          </div>

          <div
            v-else
            class="bg-halftone rounded-2xl border-2 border-dashed border-[#240A07]/40 p-8 text-center"
          >
            <p class="font-mono text-sm font-bold text-[#4E140E] [overflow-wrap:anywhere]">
              No items added under {{ cat.name }} yet.
            </p>
            <router-link
              :to="`/categories/${cat.id}`"
              class="btn-street mt-4 bg-[#FAF3EE] px-4 py-2 text-xs text-[#240A07]"
            >
              Explore Subcategories
            </router-link>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div
        v-else
        class="card-poster bg-halftone flex flex-col items-center gap-4 p-12 text-center"
      >
        <h2 class="font-display text-2xl font-extrabold text-[#240A07]">Nothing Here Yet</h2>
        <p class="max-w-md text-sm text-[#4E140E]">
          No featured items found in this category yet. Open the full catalog or reset your filter.
        </p>
        <div class="flex flex-wrap gap-3">
          <button
            v-if="selectedCategoryId"
            type="button"
            class="btn-street bg-[#A3D842] px-5 py-2.5 text-sm text-[#240A07]"
            @click="selectedCategoryId = ''"
          >
            Show All Popular
          </button>
          <router-link to="/categories" class="btn-street bg-[#FFFBFB] px-5 py-2.5 text-sm text-[#240A07]">
            Explore Full Catalog
          </router-link>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { ArrowRight, ArrowUpRight, Crown, Layers, Plus, Search, Sparkles } from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { formatScore, getRankMeta } from '@/utils/ranking';
import rateGraphic from '@/assets/rate.svg';
import ItemCard from '@/components/ItemCard.vue';
import SkeletonCard from '@/components/SkeletonCard.vue';

const loading = ref(true);
const loadError = ref('');
const popularItem = ref(null);
const popularCategories = ref([]);
const categories = ref([]);
const selectedCategoryId = ref('');
const heroImgError = ref(false);

const popularCoverUrl = computed(() =>
  resolveMediaUrl(popularItem.value?.photo?.url || popularItem.value?.photo?.thumbnail_url || '')
);

const popularHasScore = computed(
  () =>
    popularItem.value?.avg_result !== null &&
    popularItem.value?.avg_result !== undefined &&
    Number(popularItem.value?.ratings_count || 0) > 0
);

const popularRankMeta = computed(() =>
  getRankMeta(popularItem.value?.icon || popularItem.value?.avg_result)
);

const popularTierKey = computed(() =>
  popularHasScore.value ? popularRankMeta.value.key : 'unrated'
);

const popularIsDarkCard = computed(
  () => popularHasScore.value && Boolean(popularRankMeta.value.isDarkCard)
);

const popularItemRoute = computed(() => {
  const item = popularItem.value;
  if (!item) return '/categories';
  const catId = item.subcategory?.category_id || item.subcategory?.category?.id || 'archive';
  const subId = item.subcategory_id || item.subcategory?.id || 'general';
  return `/categories/${catId}/${subId}/${item.id}/rate`;
});

const visibleSections = computed(() => {
  if (!selectedCategoryId.value) return popularCategories.value;
  const matched = popularCategories.value.filter((c) => c.id === selectedCategoryId.value);
  return matched;
});

function flattenCategoryItems(category) {
  const seen = new Set();
  const list = [];
  for (const sub of category.subcategories || []) {
    for (const item of sub.items || []) {
      if (seen.has(item.id)) continue;
      seen.add(item.id);
      list.push({
        ...item,
        subcategory_id: item.subcategory_id || sub.id,
        subcategory: item.subcategory || {
          id: sub.id,
          name: sub.name,
          category_id: category.id,
        },
      });
    }
  }
  return list.slice(0, 8);
}

async function fetchHomeData() {
  loading.value = true;
  loadError.value = '';
  try {
    const [popItemRes, popCatsRes, catsRes] = await Promise.all([
      api.get('/items/popular'),
      api.get('/categories/popular'),
      api.get('/categories'),
    ]);
    popularItem.value = popItemRes.data || null;
    popularCategories.value = Array.isArray(popCatsRes.data) ? popCatsRes.data : [];
    categories.value = Array.isArray(catsRes.data) ? catsRes.data : [];
  } catch (err) {
    loadError.value = extractApiError(err, 'Unable to reach Kockers API.');
  } finally {
    loading.value = false;
  }
}

onMounted(fetchHomeData);
</script>
