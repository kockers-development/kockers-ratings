<template>
  <div class="space-y-3.5">
    <!-- Search Input + Quick Sort Switcher + Catalog Toggle -->
    <div class="flex flex-col gap-2.5 lg:flex-row lg:items-center">
      <div class="relative min-w-0 flex-1">
        <Search class="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--tier-muted)]" />
        <input
          v-model="query"
          type="text"
          :placeholder="placeholder || t('itemPicker.searchPlaceholder')"
          :aria-label="placeholder || t('itemPicker.searchPlaceholder')"
          class="input-street pl-11 pr-11"
          @focus="onInputFocus"
        />
        <button
          v-if="query"
          type="button"
          class="absolute right-3 top-1/2 flex h-7 w-7 -translate-y-1/2 cursor-pointer items-center justify-center rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] transition-colors hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
          :aria-label="t('itemPicker.clearSearch')"
          @click="clearQuery"
        >
          <X class="h-3.5 w-3.5" />
        </button>
      </div>

      <div class="flex flex-wrap items-center gap-2">
        <!-- Quick Sort Pills -->
        <div class="inline-flex flex-wrap items-center gap-1 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-1 shadow-[2px_2px_0px_var(--kr-shadow)]">
          <button
            v-for="opt in sortOptions"
            :key="opt.value"
            type="button"
            class="cursor-pointer rounded-full px-3 py-1 font-mono text-[11px] font-bold uppercase transition-all"
            :class="
              sort === opt.value
                ? 'border border-[var(--kr-outline)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[1px_1px_0px_var(--kr-shadow)]'
                : 'border border-transparent text-[var(--tier-ink)] hover:bg-[var(--kr-surface)]'
            "
            @click="setSort(opt.value)"
          >
            {{ opt.label }}
          </button>
        </div>

        <button
          type="button"
          class="btn-street bg-[var(--kr-surface)] px-3.5 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
          @click="toggleCatalog"
        >
          <LayoutGrid class="h-3.5 w-3.5 shrink-0" />
          <span>{{ catalogOpen ? t('itemPicker.toggleHide') : t('itemPicker.toggleShow') }}</span>
          <ChevronDown
            class="h-3.5 w-3.5 shrink-0 transition-transform duration-150"
            :class="catalogOpen ? 'rotate-180' : ''"
          />
        </button>
      </div>
    </div>

    <!-- Category & Subcategory Searchable Selectors (scales to 100+ categories) -->
    <div v-if="catalogOpen && categories.length" class="grid gap-2.5 sm:grid-cols-2">
      <div class="min-w-0">
        <StreetSelect
          v-model="categoryId"
          :options="categorySelectOptions"
          size="sm"
          :searchable="true"
          :aria-label="t('search.categoryFilter')"
          :search-placeholder="t('search.categorySearchPlaceholder')"
        />
      </div>
      <div class="min-w-0">
        <StreetSelect
          v-model="subcategoryId"
          :options="subcategorySelectOptions"
          size="sm"
          :searchable="true"
          :aria-label="t('search.subcategoryFilter')"
          :search-placeholder="t('search.subcategorySearchPlaceholder')"
          :class="!categoryId ? 'pointer-events-none opacity-60' : ''"
        />
      </div>
    </div>

    <!-- Scrollable Catalog Grid -->
    <div
      v-if="catalogOpen"
      class="rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)]/70 p-3.5 sm:p-4"
    >
      <!-- Status Row -->
      <div class="mb-3 flex flex-wrap items-center justify-between gap-2">
        <span class="rounded-full border border-[var(--kr-outline)]/40 bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
          {{ loading ? t('itemPicker.loadingCatalog') : t('itemPicker.catalogCount', { shown: items.length, total }) }}
        </span>
        <button
          v-if="query.trim() || categoryId || subcategoryId"
          type="button"
          class="inline-flex cursor-pointer items-center gap-1 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--kr-crimson)] hover:bg-[var(--kr-danger-bg)]"
          @click="resetFilters"
        >
          <RotateCcw class="h-3 w-3" />
          <span>{{ t('itemPicker.resetFilters') }}</span>
        </button>
      </div>

      <!-- Loading Skeletons -->
      <div v-if="loading && !items.length" class="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        <div
          v-for="n in 6"
          :key="n"
          class="flex h-24 animate-pulse items-center gap-3 rounded-[20px] border-2 border-[var(--kr-outline)]/25 bg-[var(--kr-surface)] p-2.5"
        >
          <div class="h-full w-14 shrink-0 rounded-[20px] bg-[var(--kr-skeleton)]" />
          <div class="min-w-0 flex-1 space-y-2">
            <div class="h-3.5 w-3/4 rounded-full bg-[var(--kr-skeleton)]" />
            <div class="h-3 w-1/2 rounded-full bg-[var(--kr-skeleton)]" />
          </div>
        </div>
      </div>

      <!-- Empty Results -->
      <div
        v-else-if="!items.length"
        class="flex flex-col items-center justify-center rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/35 bg-[var(--kr-surface)] p-6 text-center"
      >
        <p class="font-display text-base font-extrabold text-[var(--tier-ink)]">
          {{ t('itemPicker.emptyTitle') }}
        </p>
        <p class="mt-1 text-xs font-medium text-[var(--tier-muted)]">
          {{ t('itemPicker.emptyHint') }}
        </p>
        <button
          v-if="query.trim() || categoryId || subcategoryId"
          type="button"
          class="btn-street mt-3 bg-[var(--tier-accent)] px-4 py-1.5 text-xs text-[var(--tier-contrast-ink)]"
          @click="resetFilters"
        >
          {{ t('itemPicker.resetFilters') }}
        </button>
      </div>

      <!-- Results Grid with Posters & Medals -->
      <div v-else :class="[maxHeightClass, 'overflow-y-auto pr-1']">
        <div class="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          <button
            v-for="item in items"
            :key="item.id"
            type="button"
            :disabled="isExcluded(item.id)"
            class="group flex min-w-0 items-center gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] p-2.5 text-left transition-all"
            :class="
              isExcluded(item.id)
                ? 'cursor-not-allowed bg-[var(--kr-surface-soft)] opacity-65'
                : 'cursor-pointer bg-[var(--kr-surface)] hover:-translate-y-0.5 hover:bg-[var(--tier-accent-soft)] hover:shadow-[3px_3px_0px_var(--kr-shadow)]'
            "
            @click="selectItem(item)"
          >
            <!-- Item Poster -->
            <div class="h-20 w-14 shrink-0 overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)]">
              <img
                v-if="posterUrl(item) && !brokenImages[item.id]"
                :src="posterUrl(item)"
                :alt="item.title"
                loading="lazy"
                class="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
                @error="markBroken(item.id)"
              />
              <div
                v-else
                class="bg-halftone flex h-full w-full flex-col items-center justify-center p-1 text-center"
              >
                <span class="font-display text-[9px] font-extrabold tracking-tight text-[var(--tier-ink)]/55">
                  KOCKERS
                </span>
              </div>
            </div>

            <!-- Item Details -->
            <div class="flex min-w-0 flex-1 flex-col justify-between gap-1.5">
              <div class="min-w-0">
                <p class="line-clamp-2 font-display text-sm font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ item.title }}
                </p>
                <div class="mt-1 flex flex-wrap items-center gap-1">
                  <span
                    v-if="categoryBadgeText(item)"
                    class="max-w-full truncate rounded-full border border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] px-2 py-0.5 font-mono text-[9px] font-bold uppercase text-[var(--tier-muted)]"
                  >
                    {{ categoryBadgeText(item) }}
                  </span>
                  <span class="rounded-full border border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)] px-2 py-0.5 font-mono text-[9px] font-bold tabular-nums text-[var(--tier-muted)]">
                    {{ tp('common.votes', item.ratings_count || 0) }}
                  </span>
                </div>
              </div>

              <div class="flex flex-wrap items-center justify-between gap-1.5">
                <!-- Rank Medal + Score -->
                <div class="flex items-center gap-1.5">
                  <template v-if="Number(item.ratings_count || 0) > 0 || (item.item_kind === 'container' && Number(item.children_rated_count || 0) > 0)">
                    <img
                      :src="rankMetaFor(item).gif"
                      :alt="rankMetaFor(item).label"
                      class="medal-gif h-7 w-7 shrink-0 object-contain"
                    />
                    <span
                      class="rounded-full border border-[var(--kr-outline)] px-2 py-0.5 font-mono text-[10px] font-bold tabular-nums"
                      :style="{ backgroundColor: rankMetaFor(item).bg, color: rankMetaFor(item).text }"
                    >
                      {{ formatScore(item.avg_result) }}
                    </span>
                  </template>
                  <span
                    v-else
                    class="rounded-full border border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] px-2 py-0.5 font-mono text-[9px] font-bold uppercase text-[var(--tier-muted)]"
                  >
                    {{ t('common.openVote') }}
                  </span>
                </div>

                <!-- Added / Pick Pill -->
                <span
                  v-if="isExcluded(item.id)"
                  class="inline-flex shrink-0 items-center gap-1 rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)]"
                >
                  <Check class="h-3 w-3" />
                  <span>{{ t('itemPicker.addedBadge') }}</span>
                </span>
                <span
                  v-else
                  class="inline-flex shrink-0 items-center gap-1 rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-contrast-ink)]"
                >
                  <Plus class="h-3 w-3" />
                  <span>{{ t('itemPicker.pickAction') }}</span>
                </span>
              </div>
            </div>
          </button>
        </div>

        <div v-if="items.length < total" class="mt-3 flex justify-center">
          <button
            type="button"
            :disabled="loadingMore"
            class="btn-street bg-[var(--kr-surface)] px-5 py-1.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
            @click="loadMore"
          >
            {{ loadingMore ? t('common.loading') : t('common.loadMore') }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from 'vue';
import { Check, ChevronDown, LayoutGrid, Plus, RotateCcw, Search, X } from 'lucide-vue-next';
import api, { resolveMediaUrl } from '@/api/client';
import { t, tp, translateSeededName } from '@/i18n';
import { formatScore, getRankMeta } from '@/utils/ranking';
import { safePathSegment } from '@/utils/urlSafety';
import StreetSelect from '@/components/StreetSelect.vue';

const props = defineProps({
  excludeIds: {
    type: Array,
    default: () => [],
  },
  placeholder: {
    type: String,
    default: '',
  },
  maxHeightClass: {
    type: String,
    default: 'max-h-[380px]',
  },
});

const emit = defineEmits(['select']);

const query = ref('');
const categoryId = ref('');
const subcategoryId = ref('');
const sort = ref('most_rated');
const catalogOpen = ref(true);

const categories = ref([]);
const subcategories = ref([]);
const items = ref([]);
const total = ref(0);
const offset = ref(0);
const limit = 12;

const loading = ref(false);
const loadingMore = ref(false);
const brokenImages = reactive({});

let debounceTimer = null;
let fetchSeq = 0;

const sortOptions = computed(() => [
  { value: 'most_rated', label: t('itemPicker.sortMostRated') },
  { value: 'top_rated', label: t('itemPicker.sortTopRated') },
  { value: 'newest', label: t('itemPicker.sortNewest') },
]);

const categorySelectOptions = computed(() => [
  { value: '', label: `${t('itemPicker.allCategories')} (${categories.value.length})` },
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

const excludedSet = computed(() => new Set((props.excludeIds || []).map(String)));

function isExcluded(id) {
  return excludedSet.value.has(String(id));
}

function posterUrl(item) {
  return resolveMediaUrl(item?.photo?.thumbnail_url || item?.photo?.url || '');
}

function markBroken(id) {
  brokenImages[id] = true;
}

function rankMetaFor(item) {
  return getRankMeta(item?.icon || item?.avg_result);
}

function categoryBadgeText(item) {
  const cat = item?.category_name || item?.subcategory?.category?.name;
  const sub = item?.subcategory_name || item?.subcategory?.name;
  const parts = [];
  if (cat) parts.push(translateSeededName(cat));
  if (sub && sub !== cat) parts.push(translateSeededName(sub));
  return parts.join(' · ');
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

async function fetchItems(reset = true) {
  const seq = ++fetchSeq;
  if (reset) {
    offset.value = 0;
    loading.value = true;
  } else {
    loadingMore.value = true;
  }

  try {
    const params = {
      sort: sort.value,
      limit,
      offset: offset.value,
    };
    if (query.value.trim()) params.q = query.value.trim();
    if (categoryId.value) params.category_id = categoryId.value;
    if (subcategoryId.value) params.subcategory_id = subcategoryId.value;

    const { data } = await api.get('/items/search', { params });
    if (seq !== fetchSeq) return;
    const next = Array.isArray(data?.items) ? data.items : [];
    total.value = Number(data?.total ?? next.length);
    items.value = reset ? next : [...items.value, ...next];
  } catch {
    if (seq === fetchSeq && reset) {
      items.value = [];
      total.value = 0;
    }
  } finally {
    if (seq === fetchSeq) {
      loading.value = false;
      loadingMore.value = false;
    }
  }
}

function loadMore() {
  offset.value += limit;
  fetchItems(false);
}

function onInputFocus() {
  if (!catalogOpen.value) {
    catalogOpen.value = true;
    if (!items.value.length) fetchItems(true);
  }
}

function toggleCatalog() {
  catalogOpen.value = !catalogOpen.value;
  if (catalogOpen.value && !items.value.length) {
    fetchItems(true);
  }
}

function setSort(nextSort) {
  if (sort.value === nextSort) return;
  sort.value = nextSort;
  if (!catalogOpen.value) catalogOpen.value = true;
  fetchItems(true);
}

function clearQuery() {
  query.value = '';
}

function resetFilters() {
  query.value = '';
  categoryId.value = '';
  subcategoryId.value = '';
  subcategories.value = [];
  fetchItems(true);
}

function selectItem(item) {
  if (isExcluded(item.id)) return;
  emit('select', item);
}

watch(categoryId, (nextCat) => {
  subcategoryId.value = '';
  fetchSubcategories(nextCat);
  fetchItems(true);
});

watch(subcategoryId, () => {
  fetchItems(true);
});

watch(query, () => {
  if (!catalogOpen.value) catalogOpen.value = true;
  if (debounceTimer) clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {
    fetchItems(true);
  }, 220);
});

onMounted(() => {
  fetchCategories();
  fetchItems(true);
});

onUnmounted(() => {
  if (debounceTimer) {
    clearTimeout(debounceTimer);
    debounceTimer = null;
  }
});
</script>
