<template>
  <section class="mx-auto max-w-7xl px-5 py-12 sm:px-8 sm:py-16 lg:px-10">
    <!-- Breadcrumbs -->
    <nav
      class="flex flex-wrap items-center gap-2 font-mono text-xs font-bold uppercase text-[var(--tier-muted)]"
      :aria-label="t('nav.breadcrumb')"
    >
      <router-link to="/" class="hover:text-[var(--kr-crimson)] hover:underline">{{ t('nav.home') }}</router-link>
      <span>/</span>
      <router-link to="/categories" class="hover:text-[var(--kr-crimson)] hover:underline">{{ t('nav.catalog') }}</router-link>
      <span>/</span>
      <span class="max-w-full rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-2.5 py-0.5 text-[var(--tier-ink)] [overflow-wrap:anywhere]">
        {{ creator?.name || t('common.loading') }}
      </span>
    </nav>

    <!-- Loading -->
    <template v-if="loading">
      <div class="mt-5 h-44 animate-pulse rounded-[24px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)]" />
      <div class="mt-10 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4">
        <SkeletonCard v-for="n in 8" :key="n" />
      </div>
    </template>

    <!-- Error -->
    <div v-else-if="errorMsg" class="card-poster mt-8 bg-[var(--kr-danger-bg)] p-10 text-center">
      <p class="font-display text-2xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
        {{ errorMsg }}
      </p>
      <div class="mt-5 flex flex-wrap justify-center gap-3">
        <button
          type="button"
          class="btn-street bg-[var(--kr-surface)] px-5 py-2.5 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
          @click="fetchCreator"
        >
          {{ t('common.retry') }}
        </button>
        <router-link
          to="/categories"
          class="btn-street bg-[var(--tier-accent)] px-5 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
        >
          {{ t('creator.backCatalog') }}
        </router-link>
      </div>
    </div>

    <template v-else-if="creator">
      <!-- Premium Street Editorial Header -->
      <div class="relative mt-5 overflow-hidden rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[5px_5px_0px_var(--kr-shadow)] sm:p-8">
        <ShaderStreetCanvas
          :intensity="0.68"
          :speed="0.35"
          class="z-0"
        />
        <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
        <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />

        <div class="relative z-10 flex flex-wrap items-end justify-between gap-4">
          <div class="min-w-0 max-w-full">
            <div class="flex flex-wrap items-center gap-2">
              <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
                <User class="h-3.5 w-3.5 shrink-0" />
                <span>{{ roleLabel }}</span>
              </span>

              <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-0.5 font-mono text-xs font-bold uppercase tabular-nums text-[var(--tier-ink)]">
                {{ tp('common.items', creator.items_count ?? items.length) }}
              </span>
            </div>

            <div class="mt-3 inline-flex max-w-full flex-col items-start">
              <KineticText
                :text="creator.name"
                tag="h1"
                mode="rise"
                class="max-w-full font-display text-3xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl"
              />
              <GraffitiArt
                kind="underline"
                color="var(--tier-accent)"
                class="mt-1.5 h-3.5 w-full max-w-[240px]"
              />
            </div>
          </div>
        </div>
      </div>

      <!-- Toolbar when multiple items -->
      <div
        v-if="items.length > 1"
        class="card-poster mt-8 flex flex-col gap-3 rounded-[24px] p-4 sm:flex-row sm:items-center sm:p-5"
      >
        <div class="relative min-w-0 flex-1">
          <Search class="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--tier-muted)]" />
          <input
            v-model="filterQuery"
            type="text"
            :placeholder="t('catalog.searchItemsPlaceholder')"
            :aria-label="t('catalog.searchItemsPlaceholder')"
            class="input-street pl-11 pr-10"
          />
          <button
            v-if="filterQuery"
            type="button"
            class="absolute right-3 top-1/2 flex h-7 w-7 -translate-y-1/2 cursor-pointer items-center justify-center rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
            :aria-label="t('itemPicker.clearSearch')"
            @click="filterQuery = ''"
          >
            <X class="h-3.5 w-3.5" />
          </button>
        </div>

        <div class="flex flex-wrap items-center gap-2.5 sm:shrink-0">
          <div class="w-52 max-w-full">
            <StreetSelect
              v-model="sortMode"
              :options="sortOptions"
              size="sm"
              :aria-label="t('search.sortLabel')"
            />
          </div>
          <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3.5 py-2 font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
            {{ filteredItems.length }} / {{ items.length }}
          </span>
        </div>
      </div>

      <!-- Items Grid -->
      <div
        v-if="filteredItems.length > 0"
        class="mt-8 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4"
      >
        <ItemCard
          v-for="item in filteredItems"
          :key="item.id"
          :item="item"
        />
      </div>

      <!-- Filtered Empty -->
      <div
        v-else-if="items.length > 0"
        class="card-poster bg-halftone mt-8 flex flex-col items-center gap-2 p-10 text-center"
      >
        <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">{{ t('common.noMatches') }}</p>
        <button
          type="button"
          class="btn-street mt-2 bg-[var(--tier-accent)] px-5 py-2 text-xs text-[var(--tier-contrast-ink)]"
          @click="filterQuery = ''"
        >
          {{ t('search.resetFilters') }}
        </button>
      </div>

      <!-- Empty -->
      <div v-else class="card-poster bg-halftone mt-8 p-12 text-center">
        <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
          {{ t('creator.emptyTitle') }}
        </h2>
        <p class="mt-2 text-sm text-[var(--tier-muted)]">
          {{ t('creator.emptyDesc') }}
        </p>
      </div>
    </template>
  </section>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { Search, User, X } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { t, tp } from '@/i18n';
import { isValidEntityId, safePathSegment } from '@/utils/urlSafety';
import ItemCard from '@/components/ItemCard.vue';
import SkeletonCard from '@/components/SkeletonCard.vue';
import StreetSelect from '@/components/StreetSelect.vue';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import KineticText from '@/components/fx/KineticText.vue';
import ShaderStreetCanvas from '@/components/fx/ShaderStreetCanvas.vue';

const route = useRoute();
const creatorId = computed(() => String(route.params.creator_id ?? '').trim());

const creator = ref(null);
const loading = ref(true);
const errorMsg = ref('');
const filterQuery = ref('');
const sortMode = ref('top_rated');

const items = computed(() => (Array.isArray(creator.value?.items) ? creator.value.items : []));

const roleLabel = computed(() => {
  const kind = String(creator.value?.kind || '').toLowerCase();
  if (kind && !t(`creator.kinds.${kind}`).startsWith('creator.kinds.')) {
    return t(`creator.kinds.${kind}`);
  }
  return t('creator.badge');
});

const sortOptions = computed(() => [
  { value: 'top_rated', label: t('search.sortTopRated') },
  { value: 'most_rated', label: t('search.sortMostRated') },
  { value: 'year_desc', label: t('creator.sortYearDesc') },
  { value: 'alpha', label: t('catalog.sortAlpha') },
]);

const filteredItems = computed(() => {
  const q = filterQuery.value.trim().toLowerCase();
  const base = q
    ? items.value.filter((it) => String(it.title || '').toLowerCase().includes(q))
    : [...items.value];

  if (sortMode.value === 'alpha') {
    return base.sort((a, b) => String(a.title || '').localeCompare(String(b.title || '')));
  }
  if (sortMode.value === 'most_rated') {
    return base.sort((a, b) => Number(b.ratings_count || 0) - Number(a.ratings_count || 0));
  }
  if (sortMode.value === 'year_desc') {
    return base.sort((a, b) => Number(b.release_year || 0) - Number(a.release_year || 0));
  }
  return base.sort((a, b) => Number(b.avg_result || 0) - Number(a.avg_result || 0));
});

async function fetchCreator() {
  loading.value = true;
  errorMsg.value = '';
  filterQuery.value = '';
  const id = creatorId.value;
  if (!isValidEntityId(id)) {
    errorMsg.value = t('creator.notFound');
    creator.value = null;
    loading.value = false;
    return;
  }
  try {
    const { data } = await api.get(`/creators/${safePathSegment(id)}`);
    creator.value = data;
  } catch (err) {
    creator.value = null;
    errorMsg.value = extractApiError(err, t('creator.notFound'));
  } finally {
    loading.value = false;
  }
}

watch(creatorId, fetchCreator);
onMounted(fetchCreator);
</script>
