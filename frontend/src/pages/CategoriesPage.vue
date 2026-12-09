<template>
  <section class="mx-auto max-w-7xl px-5 py-12 sm:px-8 sm:py-16 lg:px-10">
    <!-- Directory Header -->
    <div class="flex flex-wrap items-end justify-between gap-5 border-b-2 border-[#240A07] pb-7">
      <div>
        <span class="inline-block rounded-full border border-[#240A07] bg-[#A3D842] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[#240A07]">
          DIRECTORY // 01
        </span>
        <h1 class="mt-3 font-display text-3xl font-extrabold text-[#240A07] sm:text-5xl">
          Categories
        </h1>
        <p class="mt-2.5 max-w-xl text-sm font-medium leading-relaxed text-[#4E140E] sm:text-base">
          Browse any topic — movies, music, food, games, places, gadgets, or anything else — or start your own category.
        </p>
      </div>

      <router-link
        v-if="authStore.isAuth.value"
        to="/categories/create"
        class="btn-street bg-[#A3D842] px-6 py-3 text-sm text-[#240A07] hover:bg-[#8FC837]"
      >
        <Plus class="h-4 w-4" />
        <span>New Category</span>
      </router-link>
    </div>

    <!-- Loading Skeletons -->
    <div v-if="loading" class="mt-10 grid gap-7 sm:grid-cols-2 lg:grid-cols-3">
      <div
        v-for="n in 6"
        :key="n"
        class="h-44 animate-pulse rounded-[24px] border-2 border-[#240A07]/20 bg-[#FAF3EE]"
      />
    </div>

    <!-- Error State -->
    <div v-else-if="errorMsg" class="card-poster mt-10 bg-[#FBE2DF] p-10 text-center">
      <p class="font-display text-xl font-extrabold text-[#240A07]">Failed to Load Categories</p>
      <p class="mt-2 text-sm text-[#4E140E] [overflow-wrap:anywhere]">{{ errorMsg }}</p>
      <button type="button" class="btn-street mt-5 bg-[#FFFBFB] px-6 py-2.5 text-sm text-[#240A07]" @click="fetchCategories">
        Retry
      </button>
    </div>

    <!-- Category Cards Grid -->
    <div v-else-if="categories.length > 0" class="mt-10 grid gap-7 sm:grid-cols-2 lg:grid-cols-3">
      <router-link
        v-for="(cat, idx) in categories"
        :key="cat.id"
        :to="`/categories/${cat.id}`"
        class="card-poster group relative flex min-w-0 flex-row overflow-visible"
      >
        <div
          class="street-tape pointer-events-none absolute -top-2.5 left-8 z-20 h-5 w-16 -rotate-2 rounded-full"
          aria-hidden="true"
        />

        <!-- Left Card Body -->
        <div class="flex min-w-0 flex-1 flex-col justify-between p-6 sm:p-7">
          <div class="flex items-start justify-between gap-3">
            <span
              class="inline-flex h-11 w-11 items-center justify-center rounded-full border-2 border-[#240A07] bg-[#FAF3EE] font-mono text-sm font-bold text-[#240A07] shadow-[2px_2px_0px_#240A07] transition-colors group-hover:bg-[#A3D842]"
            >
              {{ String(idx + 1).padStart(2, '0') }}
            </span>

            <span class="flex h-9 w-9 items-center justify-center rounded-full border-2 border-[#240A07]/25 bg-[#FAF3EE] transition-all group-hover:border-[#240A07] group-hover:bg-[#A3D842]">
              <ArrowUpRight class="h-4 w-4 text-[#240A07] transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
            </span>
          </div>

          <div class="mt-7 min-w-0">
            <h2 class="font-display text-2xl font-extrabold text-[#240A07] transition-colors [overflow-wrap:anywhere] group-hover:text-[#A8362C]">
              {{ cat.name }}
            </h2>
            <div class="mt-4 flex flex-wrap gap-2">
              <span class="rounded-full border border-[#240A07] bg-[#FAF3EE] px-3 py-1 font-mono text-[10px] font-bold uppercase text-[#240A07]">
                {{ cat.subcategories_count ?? 0 }} {{ Number(cat.subcategories_count) === 1 ? 'SUBCATEGORY' : 'SUBCATEGORIES' }}
              </span>
              <span class="rounded-full border border-[#240A07] bg-[#A3D842]/55 px-3 py-1 font-mono text-[10px] font-bold uppercase text-[#240A07]">
                {{ cat.items_count ?? 0 }} {{ Number(cat.items_count) === 1 ? 'ITEM' : 'ITEMS' }}
              </span>
            </div>
          </div>
        </div>

        <!-- Right Neutral Cream Spine -->
        <div
          class="relative flex w-8 shrink-0 flex-col items-center justify-between overflow-hidden rounded-r-[22px] border-l-2 border-[#240A07] bg-[#FAF3EE] py-4 text-[#4E140E] transition-colors duration-200 select-none group-hover:bg-[#A3D842] group-hover:text-[#240A07]"
          aria-hidden="true"
        >
          <span class="font-display text-[11px] font-extrabold leading-none">K</span>
          <span class="writing-vertical font-mono text-[9px] font-bold uppercase tracking-[0.2em]">
            CAT {{ String(idx + 1).padStart(2, '0') }}
          </span>
        </div>
      </router-link>
    </div>

    <!-- Empty State -->
    <div v-else class="card-poster bg-halftone mt-8 p-12 text-center">
      <FolderOpen class="mx-auto h-10 w-10 text-[#A8362C]" />
      <h2 class="mt-3 font-display text-2xl font-extrabold text-[#240A07]">No Categories Yet</h2>
      <p class="mt-2 text-sm text-[#4E140E]">Get started by creating the very first category.</p>
      <router-link
        v-if="authStore.isAuth.value"
        to="/categories/create"
        class="btn-street mt-5 bg-[#A3D842] px-5 py-2.5 text-sm text-[#240A07]"
      >
        Create Category
      </router-link>
    </div>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import { ArrowUpRight, FolderOpen, Plus } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';

const categories = ref([]);
const loading = ref(true);
const errorMsg = ref('');

async function fetchCategories() {
  loading.value = true;
  errorMsg.value = '';
  try {
    const { data } = await api.get('/categories');
    categories.value = Array.isArray(data) ? data : [];
  } catch (err) {
    errorMsg.value = extractApiError(err, 'Unable to load categories.');
  } finally {
    loading.value = false;
  }
}

onMounted(fetchCategories);
</script>
