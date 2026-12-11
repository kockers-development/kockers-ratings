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
    <!-- Directory Header -->
    <div class="relative overflow-hidden rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[5px_5px_0px_var(--kr-shadow)] sm:p-8">
      <ShaderStreetCanvas
        :intensity="0.72"
        :speed="0.38"
        class="z-0"
      />
      <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
      <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />
      <div class="relative z-10 flex flex-wrap items-end justify-between gap-5">
        <div>
          <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
            {{ t('catalog.directoryBadge') }}
          </span>
          <KineticText
            :text="t('catalog.categoriesTitle')"
            tag="h1"
            mode="rise"
            class="mt-3 font-display text-3xl font-extrabold text-[var(--tier-ink)] sm:text-5xl"
          />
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

    <!-- Category Cards Grid -->
    <div v-else-if="categories.length > 0" class="mt-10 grid gap-7 sm:grid-cols-2 lg:grid-cols-3">
      <ScrollReveal
        v-for="(cat, idx) in categories"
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
              class="street-tape pointer-events-none absolute -top-2.5 left-8 z-20 h-5 w-16 -rotate-2 rounded-full"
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

    <!-- Empty State -->
    <div v-else class="card-poster bg-halftone mt-8 p-12 text-center">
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
    </div>
  </section>
</template>

<script setup>
import { defineAsyncComponent, onMounted, ref } from 'vue';
import { ArrowUpRight, FolderOpen, Plus } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { t, tp, translateSeededName } from '@/i18n';
import { usePerformanceTier } from '@/composables/usePerformanceTier';
import KineticText from '@/components/fx/KineticText.vue';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';
import ShaderStreetCanvas from '@/components/fx/ShaderStreetCanvas.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';

const ChromeStage3D = defineAsyncComponent(() => import('@/components/fx/ChromeStage3D.vue'));
const { canUseWebGL } = usePerformanceTier();

const categories = ref([]);
const loading = ref(true);
const errorMsg = ref('');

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
