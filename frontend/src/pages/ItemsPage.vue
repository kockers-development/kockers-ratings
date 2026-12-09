<template>
  <section class="mx-auto max-w-7xl px-5 py-12 sm:px-8 sm:py-16 lg:px-10">
    <!-- Breadcrumbs -->
    <nav class="flex flex-wrap items-center gap-2 font-mono text-xs font-bold uppercase text-[#4E140E]" aria-label="Breadcrumb">
      <router-link to="/" class="hover:text-[#A8362C] hover:underline">Home</router-link>
      <span>/</span>
      <router-link to="/categories" class="hover:text-[#A8362C] hover:underline">Categories</router-link>
      <span>/</span>
      <router-link :to="`/categories/${categoryId}`" class="max-w-full [overflow-wrap:anywhere] hover:text-[#A8362C] hover:underline">
        {{ subcategory?.category?.name || 'Category' }}
      </router-link>
      <span>/</span>
      <span class="max-w-full rounded-full border border-[#240A07] bg-[#FAF3EE] px-2.5 py-0.5 text-[#240A07] [overflow-wrap:anywhere]">
        {{ subcategory?.name || 'Loading...' }}
      </span>
    </nav>

    <!-- Header -->
    <div class="mt-5 flex flex-wrap items-end justify-between gap-4 border-b-2 border-[#240A07] pb-7">
      <div class="min-w-0 max-w-full">
        <span class="inline-block rounded-full border border-[#240A07] bg-[#A3D842] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[#240A07]">
          CATALOG
        </span>
        <h1 class="mt-3 font-display text-3xl font-extrabold text-[#240A07] [overflow-wrap:anywhere] sm:text-5xl">
          {{ subcategory?.name || 'Items' }}
        </h1>
        <p class="mt-1.5 font-mono text-xs font-bold uppercase text-[#4E140E]">
          {{ items.length }} {{ items.length === 1 ? 'ITEM' : 'ITEMS' }} LISTED
        </p>
      </div>

      <router-link
        v-if="authStore.isAuth.value"
        :to="`/categories/${categoryId}/${subcategoryId}/create`"
        class="btn-street bg-[#A3D842] px-6 py-3 text-sm text-[#240A07] hover:bg-[#8FC837]"
      >
        <Plus class="h-4 w-4" />
        <span>Add Item</span>
      </router-link>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="mt-10 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4">
      <SkeletonCard v-for="n in 8" :key="n" />
    </div>

    <!-- Error -->
    <div v-else-if="errorMsg" class="card-poster mt-10 bg-[#FBE2DF] p-8 text-center">
      <p class="font-display text-xl font-extrabold text-[#240A07]">Failed to Load Objects</p>
      <p class="mt-2 max-w-full text-sm text-[#4E140E] [overflow-wrap:anywhere]">{{ errorMsg }}</p>
      <button type="button" class="btn-street mt-4 bg-[#FFFBFB] px-5 py-2 text-sm text-[#240A07]" @click="fetchItems">
        Retry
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
      <h2 class="font-display text-2xl font-extrabold text-[#240A07]">Nothing Here Yet</h2>
      <p class="w-full max-w-md text-sm text-[#4E140E] [overflow-wrap:anywhere]">
        Be the first to add an item with a cover photo and open ratings for {{ subcategory?.name || 'this subcategory' }}.
      </p>
      <router-link
        v-if="authStore.isAuth.value"
        :to="`/categories/${categoryId}/${subcategoryId}/create`"
        class="btn-street mt-2 bg-[#A3D842] px-5 py-2.5 text-sm text-[#240A07]"
      >
        Add First Item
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
import ItemCard from '@/components/ItemCard.vue';
import SkeletonCard from '@/components/SkeletonCard.vue';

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
    errorMsg.value = extractApiError(err, 'Unable to load subcategory objects.');
  } finally {
    loading.value = false;
  }
}

watch(subcategoryId, fetchItems);
onMounted(fetchItems);
</script>
