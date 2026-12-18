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
            <div class="mt-7 grid gap-4 md:grid-cols-12 md:items-end">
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

            <!-- Category & Subcategory Searchable Selectors -->
            <div class="mt-5 grid gap-4 sm:grid-cols-2 sm:items-end">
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

            <!-- Extra Subgenres Multi-Select Pills -->
            <div
              v-if="categoryId && availableSubgenres.length > 0"
              class="mt-4 space-y-2 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3.5"
            >
              <div class="flex flex-wrap items-center justify-between gap-2">
                <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                  {{ t('search.subgenresLabel') }}
                </span>
                <span class="rounded-full border border-[var(--kr-outline)]/40 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[11px] font-bold tabular-nums text-[var(--tier-muted)]">
                  {{ subgenreIds.length }} / 10
                </span>
              </div>
              <p class="font-mono text-[11px] font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                {{ t('search.subgenreHint') }}
              </p>
              <div class="flex flex-wrap gap-2 pt-0.5">
                <button
                  v-for="sg in availableSubgenres"
                  :key="sg.id"
                  type="button"
                  class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-1 font-mono text-xs font-bold transition-colors [overflow-wrap:anywhere]"
                  :class="
                    isSubgenreSelected(sg.id)
                      ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                      : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                  "
                  @click="toggleSubgenre(sg.id)"
                >
                  <span>{{ isSubgenreSelected(sg.id) ? '✓ ' : '+ ' }}{{ translateSeededName(sg.name) }}</span>
                </button>
              </div>
            </div>

            <!-- Format, Rubric Preset & Creator Filters -->
            <div class="mt-5 grid gap-4 md:grid-cols-12 md:items-end">
              <div class="min-w-0 md:col-span-4">
                <label for="archive-kind-select" class="mb-2 block font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('search.itemKindLabel') }}
                </label>
                <StreetSelect
                  id="archive-kind-select"
                  v-model="itemKind"
                  :options="itemKindOptions"
                  :aria-label="t('search.itemKindLabel')"
                />
              </div>

              <div class="min-w-0 md:col-span-4">
                <label for="archive-preset-select" class="mb-2 block font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('search.rubricPresetLabel') }}
                </label>
                <StreetSelect
                  id="archive-preset-select"
                  v-model="rubricPreset"
                  :options="rubricPresetOptions"
                  :aria-label="t('search.rubricPresetLabel')"
                />
              </div>

              <div class="min-w-0 md:col-span-4">
                <label for="archive-creator-input" class="mb-2 block font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('search.creatorFilterLabel') }}
                </label>

                <div
                  v-if="creatorId"
                  class="flex min-h-[46px] w-full min-w-0 items-center justify-between gap-2 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-3.5 py-1.5 shadow-[2px_2px_0px_var(--kr-shadow)]"
                >
                  <div class="flex min-w-0 flex-1 items-center gap-2">
                    <User class="h-4 w-4 shrink-0 text-[var(--tier-ink)]" />
                    <span class="min-w-0 truncate text-sm font-bold text-[var(--tier-ink)]">
                      {{ selectedCreatorDisplayName }}
                    </span>
                    <span
                      v-if="selectedCreator?.kind"
                      class="hidden shrink-0 rounded-full border border-[var(--kr-outline)]/40 bg-[var(--kr-surface)] px-2 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)] sm:inline-block"
                    >
                      {{ creatorKindLabel(selectedCreator.kind) }}
                    </span>
                  </div>
                  <button
                    type="button"
                    class="flex h-7 w-7 shrink-0 cursor-pointer items-center justify-center rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--kr-danger-bg)] hover:text-[var(--kr-crimson-ink)]"
                    :aria-label="t('search.clearCreatorAria')"
                    @click="clearCreatorFilter"
                  >
                    <X class="h-3.5 w-3.5" />
                  </button>
                </div>

                <CreatorAutocompleteInput
                  v-else
                  id="archive-creator-input"
                  v-model="creatorQuery"
                  :placeholder="t('search.creatorPlaceholder')"
                  :aria-label="t('search.creatorFilterLabel')"
                  @select="onCreatorSelect"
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

            <!-- Score Range, Release Year Range & Date Period -->
            <div class="mt-5 grid grid-cols-2 gap-3.5 lg:grid-cols-12 lg:items-end">
              <div class="min-w-0 lg:col-span-2">
                <label for="archive-min-score" class="mb-1.5 block font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('search.minScoreLabel') }}
                </label>
                <input
                  id="archive-min-score"
                  v-model.number="minScore"
                  type="number"
                  step="0.5"
                  min="1"
                  max="25"
                  placeholder="1.0"
                  class="input-street"
                />
              </div>

              <div class="min-w-0 lg:col-span-2">
                <label for="archive-max-score" class="mb-1.5 block font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('search.maxScoreLabel') }}
                </label>
                <input
                  id="archive-max-score"
                  v-model.number="maxScore"
                  type="number"
                  step="0.5"
                  min="0"
                  max="25"
                  placeholder="25.0"
                  class="input-street"
                />
              </div>

              <div class="min-w-0 lg:col-span-2">
                <label for="archive-year-from" class="mb-1.5 block font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('search.yearFromLabel') }}
                </label>
                <input
                  id="archive-year-from"
                  v-model="yearFrom"
                  type="number"
                  step="1"
                  min="1850"
                  max="2100"
                  :placeholder="t('search.yearFromPlaceholder')"
                  class="input-street"
                />
              </div>

              <div class="min-w-0 lg:col-span-2">
                <label for="archive-year-to" class="mb-1.5 block font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('search.yearToLabel') }}
                </label>
                <input
                  id="archive-year-to"
                  v-model="yearTo"
                  type="number"
                  step="1"
                  min="1850"
                  max="2100"
                  :placeholder="t('search.yearToPlaceholder')"
                  class="input-street"
                />
              </div>

              <div class="col-span-2 min-w-0 lg:col-span-4">
                <label for="archive-period-select" class="mb-1.5 block font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('search.periodLabel') }}
                </label>
                <StreetSelect
                  id="archive-period-select"
                  v-model="period"
                  :options="periodOptions"
                  :aria-label="t('search.periodLabel')"
                />
              </div>
            </div>

            <!-- Boolean Filter Toggles -->
            <div class="mt-4 flex flex-wrap items-center gap-x-6 gap-y-2.5">
              <label class="inline-flex min-w-0 cursor-pointer items-center gap-2.5 text-xs font-bold text-[var(--tier-ink)]">
                <input v-model="hasReviewsOnly" type="checkbox" class="checkbox-street shrink-0" />
                <span style="overflow-wrap: anywhere">{{ t('search.hasReviewsOnly') }}</span>
              </label>

              <label class="inline-flex min-w-0 cursor-pointer items-center gap-2.5 text-xs font-bold text-[var(--tier-ink)]">
                <input v-model="topLevelOnly" type="checkbox" class="checkbox-street shrink-0" />
                <span style="overflow-wrap: anywhere">{{ t('search.topLevelOnly') }}</span>
              </label>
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
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { RotateCcw, Search, SearchX, User, X } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { toast } from '@/store/toastStore';
import { t, tp, translateSeededName } from '@/i18n';
import { getRankTiers, getRubricPresets } from '@/utils/ranking';
import { safePathSegment } from '@/utils/urlSafety';
import CreatorAutocompleteInput from '@/components/CreatorAutocompleteInput.vue';
import ItemCard from '@/components/ItemCard.vue';
import SkeletonCard from '@/components/SkeletonCard.vue';
import StreetSelect from '@/components/StreetSelect.vue';
import CountUpScore from '@/components/fx/CountUpScore.vue';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import KineticText from '@/components/fx/KineticText.vue';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ShaderStreetCanvas from '@/components/fx/ShaderStreetCanvas.vue';

const route = useRoute();
const router = useRouter();

const ALLOWED_SORTS = new Set([
  'top_rated',
  'lowest_rated',
  'most_rated',
  'newest',
  'oldest',
  'year_desc',
  'year_asc',
]);
const ALLOWED_PERIODS = new Set(['all', 'week', 'month', 'year']);
const ALLOWED_ITEM_KINDS = new Set(['item', 'container']);
const ALLOWED_PRESETS = new Set(['universal', 'media', 'music', 'quick']);

function readScalarQuery(value) {
  if (Array.isArray(value)) return String(value[0] ?? '').trim();
  if (value === null || value === undefined) return '';
  return String(value).trim();
}

function parseScoreQuery(value) {
  const raw = readScalarQuery(value);
  if (!raw) return null;
  const num = Number(raw);
  return Number.isFinite(num) && num >= 0 && num <= 25 ? num : null;
}

function parseYearQuery(value) {
  const raw = readScalarQuery(value);
  if (!raw) return '';
  const num = Number(raw);
  return Number.isInteger(num) && num >= 1850 && num <= 2100 ? String(num) : '';
}

function parseValidYear(value) {
  const raw = value === null || value === undefined ? '' : String(value).trim();
  if (!raw) return null;
  const num = Number(raw);
  return Number.isInteger(num) && num >= 1850 && num <= 2100 ? num : null;
}

function parseSubgenreIdsQuery(qObj, primarySubcatId = '') {
  if (!qObj) return [];
  const rawMulti = qObj.subgenre_ids;
  const rawSingle = qObj.subgenre_id;
  const source =
    rawMulti !== undefined && rawMulti !== null && String(rawMulti).trim() !== ''
      ? rawMulti
      : rawSingle;
  if (source === undefined || source === null) return [];
  const tokens = (Array.isArray(source) ? source : [source])
    .flatMap((part) => String(part ?? '').split(','))
    .map((s) => s.trim())
    .filter((s) => Boolean(s) && s !== primarySubcatId);
  const seen = new Set();
  const out = [];
  for (const id of tokens) {
    if (seen.has(id)) continue;
    seen.add(id);
    out.push(id);
    if (out.length >= 10) break;
  }
  return out;
}

const sortOptions = computed(() => [
  { value: 'top_rated', label: t('search.sortTopRated') },
  { value: 'lowest_rated', label: t('search.sortLowestRated') },
  { value: 'most_rated', label: t('search.sortMostRated') },
  { value: 'newest', label: t('search.sortNewest') },
  { value: 'oldest', label: t('search.sortOldest') },
  { value: 'year_desc', label: t('search.sortYearDesc') },
  { value: 'year_asc', label: t('search.sortYearAsc') },
]);

const periodOptions = computed(() => [
  { value: 'all', label: t('search.periodAll') },
  { value: 'week', label: t('search.periodWeek') },
  { value: 'month', label: t('search.periodMonth') },
  { value: 'year', label: t('search.periodYear') },
]);

const itemKindOptions = computed(() => [
  { value: '', label: t('search.itemKindAll') },
  { value: 'container', label: t('search.itemKindContainer') },
  { value: 'item', label: t('search.itemKindSingle') },
]);

const rubricPresetOptions = computed(() => [
  { value: '', label: t('search.rubricPresetAll') },
  ...getRubricPresets().map((preset) => ({
    value: preset.id,
    label: preset.title,
  })),
]);

const initSort = readScalarQuery(route.query.sort);
const initPeriod = readScalarQuery(route.query.period);
const initKind = readScalarQuery(route.query.item_kind);
const initPreset = readScalarQuery(route.query.rubric_preset);
const initIncludeChildren = readScalarQuery(route.query.include_children).toLowerCase();
const initHasReviews = readScalarQuery(route.query.has_reviews).toLowerCase();

const query = ref(readScalarQuery(route.query.q));
const categoryId = ref(readScalarQuery(route.query.category_id));
const subcategoryId = ref(categoryId.value ? readScalarQuery(route.query.subcategory_id) : '');
const subgenreIds = ref(
  categoryId.value ? parseSubgenreIdsQuery(route.query, subcategoryId.value) : []
);
const rank = ref(readScalarQuery(route.query.rank));
const sort = ref(ALLOWED_SORTS.has(initSort) ? initSort : 'top_rated');
const minScore = ref(parseScoreQuery(route.query.min_score));
const maxScore = ref(parseScoreQuery(route.query.max_score));
const period = ref(ALLOWED_PERIODS.has(initPeriod) ? initPeriod : 'all');
const hasReviewsOnly = ref(initHasReviews === 'true' || initHasReviews === '1');
const itemKind = ref(ALLOWED_ITEM_KINDS.has(initKind) ? initKind : '');
const rubricPreset = ref(ALLOWED_PRESETS.has(initPreset) ? initPreset : '');
const creatorId = ref(readScalarQuery(route.query.creator_id));
const selectedCreator = ref(null);
const loadingCreator = ref(false);
const creatorQuery = ref('');
const yearFrom = ref(parseYearQuery(route.query.year_from));
const yearTo = ref(parseYearQuery(route.query.year_to));
const topLevelOnly = ref(initIncludeChildren === 'false' || initIncludeChildren === '0');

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
let searchSeq = 0;
let creatorResolveSeq = 0;
let skipWatchers = false;

const rankTiers = computed(() => getRankTiers());

const selectedCreatorDisplayName = computed(() => {
  if (selectedCreator.value?.name) return selectedCreator.value.name;
  if (loadingCreator.value) return t('search.creatorLoading');
  return creatorId.value ? `#${creatorId.value.slice(0, 8)}` : '';
});

function creatorKindLabel(rawKind) {
  const key = String(rawKind || 'creator').toLowerCase();
  const translated = t(`creator.kinds.${key}`);
  return translated.startsWith('creator.kinds.') ? key : translated;
}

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

const availableSubgenres = computed(() => {
  if (!categoryId.value) return [];
  return subcategories.value.filter((sub) => sub?.id && sub.id !== subcategoryId.value);
});

function isSubgenreSelected(id) {
  return subgenreIds.value.includes(id);
}

function toggleSubgenre(id) {
  if (subgenreIds.value.includes(id)) {
    subgenreIds.value = subgenreIds.value.filter((x) => x !== id);
    return;
  }
  if (subgenreIds.value.length >= 10) {
    toast.info(t('catalog.subgenresMaxToast', { max: 10 }));
    return;
  }
  subgenreIds.value = [...subgenreIds.value, id];
}

const hasActiveFilters = computed(
  () =>
    Boolean(
      query.value.trim() ||
        categoryId.value ||
        subcategoryId.value ||
        subgenreIds.value.length > 0 ||
        itemKind.value ||
        rubricPreset.value ||
        creatorId.value ||
        rank.value ||
        sort.value !== 'top_rated' ||
        (minScore.value !== null && minScore.value !== '') ||
        (maxScore.value !== null && maxScore.value !== '') ||
        String(yearFrom.value ?? '').trim() !== '' ||
        String(yearTo.value ?? '').trim() !== '' ||
        period.value !== 'all' ||
        hasReviewsOnly.value ||
        topLevelOnly.value
    )
);

function buildUrlQuery() {
  const next = {};
  if (query.value.trim()) next.q = query.value.trim();
  if (categoryId.value) next.category_id = categoryId.value;
  if (subcategoryId.value) next.subcategory_id = subcategoryId.value;
  if (subgenreIds.value.length > 0) next.subgenre_ids = subgenreIds.value.join(',');
  if (itemKind.value) next.item_kind = itemKind.value;
  if (rubricPreset.value) next.rubric_preset = rubricPreset.value;
  if (creatorId.value) next.creator_id = creatorId.value;
  if (rank.value) next.rank = rank.value;
  if (sort.value && sort.value !== 'top_rated') next.sort = sort.value;
  if (minScore.value !== null && minScore.value !== '' && !Number.isNaN(Number(minScore.value))) {
    next.min_score = String(Number(minScore.value));
  }
  if (maxScore.value !== null && maxScore.value !== '' && !Number.isNaN(Number(maxScore.value))) {
    next.max_score = String(Number(maxScore.value));
  }
  const validYearFrom = parseValidYear(yearFrom.value);
  const validYearTo = parseValidYear(yearTo.value);
  if (validYearFrom !== null) next.year_from = String(validYearFrom);
  if (validYearTo !== null) next.year_to = String(validYearTo);
  if (period.value && period.value !== 'all') next.period = period.value;
  if (hasReviewsOnly.value) next.has_reviews = 'true';
  if (topLevelOnly.value) next.include_children = 'false';
  return next;
}

function normalizeQueryString(qObj) {
  const entries = Object.keys(qObj || {})
    .sort()
    .map((key) => [key, readScalarQuery(qObj[key])])
    .filter(([, val]) => val !== '');
  return JSON.stringify(entries);
}

let lastSyncedQueryKey = normalizeQueryString(buildUrlQuery());

function syncUrlQuery() {
  const nextQuery = buildUrlQuery();
  const nextKey = normalizeQueryString(nextQuery);
  lastSyncedQueryKey = nextKey;
  if (normalizeQueryString(route.query) === nextKey) return;
  router.replace({ query: nextQuery });
}

async function resolveCreatorById(id) {
  const cleanId = String(id || '').trim();
  const seq = ++creatorResolveSeq;
  if (!cleanId) {
    selectedCreator.value = null;
    loadingCreator.value = false;
    return;
  }
  if (selectedCreator.value?.id === cleanId) {
    loadingCreator.value = false;
    return;
  }
  loadingCreator.value = true;
  try {
    const { data } = await api.get(`/creators/${safePathSegment(cleanId)}`);
    if (seq !== creatorResolveSeq) return;
    if (data?.id) {
      selectedCreator.value = {
        id: data.id,
        name: data.name,
        kind: data.kind || '',
      };
    }
  } catch {
    if (seq === creatorResolveSeq) {
      selectedCreator.value = null;
    }
  } finally {
    if (seq === creatorResolveSeq) {
      loadingCreator.value = false;
    }
  }
}

function onCreatorSelect(creator) {
  if (!creator?.id) return;
  creatorResolveSeq += 1;
  loadingCreator.value = false;
  selectedCreator.value = {
    id: creator.id,
    name: creator.name,
    kind: creator.kind || '',
  };
  creatorId.value = creator.id;
  creatorQuery.value = '';
}

function clearCreatorFilter() {
  creatorResolveSeq += 1;
  loadingCreator.value = false;
  creatorId.value = '';
  selectedCreator.value = null;
  creatorQuery.value = '';
}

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
  const seq = ++searchSeq;
  if (reset) {
    if (debounceTimer) {
      clearTimeout(debounceTimer);
      debounceTimer = null;
    }
    offset.value = 0;
    loading.value = true;
    syncUrlQuery();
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
    if (subgenreIds.value.length > 0) params.subgenre_ids = subgenreIds.value.join(',');
    if (itemKind.value) params.item_kind = itemKind.value;
    if (rubricPreset.value) params.rubric_preset = rubricPreset.value;
    if (creatorId.value) params.creator_id = creatorId.value;
    if (rank.value) params.rank = rank.value;
    if (minScore.value !== null && minScore.value !== '' && !Number.isNaN(Number(minScore.value))) {
      params.min_score = Number(minScore.value);
    }
    if (maxScore.value !== null && maxScore.value !== '' && !Number.isNaN(Number(maxScore.value))) {
      params.max_score = Number(maxScore.value);
    }
    const validYearFrom = parseValidYear(yearFrom.value);
    const validYearTo = parseValidYear(yearTo.value);
    if (validYearFrom !== null) params.year_from = validYearFrom;
    if (validYearTo !== null) params.year_to = validYearTo;
    if (period.value && period.value !== 'all') params.period = period.value;
    if (hasReviewsOnly.value) params.has_reviews = true;
    if (topLevelOnly.value) params.include_children = false;

    const { data } = await api.get('/items/search', { params });
    if (seq !== searchSeq) return;
    const nextItems = Array.isArray(data?.items) ? data.items : [];
    total.value = Number(data?.total ?? nextItems.length);
    items.value = reset ? nextItems : [...items.value, ...nextItems];
  } catch (err) {
    if (seq === searchSeq) {
      errorMsg.value = extractApiError(err, t('errors.searchFailed'));
    }
  } finally {
    if (seq === searchSeq) {
      loading.value = false;
      loadingMore.value = false;
    }
  }
}

function loadMore() {
  offset.value += limit;
  runSearch(false);
}

async function clearFilters() {
  if (debounceTimer) {
    clearTimeout(debounceTimer);
    debounceTimer = null;
  }
  skipWatchers = true;
  query.value = '';
  categoryId.value = '';
  subcategoryId.value = '';
  subgenreIds.value = [];
  subcategories.value = [];
  itemKind.value = '';
  rubricPreset.value = '';
  clearCreatorFilter();
  rank.value = '';
  sort.value = 'top_rated';
  minScore.value = null;
  maxScore.value = null;
  yearFrom.value = '';
  yearTo.value = '';
  period.value = 'all';
  hasReviewsOnly.value = false;
  topLevelOnly.value = false;
  await nextTick();
  skipWatchers = false;
  runSearch(true);
}

watch([query, minScore, maxScore, yearFrom, yearTo], () => {
  if (skipWatchers) return;
  if (debounceTimer) clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {
    runSearch(true);
  }, 300);
});

watch(categoryId, (nextCat) => {
  if (skipWatchers) return;
  subcategoryId.value = '';
  subgenreIds.value = [];
  fetchSubcategories(nextCat);
  runSearch(true);
});

watch(subcategoryId, (nextSub) => {
  if (skipWatchers) return;
  if (nextSub && subgenreIds.value.includes(nextSub)) {
    skipWatchers = true;
    subgenreIds.value = subgenreIds.value.filter((id) => id !== nextSub);
    nextTick(() => {
      skipWatchers = false;
    });
  }
  runSearch(true);
});

watch([subgenreIds, itemKind, rubricPreset, creatorId, rank, sort, period, hasReviewsOnly, topLevelOnly], () => {
  if (skipWatchers) return;
  runSearch(true);
});

watch(
  () => route.query,
  async (newQuery) => {
    const incomingKey = normalizeQueryString(newQuery);
    if (incomingKey === lastSyncedQueryKey) return;
    lastSyncedQueryKey = incomingKey;

    if (debounceTimer) {
      clearTimeout(debounceTimer);
      debounceTimer = null;
    }

    skipWatchers = true;
    const nextSort = readScalarQuery(newQuery.sort);
    const nextPeriod = readScalarQuery(newQuery.period);
    const nextKind = readScalarQuery(newQuery.item_kind);
    const nextPreset = readScalarQuery(newQuery.rubric_preset);
    const nextIncludeChildren = readScalarQuery(newQuery.include_children).toLowerCase();
    const nextHasReviews = readScalarQuery(newQuery.has_reviews).toLowerCase();
    const nextCat = readScalarQuery(newQuery.category_id);
    const nextSub = nextCat ? readScalarQuery(newQuery.subcategory_id) : '';
    const nextSubgenreIds = nextCat ? parseSubgenreIdsQuery(newQuery, nextSub) : [];
    const nextCreatorId = readScalarQuery(newQuery.creator_id);

    query.value = readScalarQuery(newQuery.q);
    categoryId.value = nextCat;
    subcategoryId.value = nextSub;
    subgenreIds.value = nextSubgenreIds;
    itemKind.value = ALLOWED_ITEM_KINDS.has(nextKind) ? nextKind : '';
    rubricPreset.value = ALLOWED_PRESETS.has(nextPreset) ? nextPreset : '';
    creatorId.value = nextCreatorId;
    if (!nextCreatorId) {
      selectedCreator.value = null;
      creatorQuery.value = '';
    }
    rank.value = readScalarQuery(newQuery.rank);
    sort.value = ALLOWED_SORTS.has(nextSort) ? nextSort : 'top_rated';
    minScore.value = parseScoreQuery(newQuery.min_score);
    maxScore.value = parseScoreQuery(newQuery.max_score);
    yearFrom.value = parseYearQuery(newQuery.year_from);
    yearTo.value = parseYearQuery(newQuery.year_to);
    period.value = ALLOWED_PERIODS.has(nextPeriod) ? nextPeriod : 'all';
    hasReviewsOnly.value = nextHasReviews === 'true' || nextHasReviews === '1';
    topLevelOnly.value = nextIncludeChildren === 'false' || nextIncludeChildren === '0';

    await nextTick();
    skipWatchers = false;

    if (nextCat) {
      fetchSubcategories(nextCat);
    } else {
      subcategories.value = [];
    }
    if (nextCreatorId) {
      resolveCreatorById(nextCreatorId);
    }
    runSearch(true);
  }
);

onMounted(() => {
  fetchCategories();
  if (categoryId.value) {
    fetchSubcategories(categoryId.value);
  }
  if (creatorId.value) {
    resolveCreatorById(creatorId.value);
  }
  runSearch(true);
});

onUnmounted(() => {
  if (debounceTimer) {
    clearTimeout(debounceTimer);
    debounceTimer = null;
  }
});
</script>
