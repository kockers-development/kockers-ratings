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
              <p class="min-w-0 truncate font-display text-base font-extrabold text-[var(--tier-ink)]">
                {{ title || t('catalog.untitledItem') }}
              </p>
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
import { Image as ImageIcon, Sparkles, UploadCloud } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { toast } from '@/store/toastStore';
import { t, translateSeededName } from '@/i18n';
import { safePathSegment } from '@/utils/urlSafety';

const route = useRoute();
const router = useRouter();
const categoryId = computed(() => String(route.params.category_id ?? '').trim());
const subcategoryId = computed(() => String(route.params.subcategory_id ?? '').trim());

const subcategory = ref(null);
const title = ref('');
const description = ref('');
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
});

const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp'];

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
  if (errors.title || errors.description || errors.photo) return;

  submitting.value = true;
  try {
    const formData = new FormData();
    formData.append('title', title.value);
    formData.append('description', description.value);
    formData.append('subcategory_id', subcategoryId.value);
    formData.append('photo', file.value);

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
    subcategory.value = data;
  } catch {
    subcategory.value = null;
  }
});

onUnmounted(() => {
  if (previewUrl.value) URL.revokeObjectURL(previewUrl.value);
});
</script>
