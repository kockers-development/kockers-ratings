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
      <router-link :to="`/categories/${categoryId}`" class="max-w-full [overflow-wrap:anywhere] hover:text-[var(--kr-crimson)] hover:underline">
        {{ subcategory?.category?.name ? translateSeededName(subcategory.category.name) : t('catalog.categoryFallback') }}
      </router-link>
      <span>/</span>
      <span class="max-w-full rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-2.5 py-0.5 text-[var(--tier-ink)] [overflow-wrap:anywhere]">
        {{ subcategory?.name ? translateSeededName(subcategory.name) : t('common.loading') }}
      </span>
    </nav>

    <!-- Header -->
    <div class="relative mt-5 overflow-hidden rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[5px_5px_0px_var(--kr-shadow)] sm:p-8">
      <ShaderStreetCanvas
        :intensity="0.72"
        :speed="0.38"
        class="z-0"
      />
      <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
      <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />
      <div class="relative z-10 flex flex-wrap items-end justify-between gap-4">
        <div class="min-w-0 max-w-full">
          <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
            {{ t('catalog.catalogBadge') }}
          </span>
          <KineticText
            :text="subcategory?.name ? translateSeededName(subcategory.name) : t('catalog.itemsFallback')"
            tag="h1"
            mode="rise"
            class="mt-3 font-display text-3xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl"
          />
          <p class="mt-1.5 font-mono text-xs font-bold uppercase tabular-nums text-[var(--tier-muted)]">
            {{ tp('catalog.itemsListed', items.length) }}
          </p>
        </div>

        <MagneticWrap v-if="authStore.isAuth.value">
          <router-link
            :to="`/categories/${categoryId}/${subcategoryId}/create`"
            class="btn-street bg-[var(--tier-accent)] px-6 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
          >
            <Plus class="h-4 w-4" />
            <span>{{ t('catalog.addItem') }}</span>
          </router-link>
        </MagneticWrap>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="mt-10 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4">
      <SkeletonCard v-for="n in 8" :key="n" />
    </div>

    <!-- Error -->
    <div v-else-if="errorMsg" class="card-poster mt-10 bg-[var(--kr-danger-bg)] p-8 text-center">
      <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">{{ t('catalog.failedItems') }}</p>
      <p class="mt-2 max-w-full text-sm text-[var(--tier-muted)] [overflow-wrap:anywhere]">{{ errorMsg }}</p>
      <button
        type="button"
        class="btn-street mt-4 bg-[var(--kr-surface)] px-5 py-2 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
        @click="fetchItems"
      >
        {{ t('common.retry') }}
      </button>
    </div>

    <!-- Items Grid -->
    <div v-else-if="items.length > 0" class="mt-10 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4">
      <ItemCard
        v-for="item in items"
        :key="item.id"
        :item="item"
        :category-id="categoryId"
      />
    </div>

    <!-- Empty -->
    <div v-else class="card-poster bg-halftone mt-8 flex flex-col items-center gap-3 p-12 text-center">
      <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">{{ t('catalog.nothingHereTitle') }}</h2>
      <p class="w-full max-w-md text-sm text-[var(--tier-muted)] [overflow-wrap:anywhere]">
        {{ t('catalog.nothingHereDesc', { name: subcategory?.name ? translateSeededName(subcategory.name) : t('catalog.thisSubcategory') }) }}
      </p>
      <router-link
        v-if="authStore.isAuth.value"
        :to="`/categories/${categoryId}/${subcategoryId}/create`"
        class="btn-street mt-2 bg-[var(--tier-accent)] px-5 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
      >
        {{ t('catalog.addFirstItem') }}
      </router-link>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { Plus } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { t, tp, translateSeededName } from '@/i18n';
import ItemCard from '@/components/ItemCard.vue';
import SkeletonCard from '@/components/SkeletonCard.vue';
import KineticText from '@/components/fx/KineticText.vue';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ShaderStreetCanvas from '@/components/fx/ShaderStreetCanvas.vue';

const route = useRoute();
const categoryId = computed(() => String(route.params.category_id));
const subcategoryId = computed(() => String(route.params.subcategory_id));

const subcategory = ref(null);
const items = ref([]);
const loading = ref(true);
const errorMsg = ref('');

async function fetchItems() {
  loading.value = true;
  errorMsg.value = '';
  try {
    const [subRes, itemsRes] = await Promise.all([
      api.get(`/subcategories/${subcategoryId.value}`),
      api.get(`/subcategories/${subcategoryId.value}/items`),
    ]);
    subcategory.value = subRes.data;
    const rawItems = Array.isArray(itemsRes.data) ? itemsRes.data : [];
    items.value = rawItems.map((it) => ({
      ...it,
      subcategory: it.subcategory || subRes.data,
    }));
  } catch (err) {
    errorMsg.value = extractApiError(err, t('errors.loadItems'));
  } finally {
    loading.value = false;
  }
}

watch(subcategoryId, fetchItems);
onMounted(fetchItems);
</script>
