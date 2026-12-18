<template>
  <section class="mx-auto max-w-4xl px-4 py-10 sm:px-6">
    <nav
      class="flex flex-wrap items-center gap-2 font-mono text-xs font-bold uppercase text-[var(--tier-muted)]"
      :aria-label="t('nav.breadcrumb')"
    >
      <router-link to="/categories" class="hover:text-[var(--kr-crimson)] hover:underline">
        {{ t('nav.catalog') }}
      </router-link>
      <span>/</span>
      <router-link :to="`/categories/${safePathSegment(categoryId)}`" class="max-w-full [overflow-wrap:anywhere] hover:text-[var(--kr-crimson)] hover:underline">
        {{ subcategory?.category?.name ? translateSeededName(subcategory.category.name) : t('catalog.categoryFallback') }}
      </router-link>
      <span>/</span>
      <router-link :to="`/categories/${safePathSegment(categoryId)}/${safePathSegment(subcategoryId)}`" class="max-w-full [overflow-wrap:anywhere] hover:text-[var(--kr-crimson)] hover:underline">
        {{ subcategory?.name ? translateSeededName(subcategory.name) : t('catalog.subcategoryFallback') }}
      </router-link>
      <span>/</span>
      <span>{{ t('catalog.addItem') }}</span>
    </nav>

    <div class="card-poster relative mt-4 overflow-visible p-6 sm:p-8">
      <div
        class="street-tape pointer-events-none absolute -top-2.5 right-10 z-20 h-5 w-24 rotate-2 rounded-full"
        aria-hidden="true"
      />

      <span class="inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)]">
        {{ t('catalog.newItemBadge') }}
      </span>
      <h1 class="mt-2 font-display text-3xl font-extrabold text-[var(--tier-ink)]">
        {{ t('catalog.addItemTitle') }}
      </h1>
      <div class="mt-2.5 flex flex-wrap items-center gap-2">
        <span class="inline-flex max-w-full items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-3.5 py-1 font-mono text-xs font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
          <span>{{ subcategory?.category?.name ? translateSeededName(subcategory.category.name) : t('catalog.categoryFallback') }}</span>
          <span aria-hidden="true">→</span>
          <span>{{ subcategory?.name ? translateSeededName(subcategory.name) : t('catalog.subcategoryFallback') }}</span>
        </span>
      </div>
      <p class="mt-1.5 text-sm font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
        {{ t('catalog.postingTo') }}
        <strong class="text-[var(--tier-ink)]">
          {{ subcategory?.name ? translateSeededName(subcategory.name) : t('catalog.thisSubcategory') }}
        </strong>.
        {{ t('catalog.postingToSuffix') }}
      </p>

      <form class="mt-7 grid gap-8 md:grid-cols-12" novalidate @submit.prevent="handleSubmit">
        <!-- Form Fields -->
        <div class="min-w-0 space-y-5 md:col-span-7">
          <!-- Item Kind Toggle (Single vs Container) -->
          <div>
            <span class="mb-2 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
              {{ t('catalog.itemKindLabel') }}
            </span>
            <div
              class="inline-flex max-w-full flex-wrap gap-2"
              role="radiogroup"
              :aria-label="t('catalog.itemKindLabel')"
            >
              <button
                type="button"
                role="radio"
                :aria-checked="itemKind === 'item'"
                class="btn-street px-4 py-2 text-xs"
                :class="
                  itemKind === 'item'
                    ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                    : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                "
                @click="itemKind = 'item'"
              >
                <Disc3 v-if="metaTemplate === 'music'" class="h-3.5 w-3.5 shrink-0" />
                <FileText v-else class="h-3.5 w-3.5 shrink-0" />
                <span>{{ kindLabels.item }}</span>
              </button>

              <button
                type="button"
                role="radio"
                :aria-checked="itemKind === 'container'"
                class="btn-street px-4 py-2 text-xs"
                :class="
                  itemKind === 'container'
                    ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                    : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                "
                @click="itemKind = 'container'"
              >
                <ListMusic v-if="metaTemplate === 'music'" class="h-3.5 w-3.5 shrink-0" />
                <Layers v-else class="h-3.5 w-3.5 shrink-0" />
                <span>{{ kindLabels.container }}</span>
              </button>
            </div>
          </div>

          <!-- Title -->
          <div>
            <label for="item-title" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
              {{ t('catalog.itemTitleLabel') }}
            </label>
            <input
              id="item-title"
              v-model.trim="title"
              type="text"
              maxlength="120"
              :placeholder="t('catalog.itemTitlePlaceholder')"
              class="input-street"
              required
            />
            <p v-if="errors.title" class="mt-1.5 font-mono text-xs font-bold text-[var(--kr-crimson)]">
              {{ errors.title }}
            </p>
          </div>

          <!-- Metadata Fields when meta_template !== 'none' -->
          <div v-if="metaTemplate !== 'none'" class="space-y-1.5">
            <div class="grid gap-4 sm:grid-cols-2 sm:items-end">
              <div class="min-w-0">
                <label for="item-year" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                  {{ t('catalog.releaseYearLabel') }}
                </label>
                <input
                  id="item-year"
                  v-model="releaseYear"
                  type="number"
                  min="1850"
                  max="2100"
                  step="1"
                  :placeholder="t('catalog.releaseYearPlaceholder')"
                  class="input-street"
                />
              </div>

              <div class="min-w-0">
                <label for="item-creator" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                  {{ creatorFieldLabel }}
                </label>
                <CreatorAutocompleteInput
                  id="item-creator"
                  v-model="creatorName"
                  :placeholder="creatorFieldPlaceholder"
                  :aria-label="creatorFieldLabel"
                />
              </div>
            </div>
            <p v-if="errors.releaseYear" class="font-mono text-xs font-bold text-[var(--kr-crimson)]">
              {{ errors.releaseYear }}
            </p>
          </div>

          <!-- Description -->
          <div>
            <label for="item-desc" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
              {{ t('catalog.itemDescLabel') }}
            </label>
            <textarea
              id="item-desc"
              v-model.trim="description"
              rows="5"
              maxlength="1500"
              :placeholder="t('catalog.itemDescPlaceholder')"
              class="input-street resize-y"
              required
            />
            <p v-if="errors.description" class="mt-1.5 font-mono text-xs font-bold text-[var(--kr-crimson)]">
              {{ errors.description }}
            </p>
          </div>

          <!-- Extra Subgenres (optional, same category) -->
          <div
            v-if="availableSubgenres.length > 0"
            class="space-y-2 rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-4"
          >
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                {{ t('catalog.subgenresLabel') }}
              </span>
              <span class="rounded-full border border-[var(--kr-outline)]/40 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[11px] font-bold tabular-nums text-[var(--tier-muted)]">
                {{ selectedSubgenreIds.length }} / 10
              </span>
            </div>
            <p class="text-xs font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
              {{ t('catalog.subgenresHint', { max: 10 }) }}
            </p>
            <div class="flex flex-wrap gap-2 pt-1">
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

          <!-- Container Tracklist / Parts Builder -->
          <div
            v-if="itemKind === 'container'"
            class="space-y-3 rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-4 shadow-[3px_3px_0px_var(--kr-shadow)]"
          >
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="min-w-0">
                <span class="block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                  {{ childrenSectionTitle }}
                </span>
                <p class="mt-0.5 text-xs font-medium text-[var(--tier-muted)]">
                  {{ t('catalog.childrenHint') }}
                </p>
              </div>
              <button
                type="button"
                class="btn-street bg-[var(--kr-surface)] px-3 py-1.5 text-[11px] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
                @click="showPasteBox = !showPasteBox"
              >
                <ClipboardList class="h-3.5 w-3.5 shrink-0" />
                <span>{{ t('catalog.pasteListToggle') }}</span>
              </button>
            </div>

            <!-- Multiline Paste Box -->
            <div v-if="showPasteBox" class="space-y-2 rounded-[20px] border-2 border-[var(--kr-outline)]/60 bg-[var(--kr-surface)] p-3">
              <textarea
                v-model="pasteBuffer"
                rows="4"
                :placeholder="t('catalog.pasteListPlaceholder')"
                class="input-street min-h-[92px] resize-y rounded-[20px] py-2.5 text-sm"
              />
              <div class="flex justify-end gap-2">
                <button
                  type="button"
                  class="btn-street bg-[var(--kr-surface-soft)] px-3.5 py-1.5 text-xs text-[var(--tier-ink)]"
                  @click="showPasteBox = false"
                >
                  {{ t('common.cancel') }}
                </button>
                <button
                  type="button"
                  class="btn-street bg-[var(--tier-accent)] px-3.5 py-1.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                  @click="applyPasteBuffer"
                >
                  {{ t('catalog.pasteListApply') }}
                </button>
              </div>
            </div>

            <!-- Track / Part Rows -->
            <div class="space-y-2">
              <div
                v-for="(_, idx) in childrenTitles"
                :key="idx"
                class="flex items-center gap-2"
              >
                <span class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]">
                  {{ String(idx + 1).padStart(2, '0') }}
                </span>
                <input
                  v-model="childrenTitles[idx]"
                  type="text"
                  maxlength="200"
                  :placeholder="`${childTitlePlaceholder} #${idx + 1}`"
                  class="input-street min-w-0 flex-1 py-2 text-sm"
                  @paste="onChildPaste($event, idx)"
                />
                <button
                  type="button"
                  class="btn-street h-9 w-9 shrink-0 bg-[var(--kr-danger-bg)] p-0 text-[var(--kr-crimson-ink)] hover:bg-[var(--kr-crimson)] hover:text-[#FFFFFF]"
                  :aria-label="t('catalog.removeRowAria')"
                  @click="removeChildRow(idx)"
                >
                  <X class="h-4 w-4" />
                </button>
              </div>
            </div>

            <button
              type="button"
              class="btn-street bg-[var(--kr-surface)] px-4 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
              @click="addChildRow"
            >
              <Plus class="h-3.5 w-3.5 shrink-0" />
              <span>{{ addChildButtonLabel }}</span>
            </button>
          </div>

          <!-- Cover Art -->
          <div>
            <span class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
              {{ t('catalog.coverArtLabel') }}
            </span>

            <input
              ref="fileInputRef"
              type="file"
              accept="image/jpeg,image/png,image/webp"
              class="hidden"
              @change="handleFileSelect"
            />

            <div
              role="button"
              tabindex="0"
              class="relative cursor-pointer flex-col items-center justify-center rounded-[24px] border-2 border-dashed border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-5 text-center transition-colors"
              :class="[
                dragOver ? 'bg-[var(--tier-accent-soft)]' : 'hover:bg-[var(--kr-surface-elevated)]',
                previewUrl ? 'hidden md:flex' : 'flex',
              ]"
              @dragover.prevent="dragOver = true"
              @dragleave.prevent="dragOver = false"
              @drop.prevent="handleDrop"
              @click="fileInputRef?.click()"
              @keydown.enter.prevent="fileInputRef?.click()"
              @keydown.space.prevent="fileInputRef?.click()"
            >
              <UploadCloud class="mx-auto h-8 w-8 text-[var(--kr-crimson)]" />
              <p class="mt-2 text-sm font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                {{ file ? file.name : t('catalog.dropImagePrompt') }}
              </p>
              <p class="mt-1 font-mono text-[11px] text-[var(--tier-muted)]">
                {{ t('catalog.coverHint') }}
              </p>
            </div>

            <div v-if="previewUrl" class="card-poster relative overflow-hidden p-3 md:hidden">
              <div
                role="button"
                tabindex="0"
                :aria-label="t('catalog.coverArtLabel')"
                class="relative aspect-square w-full cursor-pointer overflow-hidden rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)]"
                @click="fileInputRef?.click()"
                @keydown.enter.prevent="fileInputRef?.click()"
                @keydown.space.prevent="fileInputRef?.click()"
              >
                <img
                  :src="previewUrl"
                  :alt="t('catalog.coverPreviewText')"
                  class="h-full w-full object-cover"
                />
              </div>

              <div class="mt-3 flex items-center justify-between gap-2 px-1">
                <p class="min-w-0 truncate font-display text-base font-extrabold text-[var(--tier-ink)]">
                  {{ title || t('catalog.untitledItem') }}
                </p>
                <button
                  type="button"
                  class="shrink-0 cursor-pointer rounded-full border border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)]"
                  @click="clearFile"
                >
                  {{ t('common.clear') }}
                </button>
              </div>
            </div>

            <p v-if="errors.photo" class="mt-1.5 font-mono text-xs font-bold text-[var(--kr-crimson)]">
              {{ errors.photo }}
            </p>
          </div>

          <div
            v-if="serverError"
            class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-3.5 text-sm font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]"
          >
            {{ serverError }}
          </div>

          <div class="flex flex-wrap items-center gap-3 pt-1">
            <button
              type="submit"
              :disabled="submitting"
              class="btn-street bg-[var(--tier-accent)] px-6 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
            >
              <Sparkles class="h-4 w-4" />
              <span>{{ submitting ? t('catalog.uploading') : t('catalog.publishItem') }}</span>
            </button>

            <router-link
              :to="`/categories/${safePathSegment(categoryId)}/${safePathSegment(subcategoryId)}`"
              class="btn-street bg-[var(--kr-surface)] px-5 py-3 text-sm text-[var(--tier-ink)] hover:bg-[var(--kr-surface-soft)]"
            >
              {{ t('common.cancel') }}
            </router-link>
          </div>
        </div>

        <!-- Cover Preview -->
        <div class="hidden min-w-0 md:col-span-5 md:block">
          <p class="mb-1.5 font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
            {{ t('catalog.cardPreviewLabel') }}
          </p>
          <div class="card-poster relative overflow-hidden p-3">
            <div class="relative aspect-square w-full overflow-hidden rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)]">
              <img
                v-if="previewUrl"
                :src="previewUrl"
                :alt="t('catalog.coverPreviewText')"
                class="h-full w-full object-cover"
              />
              <div v-else class="bg-halftone flex h-full w-full flex-col items-center justify-center p-6 text-center">
                <ImageIcon class="h-10 w-10 text-[var(--tier-muted)]/45" />
                <span class="mt-2 font-mono text-xs font-bold uppercase text-[var(--tier-muted)]">
                  {{ t('catalog.coverPreviewText') }}
                </span>
              </div>
            </div>

            <div class="mt-3 flex items-center justify-between gap-2 px-1">
              <div class="min-w-0">
                <p class="truncate font-display text-base font-extrabold text-[var(--tier-ink)]">
                  {{ title || t('catalog.untitledItem') }}
                </p>
                <p
                  v-if="previewMetaLine"
                  class="mt-0.5 truncate font-mono text-[11px] font-bold text-[var(--tier-muted)]"
                >
                  {{ previewMetaLine }}
                </p>
              </div>
              <button
                v-if="file"
                type="button"
                class="shrink-0 cursor-pointer rounded-full border border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)]"
                @click="clearFile"
              >
                {{ t('common.clear') }}
              </button>
            </div>
          </div>
        </div>
      </form>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import {
  ClipboardList,
  Disc3,
  FileText,
  Image as ImageIcon,
  Layers,
  ListMusic,
  Plus,
  Sparkles,
  UploadCloud,
  X,
} from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { toast } from '@/store/toastStore';
import { t, translateSeededName } from '@/i18n';
import { safePathSegment } from '@/utils/urlSafety';
import CreatorAutocompleteInput from '@/components/CreatorAutocompleteInput.vue';

const route = useRoute();
const router = useRouter();
const categoryId = computed(() => String(route.params.category_id ?? '').trim());
const subcategoryId = computed(() => String(route.params.subcategory_id ?? '').trim());

const subcategory = ref(null);
const availableSubgenres = ref([]);
const selectedSubgenreIds = ref([]);
const itemKind = ref('item');
const title = ref('');
const releaseYear = ref('');
const creatorName = ref('');
const description = ref('');
const childrenTitles = ref(['', '']);
const showPasteBox = ref(false);
const pasteBuffer = ref('');
const file = ref(null);
const previewUrl = ref('');
const dragOver = ref(false);
const fileInputRef = ref(null);
const submitting = ref(false);
const serverError = ref('');

const errors = reactive({
  title: '',
  description: '',
  photo: '',
  releaseYear: '',
});

const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp'];

const metaTemplate = computed(() => subcategory.value?.category?.meta_template || 'none');

const kindLabels = computed(() => {
  const tpl = metaTemplate.value;
  if (tpl === 'music') {
    return { item: t('catalog.kinds.music.item'), container: t('catalog.kinds.music.container') };
  }
  if (tpl === 'film' || tpl === 'anime') {
    return { item: t('catalog.kinds.film.item'), container: t('catalog.kinds.film.container') };
  }
  return { item: t('catalog.kinds.default.item'), container: t('catalog.kinds.default.container') };
});

const creatorFieldLabel = computed(() => {
  const tpl = metaTemplate.value;
  if (['music', 'film', 'anime', 'brand_year'].includes(tpl)) {
    return t(`catalog.creatorLabels.${tpl}`);
  }
  return t('catalog.creatorLabels.default');
});

const creatorFieldPlaceholder = computed(() => {
  const tpl = metaTemplate.value;
  if (['music', 'film', 'anime', 'brand_year'].includes(tpl)) {
    return t(`catalog.creatorPlaceholders.${tpl}`);
  }
  return t('catalog.creatorPlaceholders.default');
});

const childrenSectionTitle = computed(() => {
  const tpl = metaTemplate.value;
  if (tpl === 'music') return t('catalog.childrenSectionTitle.music');
  if (tpl === 'film' || tpl === 'anime') return t('catalog.childrenSectionTitle.film');
  return t('catalog.childrenSectionTitle.default');
});

const childTitlePlaceholder = computed(() =>
  metaTemplate.value === 'music'
    ? t('catalog.childTitlePlaceholder.music')
    : t('catalog.childTitlePlaceholder.default')
);

const addChildButtonLabel = computed(() =>
  metaTemplate.value === 'music'
    ? t('catalog.addChildRowBtn.music')
    : t('catalog.addChildRowBtn.default')
);

const previewMetaLine = computed(() => {
  const parts = [];
  if (creatorName.value.trim()) parts.push(creatorName.value.trim());
  const yr = String(releaseYear.value ?? '').trim();
  if (yr) parts.push(yr);
  return parts.join(' · ');
});

function isSubgenreSelected(id) {
  return selectedSubgenreIds.value.includes(id);
}

function toggleSubgenre(id) {
  const idx = selectedSubgenreIds.value.indexOf(id);
  if (idx >= 0) {
    selectedSubgenreIds.value.splice(idx, 1);
    return;
  }
  if (selectedSubgenreIds.value.length >= 10) {
    toast.info(t('catalog.subgenresMaxToast', { max: 10 }));
    return;
  }
  selectedSubgenreIds.value.push(id);
}

function addChildRow() {
  childrenTitles.value.push('');
}

function removeChildRow(idx) {
  if (childrenTitles.value.length <= 1) {
    childrenTitles.value[0] = '';
    return;
  }
  childrenTitles.value.splice(idx, 1);
}

function splitLines(text) {
  return String(text || '')
    .split(/\r?\n/)
    .map((line) => line.trim())
    .filter(Boolean);
}

function onChildPaste(e, idx) {
  const pasted = e.clipboardData?.getData('text') || '';
  if (!pasted.includes('\n')) return;
  const lines = splitLines(pasted);
  if (lines.length <= 1) return;
  e.preventDefault();
  const currentEmpty = !String(childrenTitles.value[idx] || '').trim();
  if (currentEmpty) {
    childrenTitles.value.splice(idx, 1, ...lines);
  } else {
    childrenTitles.value.splice(idx + 1, 0, ...lines);
  }
}

function applyPasteBuffer() {
  const lines = splitLines(pasteBuffer.value);
  if (!lines.length) {
    showPasteBox.value = false;
    return;
  }
  const existing = childrenTitles.value.map((s) => s.trim()).filter(Boolean);
  childrenTitles.value = [...existing, ...lines];
  pasteBuffer.value = '';
  showPasteBox.value = false;
}

function validateAndSetFile(selected) {
  errors.photo = '';
  if (!selected) return;
  if (!ALLOWED_TYPES.includes(selected.type)) {
    errors.photo = t('catalog.photoTypeError');
    return;
  }
  if (selected.size > 10 * 1024 * 1024) {
    errors.photo = t('catalog.photoSizeError');
    return;
  }
  if (previewUrl.value && previewUrl.value.startsWith('blob:')) URL.revokeObjectURL(previewUrl.value);
  file.value = selected;
  previewUrl.value = URL.createObjectURL(selected);
}

function handleFileSelect(e) {
  const picked = e.target?.files?.[0];
  validateAndSetFile(picked);
}

function handleDrop(e) {
  dragOver.value = false;
  const dropped = e.dataTransfer?.files?.[0];
  validateAndSetFile(dropped);
}

function clearFile() {
  if (previewUrl.value && previewUrl.value.startsWith('blob:')) URL.revokeObjectURL(previewUrl.value);
  previewUrl.value = '';
  file.value = null;
  if (fileInputRef.value) fileInputRef.value.value = '';
}

async function handleSubmit() {
  errors.title = '';
  errors.description = '';
  errors.photo = '';
  errors.releaseYear = '';
  serverError.value = '';

  if (title.value.length < 2) {
    errors.title = t('catalog.titleMinError');
  }
  if (description.value.length < 3) {
    errors.description = t('catalog.descMinError');
  }
  if (!file.value) {
    errors.photo = t('catalog.photoRequiredError');
  }

  const trimmedYear = String(releaseYear.value ?? '').trim();
  if (metaTemplate.value !== 'none' && trimmedYear !== '') {
    const yearNum = Number(trimmedYear);
    if (!Number.isInteger(yearNum) || yearNum < 1850 || yearNum > 2100) {
      errors.releaseYear = t('catalog.releaseYearError');
    }
  }

  if (errors.title || errors.description || errors.photo || errors.releaseYear) return;

  submitting.value = true;
  try {
    const formData = new FormData();
    formData.append('title', title.value);
    formData.append('description', description.value);
    formData.append('subcategory_id', subcategoryId.value);
    formData.append('item_kind', itemKind.value);
    formData.append('photo', file.value);

    if (metaTemplate.value !== 'none') {
      if (trimmedYear !== '') {
        formData.append('release_year', trimmedYear);
      }
      if (creatorName.value.trim()) {
        formData.append('creator_name', creatorName.value.trim());
      }
    }

    if (itemKind.value === 'container') {
      const nonEmptyChildren = childrenTitles.value.map((s) => s.trim()).filter(Boolean);
      if (nonEmptyChildren.length > 0) {
        formData.append('children_titles', JSON.stringify(nonEmptyChildren));
      }
    }

    if (selectedSubgenreIds.value.length > 0) {
      formData.append('subgenre_ids', JSON.stringify(selectedSubgenreIds.value));
    }

    const { data } = await api.post('/items', formData);
    toast.success(t('toast.itemPublished', { title: data.title }));
    router.push(
      `/categories/${safePathSegment(categoryId.value)}/${safePathSegment(subcategoryId.value)}/${safePathSegment(data.id)}/rate`
    );
  } catch (err) {
    serverError.value = extractApiError(err, t('errors.publishItem'));
  } finally {
    submitting.value = false;
  }
}

onMounted(async () => {
  try {
    const { data } = await api.get(`/subcategories/${safePathSegment(subcategoryId.value)}`);
    if (data && !data.category?.meta_template && (data.category_id || categoryId.value)) {
      try {
        const catRes = await api.get(
          `/categories/${safePathSegment(data.category_id || categoryId.value)}`
        );
        data.category = { ...(data.category || {}), ...catRes.data };
      } catch {
        // Ignore optional fallback failure
      }
    }
    subcategory.value = data;
    const catIdForSubgenres = String(data?.category_id || categoryId.value || '').trim();
    if (catIdForSubgenres) {
      try {
        const subRes = await api.get(
          `/categories/${safePathSegment(catIdForSubgenres)}/subcategories`
        );
        const list = Array.isArray(subRes.data) ? subRes.data : [];
        availableSubgenres.value = list.filter((sub) => sub?.id && sub.id !== subcategoryId.value);
      } catch {
        availableSubgenres.value = [];
      }
    }
  } catch {
    subcategory.value = null;
    availableSubgenres.value = [];
  }
});

onUnmounted(() => {
  if (previewUrl.value) URL.revokeObjectURL(previewUrl.value);
});
</script>
