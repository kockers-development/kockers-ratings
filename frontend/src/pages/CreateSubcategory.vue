<template>
  <section class="mx-auto max-w-2xl px-4 py-12 sm:px-6">
    <nav class="flex flex-wrap items-center gap-2 font-mono text-xs font-bold uppercase text-[#4E140E]">
      <router-link to="/categories" class="hover:text-[#A8362C] hover:underline">Categories</router-link>
      <span>/</span>
      <router-link :to="`/categories/${categoryId}`" class="max-w-full [overflow-wrap:anywhere] hover:text-[#A8362C] hover:underline">
        {{ categoryName || 'Category' }}
      </router-link>
      <span>/</span>
      <span>Create</span>
    </nav>

    <div class="card-poster relative mt-4 overflow-hidden p-6 sm:p-8">
      <div
        class="street-tape pointer-events-none absolute -top-2 right-8 h-5 w-20 rotate-2 rounded-full"
        aria-hidden="true"
      />

      <span class="inline-block rounded-full border border-[#240A07] bg-[#A3D842] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[#240A07]">
        NEW SUBCATEGORY
      </span>
      <h1 class="mt-2 font-display text-3xl font-extrabold text-[#240A07]">
        Create Subcategory
      </h1>
      <p class="mt-1.5 text-sm font-medium text-[#4E140E] [overflow-wrap:anywhere]">
        Adding inside <strong class="text-[#240A07]">{{ categoryName || 'selected category' }}</strong>.
      </p>

      <form class="mt-6 space-y-5" novalidate @submit.prevent="handleSubmit">
        <div>
          <label for="subcat-name" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[#240A07]">
            Subcategory Name
          </label>
          <input
            id="subcat-name"
            v-model.trim="name"
            type="text"
            maxlength="60"
            placeholder="e.g. Sci-Fi, Espresso, Indie"
            class="input-street"
            required
          />
          <p v-if="fieldError" class="mt-1.5 font-mono text-xs font-bold text-[#A8362C]">
            {{ fieldError }}
          </p>
        </div>

        <div
          v-if="serverError"
          class="rounded-[20px] border-2 border-[#240A07] bg-[#FBE2DF] p-3.5 text-sm font-bold text-[#240A07] [overflow-wrap:anywhere]"
        >
          {{ serverError }}
        </div>

        <div class="flex flex-wrap items-center gap-3 pt-2">
          <button
            type="submit"
            :disabled="submitting"
            class="btn-street bg-[#A3D842] px-6 py-3 text-sm text-[#240A07] hover:bg-[#8FC837]"
          >
            <Plus class="h-4 w-4" />
            <span>{{ submitting ? 'Creating...' : 'Create Subcategory' }}</span>
          </button>

          <router-link :to="`/categories/${categoryId}`" class="btn-street bg-[#FFFBFB] px-5 py-3 text-sm text-[#240A07]">
            Cancel
          </router-link>
        </div>
      </form>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { Plus } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { toast } from '@/store/toastStore';

const route = useRoute();
const router = useRouter();
const categoryId = computed(() => String(route.params.category_id));

const categoryName = ref('');
const name = ref('');
const fieldError = ref('');
const serverError = ref('');
const submitting = ref(false);

onMounted(async () => {
  try {
    const { data } = await api.get(`/categories/${categoryId.value}`);
    categoryName.value = data?.name || '';
  } catch {
    categoryName.value = '';
  }
});

async function handleSubmit() {
  fieldError.value = '';
  serverError.value = '';

  if (name.value.length < 2) {
    fieldError.value = 'Subcategory name must be at least 2 characters.';
    return;
  }

  submitting.value = true;
  try {
    const { data } = await api.post('/subcategories', {
      name: name.value,
      category_id: categoryId.value,
    });
    toast.success(`Subcategory "${data.name}" created.`);
    router.push(`/categories/${categoryId.value}/${data.id}`);
  } catch (err) {
    serverError.value = extractApiError(err, 'Could not create subcategory.');
  } finally {
    submitting.value = false;
  }
}
</script>
