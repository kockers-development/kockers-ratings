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
        {{ category?.name ? translateSeededName(category.name) : t('common.loading') }}
      </span>
    </nav>

    <!-- Premium Street Editorial Header -->
    <div class="relative mt-5 overflow-hidden rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[5px_5px_0px_var(--kr-shadow)] sm:p-8">
      <div class="bg-halftone pointer-events-none absolute inset-0 opacity-35" aria-hidden="true" />
      <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
      <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />
      <div class="relative z-10 flex flex-wrap items-end justify-between gap-4">
        <div class="min-w-0 max-w-full">
          <div class="flex flex-wrap items-center gap-2">
            <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
              {{ t('catalog.subcategoriesBadge') }}
            </span>
          </div>
          <KineticText
            :text="category?.name ? translateSeededName(category.name) : t('catalog.directoryFallback')"
            tag="h1"
            mode="rise"
            class="mt-3 font-display text-3xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl"
          />
        </div>

        <div v-if="authStore.isAuth.value" class="flex flex-wrap items-center gap-2.5">
          <button
            v-if="canEditCategory"
            type="button"
            class="btn-street bg-[var(--kr-surface)] px-4 py-3 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
            @click="editModalOpen = true"
          >
            <Pencil class="h-4 w-4 shrink-0" />
            <span>{{ isDirectEdit ? t('editEntity.editBtn') : t('editEntity.requestEditBtn') }}</span>
          </button>

          <MagneticWrap>
            <router-link
              :to="`/categories/${safePathSegment(categoryId)}/create`"
              class="btn-street bg-[var(--tier-accent)] px-6 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
            >
              <Plus class="h-4 w-4" />
              <span>{{ t('catalog.newSubcategory') }}</span>
            </router-link>
          </MagneticWrap>
        </div>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
      <div
        v-for="n in 6"
        :key="n"
        class="h-28 animate-pulse rounded-[24px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)]"
      />
    </div>

    <!-- Error -->
    <div v-else-if="errorMsg" class="card-poster mt-10 bg-[var(--kr-danger-bg)] p-8 text-center">
      <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">{{ t('catalog.failedSubcategories') }}</p>
      <p class="mt-2 text-sm text-[var(--tier-muted)] [overflow-wrap:anywhere]">{{ errorMsg }}</p>
      <button
        type="button"
        class="btn-street mt-4 bg-[var(--kr-surface)] px-5 py-2 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
        @click="fetchCategory"
      >
        {{ t('common.retry') }}
      </button>
    </div>

    <!-- Search & Sort Toolbar -->
    <div
      v-if="!loading && !errorMsg && subcategories.length > 0"
      class="card-poster mt-8 flex flex-col gap-3 rounded-[24px] p-4 sm:flex-row sm:items-center sm:p-5"
    >
      <div class="relative min-w-0 flex-1">
        <Search class="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--tier-muted)]" />
        <input
          v-model="filterQuery"
          type="text"
          :placeholder="t('catalog.searchSubcategoriesPlaceholder')"
          :aria-label="t('catalog.searchSubcategoriesPlaceholder')"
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
          {{ filteredSubcategories.length }} / {{ subcategories.length }}
        </span>
      </div>
    </div>

    <!-- Subcategories List -->
    <div v-if="!loading && !errorMsg && filteredSubcategories.length > 0" class="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
      <ScrollReveal
        v-for="(sub, idx) in filteredSubcategories"
        :key="sub.id"
        :y="20"
        :delay="Math.min(idx * 0.04, 0.24)"
        class="min-w-0"
      >
        <SpotlightCard
          clip-class="rounded-[24px]"
          class="card-poster group flex h-full min-w-0"
        >
          <router-link
            :to="`/categories/${safePathSegment(categoryId)}/${safePathSegment(sub.id)}`"
            class="relative z-10 flex min-w-0 flex-1 items-center justify-between gap-4 p-6"
          >
            <div class="min-w-0">
              <span class="font-mono text-[11px] font-bold uppercase text-[var(--tier-muted)]">
                #{{ String(idx + 1).padStart(2, '0') }}
              </span>
              <h2 class="mt-1 truncate font-display text-xl font-extrabold text-[var(--tier-ink)] group-hover:text-[var(--kr-crimson)]">
                {{ translateSeededName(sub.name) }}
              </h2>
              <p class="mt-1.5 font-mono text-xs font-bold uppercase text-[var(--tier-muted)]">
                {{ tp('common.items', sub.items_count ?? 0) }}
              </p>
            </div>

            <div class="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] transition-colors group-hover:bg-[var(--tier-accent)] group-hover:text-[var(--tier-contrast-ink)]">
              <ArrowRight class="h-4 w-4" />
            </div>
          </router-link>
        </SpotlightCard>
      </ScrollReveal>
    </div>

    <!-- Filtered Empty -->
    <div
      v-else-if="!loading && !errorMsg && subcategories.length > 0 && filteredSubcategories.length === 0"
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
    <div v-else-if="!loading && !errorMsg" class="card-poster bg-halftone mt-8 p-12 text-center">
      <Layers class="mx-auto h-10 w-10 text-[var(--kr-crimson)]" />
      <h2 class="mt-3 font-display text-2xl font-extrabold text-[var(--tier-ink)]">
        {{ t('catalog.noSubcategoriesTitle') }}
      </h2>
      <p class="mt-2 text-sm text-[var(--tier-muted)] [overflow-wrap:anywhere]">
        {{ t('catalog.noSubcategoriesDesc', { name: category?.name ? translateSeededName(category.name) : t('catalog.thisCategory') }) }}
      </p>
      <router-link
        v-if="authStore.isAuth.value"
        :to="`/categories/${safePathSegment(categoryId)}/create`"
        class="btn-street mt-5 bg-[var(--tier-accent)] px-5 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
      >
        {{ t('catalog.addSubcategoryBtn') }}
      </router-link>
    </div>

    <EditEntityModal
      v-if="category"
      :open="editModalOpen"
      entity-type="category"
      :entity="category"
      :is-direct-edit="isDirectEdit"
      @close="editModalOpen = false"
      @updated="onCategoryUpdated"
    />
  </section>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { ArrowRight, Layers, Pencil, Plus, Search, X } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { t, tp, translateSeededName } from '@/i18n';
import { safePathSegment } from '@/utils/urlSafety';
import EditEntityModal from '@/components/EditEntityModal.vue';
import StreetSelect from '@/components/StreetSelect.vue';
import KineticText from '@/components/fx/KineticText.vue';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';

const route = useRoute();
const categoryId = computed(() => String(route.params.category_id ?? '').trim());

const category = ref(null);
const loading = ref(true);
const errorMsg = ref('');
const filterQuery = ref('');
const sortMode = ref('items');
const editModalOpen = ref(false);

const isDirectEdit = computed(() => authStore.isAdminOrMod.value);
const canEditCategory = computed(
  () =>
    authStore.isAuthenticated.value &&
    Boolean(category.value) &&
    (isDirectEdit.value ||
      (Boolean(category.value?.created_by) && category.value.created_by === authStore.user.value?.id))
);

function onCategoryUpdated(updated) {
  if (category.value && updated) {
    if (updated.name) category.value.name = updated.name;
    if (updated.rubric_preset !== undefined) category.value.rubric_preset = updated.rubric_preset;
    if (updated.meta_template !== undefined) category.value.meta_template = updated.meta_template;
    if (updated.custom_criteria !== undefined) category.value.custom_criteria = updated.custom_criteria;
  }
}

const sortOptions = computed(() => [
  { value: 'items', label: t('catalog.sortByItems') },
  { value: 'alpha', label: t('catalog.sortAlpha') },
]);

const subcategories = computed(() => category.value?.subcategories || []);

const filteredSubcategories = computed(() => {
  const q = filterQuery.value.trim().toLowerCase();
  const base = q
    ? subcategories.value.filter((sub) => {
        const raw = String(sub.name || '').toLowerCase();
        const localized = String(translateSeededName(sub.name) || '').toLowerCase();
        return raw.includes(q) || localized.includes(q);
      })
    : [...subcategories.value];

  if (sortMode.value === 'alpha') {
    return base.sort((a, b) =>
      String(translateSeededName(a.name)).localeCompare(String(translateSeededName(b.name)))
    );
  }
  return base.sort((a, b) => Number(b.items_count || 0) - Number(a.items_count || 0));
});

async function fetchCategory() {
  loading.value = true;
  errorMsg.value = '';
  try {
    const { data } = await api.get(`/categories/${safePathSegment(categoryId.value)}`);
    category.value = data;
  } catch (err) {
    errorMsg.value = extractApiError(err, t('errors.loadCategory'));
  } finally {
    loading.value = false;
  }
}

watch(categoryId, fetchCategory);
onMounted(fetchCategory);
</script>
