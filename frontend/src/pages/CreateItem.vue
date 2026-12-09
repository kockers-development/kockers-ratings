<template>
  <section class="mx-auto max-w-4xl px-4 py-10 sm:px-6">
    <nav class="flex flex-wrap items-center gap-2 font-mono text-xs font-bold uppercase text-[#4E140E]">
      <router-link to="/categories" class="hover:text-[#A8362C] hover:underline">Categories</router-link>
      <span>/</span>
      <router-link :to="`/categories/${categoryId}`" class="max-w-full [overflow-wrap:anywhere] hover:text-[#A8362C] hover:underline">
        {{ subcategory?.category?.name || 'Category' }}
      </router-link>
      <span>/</span>
      <router-link :to="`/categories/${categoryId}/${subcategoryId}`" class="max-w-full [overflow-wrap:anywhere] hover:text-[#A8362C] hover:underline">
        {{ subcategory?.name || 'Subcategory' }}
      </router-link>
      <span>/</span>
      <span>Add Item</span>
    </nav>

    <div class="card-poster relative mt-4 overflow-hidden p-6 sm:p-8">
      <div
        class="street-tape pointer-events-none absolute -top-2 right-10 h-5 w-24 rotate-2 rounded-full"
        aria-hidden="true"
      />

      <span class="inline-block rounded-full border border-[#240A07] bg-[#A3D842] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[#240A07]">
        NEW ITEM
      </span>
      <h1 class="mt-2 font-display text-3xl font-extrabold text-[#240A07]">
        Add New Item
      </h1>
      <p class="mt-1.5 text-sm font-medium text-[#4E140E] [overflow-wrap:anywhere]">
        Posting to <strong class="text-[#240A07]">{{ subcategory?.name || 'this subcategory' }}</strong>. Upload a crisp cover image for the item card.
      </p>

      <form class="mt-7 grid gap-8 md:grid-cols-12" novalidate @submit.prevent="handleSubmit">
        <!-- Form Fields -->
        <div class="min-w-0 space-y-5 md:col-span-7">
          <div>
            <label for="item-title" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[#240A07]">
              Title
            </label>
            <input
              id="item-title"
              v-model.trim="title"
              type="text"
              maxlength="120"
              placeholder="e.g. Interstellar, Matcha Latte, Sony WH-1000XM5"
              class="input-street"
              required
            />
            <p v-if="errors.title" class="mt-1.5 font-mono text-xs font-bold text-[#A8362C]">
              {{ errors.title }}
            </p>
          </div>

          <div>
            <label for="item-desc" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[#240A07]">
              Description
            </label>
            <textarea
              id="item-desc"
              v-model.trim="description"
              rows="5"
              maxlength="1500"
              placeholder="Add helpful context — what it is, where it's from, or why people should rate it..."
              class="input-street resize-y"
              required
            />
            <p v-if="errors.description" class="mt-1.5 font-mono text-xs font-bold text-[#A8362C]">
              {{ errors.description }}
            </p>
          </div>

          <div>
            <span class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[#240A07]">
              Cover Art (JPEG / PNG / WEBP)
            </span>

            <div
              class="relative cursor-pointer rounded-2xl border-2 border-dashed border-[#240A07] bg-[#FAF3EE] p-5 text-center transition-colors"
              :class="dragOver ? 'bg-[#A3D842]/40' : 'hover:bg-[#FAF3EE]/70'"
              @dragover.prevent="dragOver = true"
              @dragleave.prevent="dragOver = false"
              @drop.prevent="handleDrop"
              @click="fileInputRef?.click()"
            >
              <input
                ref="fileInputRef"
                type="file"
                accept="image/jpeg,image/png,image/webp"
                class="hidden"
                @change="handleFileSelect"
              />
              <UploadCloud class="mx-auto h-8 w-8 text-[#A8362C]" />
              <p class="mt-2 text-sm font-bold text-[#240A07] [overflow-wrap:anywhere]">
                {{ file ? file.name : 'Drop image here or click to browse' }}
              </p>
              <p class="mt-1 font-mono text-[11px] text-[#4E140E]">
                Square or vertical image works best • Max 10 MB
              </p>
            </div>

            <p v-if="errors.photo" class="mt-1.5 font-mono text-xs font-bold text-[#A8362C]">
              {{ errors.photo }}
            </p>
          </div>

          <div
            v-if="serverError"
            class="rounded-[20px] border-2 border-[#240A07] bg-[#FBE2DF] p-3.5 text-sm font-bold text-[#240A07] [overflow-wrap:anywhere]"
          >
            {{ serverError }}
          </div>

          <div class="flex flex-wrap items-center gap-3 pt-1">
            <button
              type="submit"
              :disabled="submitting"
              class="btn-street bg-[#A3D842] px-6 py-3 text-sm text-[#240A07] hover:bg-[#8FC837]"
            >
              <Sparkles class="h-4 w-4" />
              <span>{{ submitting ? 'Uploading...' : 'Publish Item' }}</span>
            </button>

            <router-link
              :to="`/categories/${categoryId}/${subcategoryId}`"
              class="btn-street bg-[#FFFBFB] px-5 py-3 text-sm text-[#240A07]"
            >
              Cancel
            </router-link>
          </div>
        </div>

        <!-- Cover Preview -->
        <div class="min-w-0 md:col-span-5">
          <p class="mb-1.5 font-mono text-xs font-bold uppercase tracking-wider text-[#240A07]">
            Card Preview
          </p>
          <div class="card-poster relative overflow-hidden p-3">
            <div class="relative aspect-square w-full overflow-hidden rounded-full border-2 border-[#240A07] bg-[#FAF3EE]">
              <img
                v-if="previewUrl"
                :src="previewUrl"
                alt="Cover preview"
                class="h-full w-full object-cover"
              />
              <div v-else class="bg-halftone flex h-full w-full flex-col items-center justify-center p-6 text-center">
                <ImageIcon class="h-10 w-10 text-[#240A07]/35" />
                <span class="mt-2 font-mono text-xs font-bold uppercase text-[#4E140E]/70">
                  COVER PREVIEW
                </span>
              </div>
            </div>

            <div class="mt-3 flex items-center justify-between gap-2 px-1">
              <p class="min-w-0 truncate font-display text-base font-extrabold text-[#240A07]">
                {{ title || 'Untitled Item' }}
              </p>
              <button
                v-if="file"
                type="button"
                class="shrink-0 rounded-full border border-[#240A07] bg-[#FBE2DF] px-3 py-0.5 font-mono text-[10px] font-bold uppercase text-[#240A07]"
                @click="clearFile"
              >
                Clear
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

const route = useRoute();
const router = useRouter();
const categoryId = computed(() => String(route.params.category_id));
const subcategoryId = computed(() => String(route.params.subcategory_id));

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
    errors.photo = 'Only JPEG, PNG, or WEBP images are supported.';
    return;
  }
  if (selected.size > 10 * 1024 * 1024) {
    errors.photo = 'Image must be 10 MB or smaller.';
    return;
  }
  if (previewUrl.value) URL.revokeObjectURL(previewUrl.value);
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
  if (previewUrl.value) URL.revokeObjectURL(previewUrl.value);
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
    errors.title = 'Title must be at least 2 characters.';
  }
  if (description.value.length < 3) {
    errors.description = 'Description must be at least 3 characters.';
  }
  if (!file.value) {
    errors.photo = 'Please choose a JPEG, PNG, or WEBP cover image.';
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
    toast.success(`"${data.title}" published!`);
    router.push(`/categories/${categoryId.value}/${subcategoryId.value}/${data.id}/rate`);
  } catch (err) {
    serverError.value = extractApiError(err, 'Failed to publish object.');
  } finally {
    submitting.value = false;
  }
}

onMounted(async () => {
  try {
    const { data } = await api.get(`/subcategories/${subcategoryId.value}`);
    subcategory.value = data;
  } catch {
    subcategory.value = null;
  }
});

onUnmounted(() => {
  if (previewUrl.value) URL.revokeObjectURL(previewUrl.value);
});
</script>
