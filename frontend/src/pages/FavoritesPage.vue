<template>
  <section class="mx-auto max-w-7xl px-5 py-12 sm:px-8 sm:py-16 lg:px-10">
    <div class="flex flex-wrap items-end justify-between gap-4 border-b-2 border-[#240A07] pb-6">
      <div>
        <span class="inline-block rounded-full border border-[#240A07] bg-[#A3D842] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[#240A07]">
          SAVED ITEMS
        </span>
        <h1 class="mt-3 font-display text-3xl font-extrabold text-[#240A07] sm:text-5xl">
          Favorites
        </h1>
      </div>

      <router-link
        to="/categories"
        class="btn-street bg-[#FFFBFB] px-5 py-2.5 text-xs text-[#240A07] hover:bg-[#A3D842]"
      >
        <span>Browse Catalog</span>
        <ArrowRight class="h-4 w-4" />
      </router-link>
    </div>

    <!-- Guest Gate -->
    <div
      v-if="!authStore.isAuth.value"
      class="card-poster bg-halftone mx-auto mt-12 max-w-xl p-8 text-center sm:p-12"
    >
      <span class="inline-block rounded-full border border-[#240A07] bg-[#A3D842] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[#240A07]">
        MEMBER ACCESS
      </span>
      <h2 class="mt-3 font-display text-2xl font-extrabold text-[#240A07]">
        Sign In to Save Favorites
      </h2>
      <p class="mt-2 text-sm font-medium text-[#4E140E]">
        Bookmark anything you want to remember, compare, or rate later.
      </p>
      <div class="mt-6 flex flex-wrap justify-center gap-3">
        <router-link to="/login" class="btn-street bg-[#A3D842] px-6 py-3 text-sm text-[#240A07]">
          Sign In
        </router-link>
        <router-link to="/registration" class="btn-street bg-[#FFFBFB] px-6 py-3 text-sm text-[#240A07]">
          Create Account
        </router-link>
      </div>
    </div>

    <!-- Loading Skeleton -->
    <div v-else-if="loading" class="mt-10 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4">
      <SkeletonCard v-for="n in 4" :key="n" />
    </div>

    <!-- Error -->
    <div v-else-if="errorMsg" class="card-poster mt-10 bg-[#FBE2DF] p-8 text-center">
      <p class="font-display text-xl font-extrabold text-[#240A07]">Could Not Load Favorites</p>
      <p class="mt-2 text-sm text-[#4E140E] [overflow-wrap:anywhere]">{{ errorMsg }}</p>
      <button type="button" class="btn-street mt-4 bg-[#FFFBFB] px-5 py-2 text-sm text-[#240A07]" @click="fetchFavorites">
        Retry
      </button>
    </div>

    <!-- Favorites Grid -->
    <div v-else-if="favorites.length > 0" class="mt-10 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4">
      <ItemCard
        v-for="item in favorites"
        :key="item.id"
        :item="item"
        :show-favorite="true"
        :favorited="true"
        @toggle-favorite="handleUnfavorite"
      />
    </div>

    <!-- Empty Favorites -->
    <div v-else class="card-poster bg-halftone mt-8 flex flex-col items-center gap-3 p-12 text-center">
      <HeartOff class="h-10 w-10 text-[#A8362C]" />
      <h2 class="font-display text-2xl font-extrabold text-[#240A07]">No Favorites Yet</h2>
      <p class="max-w-md text-sm text-[#4E140E]">
        Tap the Save button on any item page to keep it in your favorites list.
      </p>
      <router-link to="/search" class="btn-street mt-2 bg-[#A3D842] px-5 py-2.5 text-sm text-[#240A07]">
        Explore All
      </router-link>
    </div>
  </section>
</template>

<script setup>
import { onMounted, ref, watch } from 'vue';
import { ArrowRight, HeartOff } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import ItemCard from '@/components/ItemCard.vue';
import SkeletonCard from '@/components/SkeletonCard.vue';

const favorites = ref([]);
const loading = ref(false);
const errorMsg = ref('');

async function fetchFavorites() {
  if (!authStore.isAuth.value) return;
  loading.value = true;
  errorMsg.value = '';
  try {
    const { data } = await api.get('/favorites');
    favorites.value = Array.isArray(data) ? data : [];
  } catch (err) {
    errorMsg.value = extractApiError(err, 'Failed to load favorites.');
  } finally {
    loading.value = false;
  }
}

async function handleUnfavorite(item) {
  const prev = [...favorites.value];
  favorites.value = favorites.value.filter((f) => f.id !== item.id);
  try {
    await api.post(`/items/${item.id}/favorite`);
    toast.info(`Removed "${item.title}" from favorites.`);
  } catch (err) {
    favorites.value = prev;
    toast.error(extractApiError(err, 'Failed to update favorite.'));
  }
}

watch(
  () => authStore.isAuth.value,
  (loggedIn) => {
    if (loggedIn) fetchFavorites();
    else favorites.value = [];
  }
);

onMounted(() => {
  if (authStore.isAuth.value) fetchFavorites();
});
</script>
