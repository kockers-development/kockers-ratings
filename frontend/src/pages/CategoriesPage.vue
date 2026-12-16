<template>
  <section class="mx-auto max-w-7xl px-5 py-12 sm:px-8 sm:py-16 lg:px-10">
    <!-- Directory Header -->
    <div class="relative overflow-hidden rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[5px_5px_0px_var(--kr-shadow)] sm:p-8">
      <ShaderStreetCanvas
        :intensity="0.72"
        :speed="0.38"
        class="z-0"
      />
      <!-- Translucent Stencil Number Watermark -->
      <span
        class="pointer-events-none absolute right-6 top-1/2 z-0 -translate-y-1/2 select-none font-display text-[6.5rem] font-extrabold leading-none tracking-tighter text-[var(--tier-ink)] opacity-[0.06] dark:opacity-[0.09] sm:right-10 sm:text-[9rem]"
        aria-hidden="true"
      >
        #01
      </span>
      <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
      <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />
      <div class="relative z-10 flex flex-wrap items-end justify-between gap-5">
        <div class="min-w-0">
          <div class="flex flex-wrap items-center gap-2">
            <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
              {{ t('catalog.directoryBadge') }}
            </span>
          </div>
          <div class="mt-3 inline-flex max-w-full flex-col items-start">
            <KineticText
              :text="t('catalog.categoriesTitle')"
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
          <p class="mt-2.5 max-w-xl text-sm font-medium leading-relaxed text-[var(--tier-muted)] sm:text-base">
            {{ t('catalog.categoriesSubtitle') }}
          </p>
        </div>

        <MagneticWrap v-if="authStore.isAuth.value">
          <router-link
            to="/categories/create"
            class="btn-street bg-[var(--tier-accent)] px-6 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
          >
            <Plus class="h-4 w-4" />
            <span>{{ t('catalog.newCategory') }}</span>
          </router-link>
        </MagneticWrap>
      </div>
    </div>

    <!-- Loading Skeletons -->
    <div v-if="loading" class="mt-10 grid gap-7 sm:grid-cols-2 lg:grid-cols-3">
      <div
        v-for="n in 6"
        :key="n"
        class="h-44 animate-pulse rounded-[24px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)]"
      />
    </div>

    <!-- Error State -->
    <div v-else-if="errorMsg" class="card-poster mt-10 bg-[var(--kr-danger-bg)] p-10 text-center">
      <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
        {{ t('catalog.failedCategories') }}
      </p>
      <p class="mt-2 text-sm text-[var(--tier-muted)] [overflow-wrap:anywhere]">{{ errorMsg }}</p>
      <button
        type="button"
        class="btn-street mt-5 bg-[var(--kr-surface)] px-6 py-2.5 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
        @click="fetchCategories"
      >
        {{ t('common.retry') }}
      </button>
    </div>

    <!-- Search & Sort Toolbar (scales cleanly to 100+ categories) -->
    <div
      v-if="!loading && !errorMsg && categories.length > 0"
      class="card-poster mt-8 flex flex-col gap-3 rounded-[24px] p-4 sm:flex-row sm:items-center sm:p-5"
    >
      <div class="relative min-w-0 flex-1">
        <Search class="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--tier-muted)]" />
        <input
          v-model="filterQuery"
          type="text"
          :placeholder="t('catalog.searchCategoriesPlaceholder')"
          :aria-label="t('catalog.searchCategoriesPlaceholder')"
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
        <div class="w-48 max-w-full">
          <StreetSelect
            v-model="sortMode"
            :options="sortOptions"
            size="sm"
            :aria-label="t('search.sortLabel')"
          />
        </div>
        <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3.5 py-2 font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
          {{ filteredCategories.length }} / {{ categories.length }}
        </span>
      </div>
    </div>

    <!-- Category Cards Grid -->
    <div v-if="!loading && !errorMsg && filteredCategories.length > 0" class="mt-8 grid gap-7 sm:grid-cols-2 lg:grid-cols-3">
      <ScrollReveal
        v-for="(cat, idx) in filteredCategories"
        :key="cat.id"
        :y="20"
        :delay="Math.min(idx * 0.04, 0.24)"
        class="min-w-0"
      >
        <SpotlightCard
          clip-class="rounded-[24px]"
          class="card-poster group relative flex h-full min-w-0 overflow-visible"
        >
          <router-link
            :to="`/categories/${cat.id}`"
            class="relative z-10 flex min-w-0 flex-1 flex-row"
          >
            <div
              class="street-tape pointer-events-none absolute -top-2.5 left-8 z-20 h-5 w-16 -rotate-2"
              aria-hidden="true"
            />

            <div class="relative flex min-w-0 flex-1 flex-row overflow-hidden rounded-[22px]">
              <!-- Left Card Body -->
              <div class="flex min-w-0 flex-1 flex-col justify-between p-6 sm:p-7">
                <div class="flex items-start justify-between gap-3">
                  <span
                    class="inline-flex h-11 w-11 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] font-mono text-sm font-bold text-[var(--tier-ink)] shadow-[2px_2px_0px_var(--kr-shadow)] transition-colors group-hover:bg-[var(--tier-accent)] group-hover:text-[var(--tier-contrast-ink)]"
                  >
                    {{ String(idx + 1).padStart(2, '0') }}
                  </span>

                  <span class="flex h-9 w-9 items-center justify-center rounded-full border-2 border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] transition-all group-hover:border-[var(--kr-outline)] group-hover:bg-[var(--tier-accent)] group-hover:text-[var(--tier-contrast-ink)]">
                    <ArrowUpRight class="h-4 w-4 transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
                  </span>
                </div>

                <div class="mt-7 min-w-0">
                  <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)] transition-colors [overflow-wrap:anywhere] group-hover:text-[var(--kr-crimson)]">
                    {{ translateSeededName(cat.name) }}
                  </h2>
                  <div class="mt-4 flex flex-wrap gap-2">
                    <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-1 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)]">
                      {{ tp('common.subcategories', cat.subcategories_count ?? 0) }}
                    </span>
                    <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-3 py-1 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)]">
                      {{ tp('common.items', cat.items_count ?? 0) }}
                    </span>
                  </div>
                </div>
              </div>

              <!-- Hairline Divider (separate from rounded container) -->
              <div
                class="w-[2px] shrink-0 bg-[var(--kr-outline)]"
                aria-hidden="true"
              />

              <!-- Right Neutral Spine -->
              <div
                class="relative flex w-8 shrink-0 flex-col items-center justify-between overflow-hidden bg-[var(--kr-surface-soft)] py-4 text-[var(--tier-muted)] transition-colors duration-200 select-none group-hover:bg-[var(--tier-accent)] group-hover:text-[var(--tier-contrast-ink)]"
                aria-hidden="true"
              >
                <span class="font-display text-[11px] font-extrabold leading-none">K</span>
                <span class="writing-vertical font-mono text-[9px] font-bold uppercase tracking-[0.2em]">
                  {{ t('catalog.catSpinePrefix') }} {{ String(idx + 1).padStart(2, '0') }}
                </span>
              </div>
            </div>
          </router-link>
        </SpotlightCard>
      </ScrollReveal>
    </div>

    <!-- Filtered Empty State -->
    <div
      v-else-if="!loading && !errorMsg && categories.length > 0 && filteredCategories.length === 0"
      class="card-poster bg-halftone mt-8 flex flex-col items-center gap-2 p-10 text-center"
    >
      <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
        {{ t('common.noMatches') }}
      </p>
      <button
        type="button"
        class="btn-street mt-2 bg-[var(--tier-accent)] px-5 py-2 text-xs text-[var(--tier-contrast-ink)]"
        @click="filterQuery = ''"
      >
        {{ t('search.resetFilters') }}
      </button>
    </div>

    <!-- Empty State -->
    <div v-else-if="!loading && !errorMsg" class="card-poster bg-halftone relative mt-8 flex flex-col items-center p-12 text-center">
      <FolderOpen class="mx-auto h-10 w-10 text-[var(--kr-crimson)]" />
      <h2 class="mt-3 font-display text-2xl font-extrabold text-[var(--tier-ink)]">
        {{ t('catalog.noCategoriesTitle') }}
      </h2>
      <p class="mt-2 text-sm text-[var(--tier-muted)]">{{ t('catalog.noCategoriesDesc') }}</p>
      <router-link
        v-if="authStore.isAuth.value"
        to="/categories/create"
        class="btn-street mt-5 bg-[var(--tier-accent)] px-5 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
      >
        {{ t('catalog.createCategoryBtn') }}
      </router-link>
      <div
        class="pointer-events-none mt-6 max-w-full text-[var(--tier-ink)] opacity-50 sm:absolute sm:bottom-4 sm:right-5 sm:mt-0"
        aria-hidden="true"
      >
        <GraffitiArt kind="stencil-stamp" />
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { ArrowUpRight, FolderOpen, Plus, Search, X } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { t, tp, translateSeededName } from '@/i18n';
import StreetSelect from '@/components/StreetSelect.vue';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import KineticText from '@/components/fx/KineticText.vue';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';
import ShaderStreetCanvas from '@/components/fx/ShaderStreetCanvas.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';

const categories = ref([]);
const loading = ref(true);
const errorMsg = ref('');
const filterQuery = ref('');
const sortMode = ref('items');

const sortOptions = computed(() => [
  { value: 'items', label: t('catalog.sortByItems') },
  { value: 'subcategories', label: t('catalog.sortBySubcategories') },
  { value: 'alpha', label: t('catalog.sortAlpha') },
]);

const filteredCategories = computed(() => {
  const q = filterQuery.value.trim().toLowerCase();
  const base = q
    ? categories.value.filter((cat) => {
        const raw = String(cat.name || '').toLowerCase();
        const localized = String(translateSeededName(cat.name) || '').toLowerCase();
        return raw.includes(q) || localized.includes(q);
      })
    : [...categories.value];

  if (sortMode.value === 'alpha') {
    return base.sort((a, b) =>
      String(translateSeededName(a.name)).localeCompare(String(translateSeededName(b.name)))
    );
  }
  if (sortMode.value === 'subcategories') {
    return base.sort((a, b) => Number(b.subcategories_count || 0) - Number(a.subcategories_count || 0));
  }
  return base.sort((a, b) => Number(b.items_count || 0) - Number(a.items_count || 0));
});

async function fetchCategories() {
  loading.value = true;
  errorMsg.value = '';
  try {
    const { data } = await api.get('/categories');
    categories.value = Array.isArray(data) ? data : [];
  } catch (err) {
    errorMsg.value = extractApiError(err, t('errors.loadCategories'));
  } finally {
    loading.value = false;
  }
}

onMounted(fetchCategories);
</script>
