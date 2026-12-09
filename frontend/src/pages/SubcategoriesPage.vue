<template>
  <section class="mx-auto max-w-7xl px-5 py-12 sm:px-8 sm:py-16 lg:px-10">
    <!-- Breadcrumbs -->
    <nav class="flex flex-wrap items-center gap-2 font-mono text-xs font-bold uppercase text-[#4E140E]" aria-label="Breadcrumb">
      <router-link to="/" class="hover:text-[#A8362C] hover:underline">Home</router-link>
      <span>/</span>
      <router-link to="/categories" class="hover:text-[#A8362C] hover:underline">Categories</router-link>
      <span>/</span>
      <span class="max-w-full rounded-full border border-[#240A07] bg-[#FAF3EE] px-2.5 py-0.5 text-[#240A07] [overflow-wrap:anywhere]">
        {{ category?.name || 'Loading...' }}
      </span>
    </nav>

    <!-- Header -->
    <div class="mt-5 flex flex-wrap items-end justify-between gap-4 border-b-2 border-[#240A07] pb-7">
      <div class="min-w-0 max-w-full">
        <span class="inline-block rounded-full border border-[#240A07] bg-[#A3D842] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[#240A07]">
          SUBCATEGORIES
        </span>
        <h1 class="mt-3 font-display text-3xl font-extrabold text-[#240A07] [overflow-wrap:anywhere] sm:text-5xl">
          {{ category?.name || 'Directory' }}
        </h1>
      </div>

      <router-link
        v-if="authStore.isAuth.value"
        :to="`/categories/${categoryId}/create`"
        class="btn-street bg-[#A3D842] px-6 py-3 text-sm text-[#240A07] hover:bg-[#8FC837]"
      >
        <Plus class="h-4 w-4" />
        <span>New Subcategory</span>
      </router-link>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
      <div
        v-for="n in 6"
        :key="n"
        class="h-28 animate-pulse rounded-[24px] border-2 border-[#240A07]/20 bg-[#FAF3EE]"
      />
    </div>

    <!-- Error -->
    <div v-else-if="errorMsg" class="card-poster mt-10 bg-[#FBE2DF] p-8 text-center">
      <p class="font-display text-xl font-extrabold text-[#240A07]">Could Not Load Subcategories</p>
      <p class="mt-2 text-sm text-[#4E140E] [overflow-wrap:anywhere]">{{ errorMsg }}</p>
      <button type="button" class="btn-street mt-4 bg-[#FFFBFB] px-5 py-2 text-sm text-[#240A07]" @click="fetchCategory">
        Retry
      </button>
    </div>

    <!-- Subcategories List -->
    <div v-else-if="subcategories.length > 0" class="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
      <router-link
        v-for="(sub, idx) in subcategories"
        :key="sub.id"
        :to="`/categories/${categoryId}/${sub.id}`"
        class="card-poster group flex min-w-0 items-center justify-between gap-4 p-6"
      >
        <div class="min-w-0">
          <span class="font-mono text-[11px] font-bold uppercase text-[#4E140E]">
            #{{ String(idx + 1).padStart(2, '0') }}
          </span>
          <h2 class="mt-1 truncate font-display text-xl font-extrabold text-[#240A07] group-hover:text-[#A8362C]">
            {{ sub.name }}
          </h2>
          <p class="mt-1.5 font-mono text-xs font-bold text-[#4E140E]">
            {{ sub.items_count ?? 0 }} {{ Number(sub.items_count) === 1 ? 'ITEM' : 'ITEMS' }}
          </p>
        </div>

        <div class="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border-2 border-[#240A07] bg-[#FAF3EE] transition-colors group-hover:bg-[#A3D842]">
          <ArrowRight class="h-4 w-4 text-[#240A07]" />
        </div>
      </router-link>
    </div>

    <!-- Empty -->
    <div v-else class="card-poster bg-halftone mt-8 p-12 text-center">
      <Layers class="mx-auto h-10 w-10 text-[#A8362C]" />
      <h2 class="mt-3 font-display text-2xl font-extrabold text-[#240A07]">No Subcategories Here Yet</h2>
      <p class="mt-2 text-sm text-[#4E140E] [overflow-wrap:anywhere]">
        Create the first subcategory inside {{ category?.name || 'this category' }}.
      </p>
      <router-link
        v-if="authStore.isAuth.value"
        :to="`/categories/${categoryId}/create`"
        class="btn-street mt-5 bg-[#A3D842] px-5 py-2.5 text-sm text-[#240A07]"
      >
        Add Subcategory
      </router-link>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { ArrowRight, Layers, Plus } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';

const route = useRoute();
const categoryId = computed(() => String(route.params.category_id));

const category = ref(null);
const loading = ref(true);
const errorMsg = ref('');

const subcategories = computed(() => category.value?.subcategories || []);

async function fetchCategory() {
  loading.value = true;
  errorMsg.value = '';
  try {
    const { data } = await api.get(`/categories/${categoryId.value}`);
    category.value = data;
  } catch (err) {
    errorMsg.value = extractApiError(err, 'Unable to load category details.');
  } finally {
    loading.value = false;
  }
}

watch(categoryId, fetchCategory);
onMounted(fetchCategory);
</script>
