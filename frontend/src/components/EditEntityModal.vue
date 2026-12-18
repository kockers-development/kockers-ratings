<template>
  <Teleport to="body">
    <Transition name="page-fade">
      <div
        v-if="open"
        class="fixed inset-0 z-[90] flex items-center justify-center bg-[#040818]/65 p-4 backdrop-blur-sm overscroll-contain"
        role="dialog"
        aria-modal="true"
        :aria-label="modalTitle"
        @click.self="closeModal"
      >
        <div class="flex max-h-[90vh] w-full max-w-lg flex-col overflow-hidden rounded-[26px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] shadow-[8px_8px_0px_var(--kr-shadow)]">
          <!-- Modal Header -->
          <div class="flex items-start justify-between gap-3 border-b-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-6 py-4">
            <div class="min-w-0 flex-1">
              <span
                class="inline-block rounded-full border border-[var(--kr-outline)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
                :class="
                  isDirectEdit
                    ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                    : 'bg-[var(--kr-surface)] text-[var(--tier-ink)]'
                "
              >
                {{ isDirectEdit ? t('editEntity.directBadge') : t('editEntity.requestBadge') }}
              </span>
              <h3 class="mt-1.5 font-display text-xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                {{ modalTitle }}
              </h3>
              <p
                v-if="entityLabel"
                class="mt-0.5 font-mono text-xs font-bold text-[var(--tier-muted)] [overflow-wrap:anywhere]"
              >
                {{ entityLabel }}
              </p>
            </div>

            <button
              type="button"
              :disabled="submitting"
              class="btn-street h-9 w-9 shrink-0 bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
              :aria-label="t('common.close')"
              @click="closeModal"
            >
              <X class="h-4 w-4" />
            </button>
          </div>

          <!-- Modal Body -->
          <form class="flex-1 space-y-4 overflow-y-auto p-6" @submit.prevent="submitForm">
            <!-- Notice for edit request -->
            <div
              v-if="!isDirectEdit"
              class="flex items-start gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] p-3.5 text-xs font-semibold leading-relaxed text-[var(--tier-ink)]"
            >
              <Info class="mt-0.5 h-4 w-4 shrink-0 text-[var(--tier-ink)]" />
              <p class="min-w-0 flex-1 [overflow-wrap:anywhere]">
                {{ t('editEntity.requestNotice') }}
              </p>
            </div>

            <!-- Title / Name -->
            <div>
              <label
                for="edit-entity-name"
                class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]"
              >
                {{ entityType === 'item' ? t('editEntity.itemTitleLabel') : t('editEntity.nameLabel') }}
              </label>
              <input
                id="edit-entity-name"
                v-model="form.name"
                type="text"
                required
                :minlength="entityType === 'item' ? 1 : 2"
                :maxlength="entityType === 'item' ? 200 : 120"
                :placeholder="t('editEntity.namePlaceholder')"
                class="input-street rounded-full"
              />
            </div>

            <!-- Category Rubric & Metadata Template (direct edit only) -->
            <template v-if="entityType === 'category' && isDirectEdit">
              <div>
                <label
                  for="edit-cat-preset"
                  class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]"
                >
                  {{ t('editEntity.rubricPresetLabel') }}
                </label>
                <StreetSelect
                  id="edit-cat-preset"
                  v-model="form.rubric_preset"
                  :options="rubricPresetOptions"
                  size="sm"
                  :aria-label="t('editEntity.rubricPresetLabel')"
                />
              </div>

              <div>
                <label
                  for="edit-cat-meta-template"
                  class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]"
                >
                  {{ t('editEntity.metaTemplateLabel') }}
                </label>
                <StreetSelect
                  id="edit-cat-meta-template"
                  v-model="form.meta_template"
                  :options="metaTemplateOptions"
                  size="sm"
                  :aria-label="t('editEntity.metaTemplateLabel')"
                />
              </div>
            </template>

            <!-- Description (items only) -->
            <div v-if="entityType === 'item'">
              <label
                for="edit-entity-desc"
                class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]"
              >
                {{ t('editEntity.descriptionLabel') }}
              </label>
              <textarea
                id="edit-entity-desc"
                v-model="form.description"
                rows="4"
                maxlength="5000"
                :required="!isChildItem"
                :placeholder="t('editEntity.descriptionPlaceholder')"
                class="input-street min-h-[108px] resize-y rounded-[20px] py-3"
              />
            </div>

            <!-- Year & Creator (items direct edit only) -->
            <div
              v-if="entityType === 'item' && isDirectEdit"
              class="grid gap-3.5 sm:grid-cols-2 sm:items-end"
            >
              <div>
                <label
                  for="edit-item-year"
                  class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]"
                >
                  {{ t('editEntity.releaseYearLabel') }}
                </label>
                <input
                  id="edit-item-year"
                  v-model="form.release_year"
                  type="number"
                  min="1850"
                  max="2100"
                  step="1"
                  :placeholder="t('catalog.releaseYearPlaceholder')"
                  class="input-street rounded-full"
                />
              </div>

              <div>
                <label
                  for="edit-item-creator"
                  class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]"
                >
                  {{ t('editEntity.creatorNameLabel') }}
                </label>
                <CreatorAutocompleteInput
                  id="edit-item-creator"
                  v-model="form.creator_name"
                  :placeholder="t('catalog.creatorPlaceholders.default')"
                  :aria-label="t('editEntity.creatorNameLabel')"
                />
              </div>
            </div>

            <!-- Extra Subgenres (items direct edit only, non-child) -->
            <div
              v-if="entityType === 'item' && isDirectEdit && !isChildItem && availableSubgenres.length > 0"
              class="space-y-2 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3.5"
            >
              <div class="flex flex-wrap items-center justify-between gap-2">
                <span class="font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                  {{ t('editEntity.subgenresLabel') }}
                </span>
                <span class="rounded-full border border-[var(--kr-outline)]/40 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[11px] font-bold tabular-nums text-[var(--tier-muted)]">
                  {{ form.subgenre_ids.length }} / 10
                </span>
              </div>
              <p class="text-xs font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                {{ t('editEntity.subgenresHint', { max: 10 }) }}
              </p>
              <div class="flex flex-wrap gap-1.5 pt-0.5">
                <button
                  v-for="sg in availableSubgenres"
                  :key="sg.id"
                  type="button"
                  class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] px-3 py-1 font-mono text-xs font-bold transition-colors [overflow-wrap:anywhere]"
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

            <!-- Cover Upload (items only) -->
            <div v-if="entityType === 'item'">
              <span class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                {{ t('editEntity.coverLabel') }}
              </span>

              <input
                ref="fileInputRef"
                type="file"
                accept="image/jpeg,image/png,image/webp"
                class="sr-only"
                @change="onFileSelect"
              />

              <div class="flex flex-col gap-3.5 rounded-[22px] border-2 border-dashed border-[var(--kr-outline)]/60 bg-[var(--kr-surface-soft)] p-4 sm:flex-row sm:items-center">
                <div class="relative h-24 w-[72px] shrink-0 overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] shadow-[3px_3px_0px_var(--kr-shadow)]">
                  <img
                    v-if="displayPreviewUrl"
                    :src="displayPreviewUrl"
                    :alt="entityLabel"
                    class="h-full w-full object-cover"
                    @error="currentPhotoFailed = true"
                  />
                  <div v-else class="flex h-full w-full items-center justify-center text-[var(--tier-muted)]">
                    <ImageIcon class="h-6 w-6 opacity-50" />
                  </div>
                </div>

                <div class="min-w-0 flex-1 space-y-2">
                  <p
                    v-if="photoFile"
                    class="font-mono text-xs font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]"
                  >
                    {{ t('editEntity.newPhotoSelected') }}: {{ photoFile.name }}
                  </p>
                  <p
                    v-else
                    class="text-xs font-medium leading-relaxed text-[var(--tier-muted)] [overflow-wrap:anywhere]"
                  >
                    {{ t('editEntity.keepCurrentPhotoHint') }}
                  </p>

                  <div class="flex flex-wrap items-center gap-2">
                    <button
                      type="button"
                      class="btn-street bg-[var(--kr-surface)] px-4 py-1.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                      @click="fileInputRef?.click()"
                    >
                      <UploadCloud class="h-3.5 w-3.5 shrink-0" />
                      <span>{{ photoFile ? t('editEntity.changePhotoBtn') : t('editEntity.pickPhotoBtn') }}</span>
                    </button>

                    <button
                      v-if="photoFile"
                      type="button"
                      class="btn-street bg-[var(--kr-danger-bg)] px-3.5 py-1.5 text-xs text-[var(--kr-crimson-ink)]"
                      @click="clearPhoto"
                    >
                      <X class="h-3.5 w-3.5 shrink-0" />
                      <span>{{ t('editEntity.resetPhotoBtn') }}</span>
                    </button>
                  </div>
                </div>
              </div>

              <p
                v-if="photoError"
                class="mt-1.5 font-mono text-xs font-bold text-[var(--kr-crimson-ink)] [overflow-wrap:anywhere]"
              >
                {{ photoError }}
              </p>
            </div>

            <!-- Edit Reason (requests only) -->
            <div v-if="!isDirectEdit">
              <div class="mb-1.5 flex items-baseline justify-between gap-2">
                <label
                  for="edit-entity-reason"
                  class="font-mono text-xs font-bold uppercase text-[var(--tier-ink)]"
                >
                  {{ t('editEntity.reasonLabel') }}
                </label>
                <span class="font-mono text-[11px] font-bold tabular-nums text-[var(--tier-muted)]">
                  {{ form.reason.trim().length }} / 500
                </span>
              </div>
              <textarea
                id="edit-entity-reason"
                v-model="form.reason"
                rows="3"
                minlength="3"
                maxlength="500"
                required
                :placeholder="t('editEntity.reasonPlaceholder')"
                class="input-street min-h-[92px] resize-y rounded-[20px] py-3"
              />
              <p class="mt-1 font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                {{ t('editEntity.reasonHint') }}
              </p>
            </div>

            <!-- Error Message -->
            <div
              v-if="errorMsg"
              class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-3 text-xs font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]"
            >
              {{ errorMsg }}
            </div>

            <!-- Actions -->
            <div class="flex flex-wrap items-center justify-end gap-2.5 pt-2">
              <button
                type="button"
                :disabled="submitting"
                class="btn-street bg-[var(--kr-surface-soft)] px-4 py-2 text-xs text-[var(--tier-ink)]"
                @click="closeModal"
              >
                {{ t('common.cancel') }}
              </button>
              <button
                type="submit"
                :disabled="submitting"
                class="btn-street bg-[var(--tier-accent)] px-5 py-2 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
              >
                {{ submitLabel }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from 'vue';
import { Image as ImageIcon, Info, UploadCloud, X } from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { toast } from '@/store/toastStore';
import { t, translateSeededName } from '@/i18n';
import { getMetaTemplateOptions, getRubricPresets } from '@/utils/ranking';
import { safePathSegment } from '@/utils/urlSafety';
import CreatorAutocompleteInput from '@/components/CreatorAutocompleteInput.vue';
import StreetSelect from '@/components/StreetSelect.vue';
import { useScrollLock } from '@/composables/useScrollLock';

const ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp'];
const MAX_IMAGE_BYTES = 10 * 1024 * 1024;

const props = defineProps({
  open: { type: Boolean, default: false },
  entityType: {
    type: String,
    required: true,
    validator: (v) => ['item', 'category', 'subcategory'].includes(v),
  },
  entity: { type: Object, default: null },
  isDirectEdit: { type: Boolean, default: false },
});

const emit = defineEmits(['close', 'updated', 'requested']);

useScrollLock(() => props.open);

const form = reactive({
  name: '',
  description: '',
  reason: '',
  rubric_preset: 'universal',
  meta_template: 'none',
  release_year: '',
  creator_name: '',
  subgenre_ids: [],
});
const availableSubgenres = ref([]);
let subgenresFetchSeq = 0;

const rubricPresetOptions = computed(() =>
  getRubricPresets().map((p) => ({
    value: p.id,
    label: `${p.title} (${p.badge})`,
  }))
);
const metaTemplateOptions = computed(() => getMetaTemplateOptions());

const fileInputRef = ref(null);
const photoFile = ref(null);
const photoPreviewUrl = ref('');
const currentPhotoFailed = ref(false);
const photoError = ref('');
const errorMsg = ref('');
const submitting = ref(false);

const entityLabel = computed(() => String(props.entity?.title ?? props.entity?.name ?? ''));
const isChildItem = computed(
  () => props.entityType === 'item' && Boolean(props.entity?.parent_id)
);
const entityCategoryId = computed(() =>
  String(
    props.entity?.category_id ||
      props.entity?.subcategory?.category_id ||
      props.entity?.subcategory?.category?.id ||
      ''
  ).trim()
);
const primarySubcategoryId = computed(() =>
  String(props.entity?.subcategory_id || props.entity?.subcategory?.id || '').trim()
);

const modalTitle = computed(() => {
  const mode = props.isDirectEdit ? 'direct' : 'request';
  return t(`editEntity.title.${mode}.${props.entityType}`);
});

const submitLabel = computed(() => {
  if (props.isDirectEdit) {
    return submitting.value ? t('editEntity.savingBtn') : t('editEntity.saveDirectBtn');
  }
  return submitting.value ? t('editEntity.submittingRequestBtn') : t('editEntity.submitRequestBtn');
});

const existingCoverUrl = computed(() => {
  if (props.entityType !== 'item') return '';
  return resolveMediaUrl(props.entity?.photo?.thumbnail_url || props.entity?.photo?.url || '');
});

const displayPreviewUrl = computed(() => {
  if (photoPreviewUrl.value) return photoPreviewUrl.value;
  if (!currentPhotoFailed.value && existingCoverUrl.value) return existingCoverUrl.value;
  return '';
});

function revokePreviewUrl() {
  if (photoPreviewUrl.value && photoPreviewUrl.value.startsWith('blob:')) {
    URL.revokeObjectURL(photoPreviewUrl.value);
  }
  photoPreviewUrl.value = '';
}

function clearPhoto() {
  revokePreviewUrl();
  photoFile.value = null;
  photoError.value = '';
  if (fileInputRef.value) {
    fileInputRef.value.value = '';
  }
}

function isSubgenreSelected(id) {
  return form.subgenre_ids.includes(id);
}

function toggleSubgenre(id) {
  const idx = form.subgenre_ids.indexOf(id);
  if (idx >= 0) {
    form.subgenre_ids.splice(idx, 1);
    return;
  }
  if (form.subgenre_ids.length >= 10) {
    toast.info(t('catalog.subgenresMaxToast', { max: 10 }));
    return;
  }
  form.subgenre_ids.push(id);
}

function normalizeSubgenreIdList(raw) {
  if (!Array.isArray(raw)) return [];
  const primary = primarySubcategoryId.value;
  const seen = new Set();
  const out = [];
  for (const entry of raw) {
    const id = String(typeof entry === 'string' ? entry : entry?.id || '').trim();
    if (!id || id === primary || seen.has(id)) continue;
    seen.add(id);
    out.push(id);
    if (out.length >= 10) break;
  }
  return out;
}

async function loadSubgenresForEntity() {
  const seq = ++subgenresFetchSeq;
  if (
    !props.open ||
    props.entityType !== 'item' ||
    !props.isDirectEdit ||
    isChildItem.value ||
    !entityCategoryId.value
  ) {
    availableSubgenres.value = [];
    return;
  }
  try {
    const { data } = await api.get(
      `/categories/${safePathSegment(entityCategoryId.value)}/subcategories`
    );
    if (seq !== subgenresFetchSeq) return;
    const list = Array.isArray(data) ? data : [];
    availableSubgenres.value = list.filter(
      (sub) => sub?.id && sub.id !== primarySubcategoryId.value
    );
  } catch {
    if (seq === subgenresFetchSeq) {
      availableSubgenres.value = [];
    }
  }
}

function resetState() {
  form.name = String(props.entity?.title ?? props.entity?.name ?? '');
  form.description = String(props.entity?.description ?? '');
  form.reason = '';
  form.rubric_preset = String(props.entity?.rubric_preset || 'universal');
  form.meta_template = String(props.entity?.meta_template || 'none');
  form.release_year =
    props.entity?.release_year !== null && props.entity?.release_year !== undefined
      ? String(props.entity.release_year)
      : '';
  form.creator_name = String(props.entity?.creator?.name ?? '');
  form.subgenre_ids = normalizeSubgenreIdList(props.entity?.subgenres);
  currentPhotoFailed.value = false;
  errorMsg.value = '';
  clearPhoto();
}

watch(
  () => [props.open, props.entity],
  ([isOpen]) => {
    if (isOpen) {
      resetState();
      loadSubgenresForEntity();
    } else {
      subgenresFetchSeq += 1;
      availableSubgenres.value = [];
      clearPhoto();
    }
  },
  { immediate: true }
);

function onFileSelect(e) {
  photoError.value = '';
  const selected = e.target?.files?.[0];
  if (!selected) return;

  if (!ALLOWED_IMAGE_TYPES.includes(selected.type)) {
    photoError.value = t('editEntity.photoTypeError');
    if (fileInputRef.value) fileInputRef.value.value = '';
    return;
  }
  if (selected.size > MAX_IMAGE_BYTES) {
    photoError.value = t('editEntity.photoSizeError');
    if (fileInputRef.value) fileInputRef.value.value = '';
    return;
  }

  revokePreviewUrl();
  photoFile.value = selected;
  photoPreviewUrl.value = URL.createObjectURL(selected);
}

function closeModal() {
  if (submitting.value) return;
  emit('close');
}

async function submitForm() {
  if (submitting.value || !props.entity?.id) return;
  errorMsg.value = '';
  photoError.value = '';

  const origName = String(props.entity?.title ?? props.entity?.name ?? '').trim();
  const origDesc = String(props.entity?.description ?? '').trim();
  const origPreset = String(props.entity?.rubric_preset || 'universal');
  const origMetaTemplate = String(props.entity?.meta_template || 'none');
  const origYear =
    props.entity?.release_year !== null && props.entity?.release_year !== undefined
      ? String(props.entity.release_year).trim()
      : '';
  const origCreator = String(props.entity?.creator?.name ?? '').trim();

  const trimmedName = form.name.trim();
  const trimmedDesc = form.description.trim();
  const trimmedReason = form.reason.trim();
  const trimmedYear = String(form.release_year ?? '').trim();
  const trimmedCreator = String(form.creator_name ?? '').trim();

  if (!trimmedName) {
    errorMsg.value = t('editEntity.nameRequiredError');
    return;
  }

  if (props.entityType !== 'item' && trimmedName.length < 2) {
    errorMsg.value = t('editEntity.nameMinError');
    return;
  }

  let subgenresChanged = false;

  if (props.entityType === 'item') {
    if (!isChildItem.value && !trimmedDesc) {
      errorMsg.value = t('editEntity.descRequiredError');
      return;
    }
    if (props.isDirectEdit && trimmedYear !== '') {
      const yearNum = Number(trimmedYear);
      if (!Number.isInteger(yearNum) || yearNum < 1850 || yearNum > 2100) {
        errorMsg.value = t('catalog.releaseYearError');
        return;
      }
    }
    const origSubgenresSorted = [...normalizeSubgenreIdList(props.entity?.subgenres)].sort();
    const currSubgenresSorted = [...normalizeSubgenreIdList(form.subgenre_ids)].sort();
    subgenresChanged =
      props.isDirectEdit &&
      !isChildItem.value &&
      JSON.stringify(origSubgenresSorted) !== JSON.stringify(currSubgenresSorted);
    const itemMetaChanged =
      props.isDirectEdit &&
      (trimmedYear !== origYear || trimmedCreator !== origCreator || subgenresChanged);
    const changed =
      trimmedName !== origName ||
      trimmedDesc !== origDesc ||
      Boolean(photoFile.value) ||
      itemMetaChanged;
    if (!changed) {
      errorMsg.value = t('editEntity.noChangesError');
      return;
    }
  } else if (props.entityType === 'category' && props.isDirectEdit) {
    const catChanged =
      trimmedName !== origName ||
      form.rubric_preset !== origPreset ||
      form.meta_template !== origMetaTemplate;
    if (!catChanged) {
      errorMsg.value = t('editEntity.noCategoryChangesError');
      return;
    }
  } else if (trimmedName === origName) {
    errorMsg.value = t('editEntity.noNameChangesError');
    return;
  }

  if (!props.isDirectEdit && (trimmedReason.length < 3 || trimmedReason.length > 500)) {
    errorMsg.value = t('editEntity.reasonLengthError');
    return;
  }

  submitting.value = true;
  try {
    if (props.isDirectEdit) {
      const encodedId = safePathSegment(props.entity.id);
      let responseData;
      if (props.entityType === 'category') {
        const { data } = await api.patch(`/categories/${encodedId}`, {
          name: trimmedName,
          rubric_preset: form.rubric_preset,
          meta_template: form.meta_template,
        });
        responseData = data;
      } else if (props.entityType === 'subcategory') {
        const { data } = await api.patch(`/subcategories/${encodedId}`, { name: trimmedName });
        responseData = data;
      } else {
        const fd = new FormData();
        fd.append('title', trimmedName);
        fd.append('description', trimmedDesc);
        if (trimmedYear !== '' || origYear !== '') {
          fd.append('release_year', trimmedYear);
        }
        if (trimmedCreator !== origCreator) {
          fd.append('creator_name', trimmedCreator);
        }
        if (subgenresChanged) {
          fd.append('subgenre_ids', JSON.stringify(normalizeSubgenreIdList(form.subgenre_ids)));
        }
        if (photoFile.value) {
          fd.append('photo', photoFile.value);
        }
        const { data } = await api.patch(`/items/${encodedId}`, fd);
        responseData = data;
      }
      toast.success(t('editEntity.toastUpdated'));
      emit('updated', responseData);
      emit('close');
    } else {
      const fd = new FormData();
      fd.append('entity_type', props.entityType);
      fd.append('entity_id', String(props.entity.id));
      fd.append('proposed_name', trimmedName);
      if (props.entityType === 'item') {
        if (trimmedDesc !== origDesc) {
          fd.append('proposed_description', trimmedDesc);
        }
        if (photoFile.value) {
          fd.append('photo', photoFile.value);
        }
      }
      fd.append('reason', trimmedReason);
      const { data } = await api.post('/edit-requests', fd);
      toast.success(t('editEntity.toastRequested'));
      emit('requested', data);
      emit('close');
    }
  } catch (err) {
    errorMsg.value = extractApiError(err, t('editEntity.submitError'));
  } finally {
    submitting.value = false;
  }
}

function onKeydown(e) {
  if (e.key === 'Escape' && props.open) {
    closeModal();
  }
}

onMounted(() => window.addEventListener('keydown', onKeydown));
onUnmounted(() => {
  window.removeEventListener('keydown', onKeydown);
  revokePreviewUrl();
});
</script>
