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
      <router-link :to="`/categories/${safePathSegment(categoryId)}`" class="max-w-full [overflow-wrap:anywhere] hover:text-[var(--kr-crimson)] hover:underline">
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
          <div class="flex flex-wrap items-center gap-2">
            <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
              {{ t('catalog.catalogBadge') }}
            </span>
          </div>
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

        <div v-if="authStore.isAuth.value" class="flex flex-wrap items-center gap-2.5">
          <button
            v-if="canEditSubcategory"
            type="button"
            class="btn-street bg-[var(--kr-surface)] px-4 py-3 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
            @click="editModalOpen = true"
          >
            <Pencil class="h-4 w-4 shrink-0" />
            <span>{{ isDirectEdit ? t('editEntity.editBtn') : t('editEntity.requestEditBtn') }}</span>
          </button>

          <MagneticWrap>
            <router-link
              :to="`/categories/${safePathSegment(categoryId)}/${safePathSegment(subcategoryId)}/create`"
              class="btn-street bg-[var(--tier-accent)] px-6 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
            >
              <Plus class="h-4 w-4" />
              <span>{{ t('catalog.addItem') }}</span>
            </router-link>
          </MagneticWrap>
        </div>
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

    <!-- Search, Rank Filter & Sort Toolbar -->
    <div
      v-if="!loading && !errorMsg && items.length > 0"
      class="card-poster mt-8 flex flex-col gap-3 rounded-[24px] p-4 lg:flex-row lg:items-center lg:p-5"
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

      <div class="flex flex-wrap items-center gap-2.5 lg:shrink-0">
        <div v-if="hasContainers" class="w-48 max-w-full">
          <StreetSelect
            v-model="kindFilter"
            :options="kindOptions"
            size="sm"
            :aria-label="t('catalog.kindFilterAria')"
          />
        </div>
        <div class="w-44 max-w-full">
          <StreetSelect
            v-model="rankFilter"
            :options="rankOptions"
            size="sm"
            :aria-label="t('search.rankFilter')"
          />
        </div>
        <div class="w-48 max-w-full">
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
    <div v-if="!loading && !errorMsg && filteredItems.length > 0" class="mt-8 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4">
      <ItemCard
        v-for="item in filteredItems"
        :key="item.id"
        :item="item"
        :category-id="categoryId"
      />
    </div>

    <!-- Filtered Empty -->
    <div
      v-else-if="!loading && !errorMsg && items.length > 0 && filteredItems.length === 0"
      class="card-poster bg-halftone mt-8 flex flex-col items-center gap-2 p-10 text-center"
    >
      <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">{{ t('common.noMatches') }}</p>
      <button
        type="button"
        class="btn-street mt-2 bg-[var(--tier-accent)] px-5 py-2 text-xs text-[var(--tier-contrast-ink)]"
        @click="resetLocalFilters"
      >
        {{ t('search.resetFilters') }}
      </button>
    </div>

    <!-- Empty -->
    <div v-else-if="!loading && !errorMsg" class="card-poster bg-halftone mt-8 flex flex-col items-center gap-3 p-12 text-center">
      <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">{{ t('catalog.nothingHereTitle') }}</h2>
      <p class="w-full max-w-md text-sm text-[var(--tier-muted)] [overflow-wrap:anywhere]">
        {{ t('catalog.nothingHereDesc', { name: subcategory?.name ? translateSeededName(subcategory.name) : t('catalog.thisSubcategory') }) }}
      </p>
      <router-link
        v-if="authStore.isAuth.value"
        :to="`/categories/${safePathSegment(categoryId)}/${safePathSegment(subcategoryId)}/create`"
        class="btn-street mt-2 bg-[var(--tier-accent)] px-5 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
      >
        {{ t('catalog.addFirstItem') }}
      </router-link>
    </div>

    <EditEntityModal
      v-if="subcategory"
      :open="editModalOpen"
      entity-type="subcategory"
      :entity="subcategory"
      :is-direct-edit="isDirectEdit"
      @close="editModalOpen = false"
      @updated="onSubcategoryUpdated"
    />
  </section>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { Pencil, Plus, Search, X } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { t, tp, translateSeededName } from '@/i18n';
import { getRankTiers } from '@/utils/ranking';
import { safePathSegment } from '@/utils/urlSafety';
import EditEntityModal from '@/components/EditEntityModal.vue';
import ItemCard from '@/components/ItemCard.vue';
import SkeletonCard from '@/components/SkeletonCard.vue';
import StreetSelect from '@/components/StreetSelect.vue';
import KineticText from '@/components/fx/KineticText.vue';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ShaderStreetCanvas from '@/components/fx/ShaderStreetCanvas.vue';

const route = useRoute();
const categoryId = computed(() => String(route.params.category_id ?? '').trim());
const subcategoryId = computed(() => String(route.params.subcategory_id ?? '').trim());

const subcategory = ref(null);
const items = ref([]);
const loading = ref(true);
const errorMsg = ref('');
const filterQuery = ref('');
const kindFilter = ref('');
const rankFilter = ref('');
const sortMode = ref('top_rated');
const editModalOpen = ref(false);

const isDirectEdit = computed(() => authStore.isAdminOrMod.value);
const canEditSubcategory = computed(
  () =>
    authStore.isAuthenticated.value &&
    Boolean(subcategory.value) &&
    (isDirectEdit.value ||
      (Boolean(subcategory.value?.created_by) && subcategory.value.created_by === authStore.user.value?.id))
);

function onSubcategoryUpdated(updated) {
  if (subcategory.value && updated?.name) {
    subcategory.value.name = updated.name;
  }
}

const sortOptions = computed(() => [
  { value: 'top_rated', label: t('search.sortTopRated') },
  { value: 'most_rated', label: t('search.sortMostRated') },
  { value: 'alpha', label: t('catalog.sortAlpha') },
]);

const hasContainers = computed(() =>
  items.value.some((it) => it.item_kind === 'container')
);

const kindOptions = computed(() => [
  { value: '', label: t('catalog.kindAll') },
  { value: 'container', label: t('catalog.kindContainers') },
  { value: 'item', label: t('catalog.kindSingleItems') },
]);

const rankOptions = computed(() => [
  { value: '', label: t('search.anyTier') },
  ...getRankTiers().map((tier) => ({ value: tier.key, label: tier.label })),
]);

const filteredItems = computed(() => {
  const q = filterQuery.value.trim().toLowerCase();
  const base = items.value.filter((it) => {
    if (q) {
      const titleMatch = String(it.title || '').toLowerCase().includes(q);
      const creatorMatch = String(it.creator?.name || '').toLowerCase().includes(q);
      if (!titleMatch && !creatorMatch) return false;
    }
    if (kindFilter.value && (it.item_kind || 'item') !== kindFilter.value) return false;
    if (rankFilter.value && String(it.icon || '').toLowerCase() !== rankFilter.value) return false;
    return true;
  });
  if (sortMode.value === 'alpha') {
    return [...base].sort((a, b) => String(a.title || '').localeCompare(String(b.title || '')));
  }
  if (sortMode.value === 'most_rated') {
    return [...base].sort((a, b) => Number(b.ratings_count || 0) - Number(a.ratings_count || 0));
  }
  return [...base].sort((a, b) => Number(b.avg_result || 0) - Number(a.avg_result || 0));
});

function resetLocalFilters() {
  filterQuery.value = '';
  kindFilter.value = '';
  rankFilter.value = '';
}

async function fetchItems() {
  loading.value = true;
  errorMsg.value = '';
  try {
    const encodedSubId = safePathSegment(subcategoryId.value);
    const [subRes, itemsRes] = await Promise.all([
      api.get(`/subcategories/${encodedSubId}`),
      api.get(`/subcategories/${encodedSubId}/items`),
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
