<template>
  <section class="mx-auto max-w-7xl px-5 py-12 sm:px-8 sm:py-16 lg:px-10">
    <!-- Premium Street Editorial Header -->
    <div class="relative overflow-hidden rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[5px_5px_0px_var(--kr-shadow)] sm:p-8">
      <div class="bg-halftone pointer-events-none absolute inset-0 opacity-35" aria-hidden="true" />
      <!-- Translucent Stencil Watermark -->
      <span
        class="pointer-events-none absolute right-6 top-1/2 z-0 -translate-y-1/2 select-none font-display text-[6rem] font-extrabold leading-none tracking-tighter text-[var(--tier-ink)] opacity-[0.06] dark:opacity-[0.09] sm:right-10 sm:text-[8.5rem]"
        aria-hidden="true"
      >
        FAV
      </span>
      <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
      <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />
      <div class="relative z-10 flex flex-wrap items-end justify-between gap-4">
        <div class="min-w-0">
          <div class="flex flex-wrap items-center gap-2.5">
            <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
              {{ t('favorites.badge') }}
            </span>
            <span
              v-if="authStore.isAuth.value && !loading"
              class="inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-ink)]"
            >
              <CountUpScore :value="favorites.length" :decimals="0" /> {{ t('favorites.savedSuffix') }}
            </span>
          </div>
          <div class="mt-3 inline-flex max-w-full flex-col items-start">
            <KineticText
              :text="t('favorites.title')"
              tag="h1"
              mode="rise"
              class="font-display text-3xl font-extrabold text-[var(--tier-ink)] sm:text-5xl"
            />
            <GraffitiArt
              kind="underline"
              color="var(--tier-accent)"
              class="mt-1.5 h-3.5 w-full max-w-[240px]"
            />
          </div>
        </div>

        <router-link
          to="/categories"
          class="btn-street bg-[var(--kr-surface)] px-5 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
        >
          <span>{{ t('favorites.browseCatalog') }}</span>
          <ArrowRight class="h-4 w-4" />
        </router-link>
      </div>
    </div>

    <!-- Guest Gate -->
    <div
      v-if="!authStore.isAuth.value"
      class="card-poster bg-halftone mx-auto mt-12 max-w-xl p-8 text-center sm:p-12"
    >
      <span class="inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)]">
        {{ t('favorites.memberAccess') }}
      </span>
      <h2 class="mt-3 font-display text-2xl font-extrabold text-[var(--tier-ink)]">
        {{ t('favorites.guestTitle') }}
      </h2>
      <p class="mt-2 text-sm font-medium text-[var(--tier-muted)]">
        {{ t('favorites.guestDesc') }}
      </p>
      <div class="mt-6 flex flex-wrap justify-center gap-3">
        <router-link
          to="/login"
          class="btn-street bg-[var(--tier-accent)] px-6 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
        >
          {{ t('favorites.signIn') }}
        </router-link>
        <router-link
          to="/registration"
          class="btn-street bg-[var(--kr-surface)] px-6 py-3 text-sm text-[var(--tier-ink)] hover:bg-[var(--kr-surface-soft)]"
        >
          {{ t('favorites.createAccount') }}
        </router-link>
      </div>
    </div>

    <!-- Loading Skeleton -->
    <div v-else-if="loading" class="mt-10 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4">
      <SkeletonCard v-for="n in 4" :key="n" />
    </div>

    <!-- Error -->
    <div v-else-if="errorMsg" class="card-poster mt-10 bg-[var(--kr-danger-bg)] p-8 text-center">
      <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">{{ t('favorites.failedTitle') }}</p>
      <p class="mt-2 text-sm text-[var(--tier-muted)] [overflow-wrap:anywhere]">{{ errorMsg }}</p>
      <button
        type="button"
        class="btn-street mt-4 bg-[var(--kr-surface)] px-5 py-2 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
        @click="fetchFavorites"
      >
        {{ t('common.retry') }}
      </button>
    </div>

    <!-- Favorites Grid -->
    <ScrollReveal
      v-else-if="favorites.length > 0"
      :y="22"
      class="mt-10 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4"
    >
      <ItemCard
        v-for="item in favorites"
        :key="item.id"
        :item="item"
        :show-favorite="true"
        :favorited="true"
        @toggle-favorite="handleUnfavorite"
      />
    </ScrollReveal>

    <!-- Empty Favorites -->
    <div v-else class="card-poster bg-halftone relative mt-8 flex flex-col items-center gap-3 p-12 text-center">
      <HeartOff class="h-10 w-10 text-[var(--kr-crimson)]" />
      <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">{{ t('favorites.emptyTitle') }}</h2>
      <p class="max-w-md text-sm text-[var(--tier-muted)]">
        {{ t('favorites.emptyDesc') }}
      </p>
      <router-link
        to="/search"
        class="btn-street mt-2 bg-[var(--tier-accent)] px-5 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
      >
        {{ t('favorites.exploreAll') }}
      </router-link>
      <div
        class="pointer-events-none mt-4 max-w-full text-[var(--tier-ink)] opacity-50 sm:absolute sm:bottom-4 sm:right-5 sm:mt-0"
        aria-hidden="true"
      >
        <GraffitiArt kind="stencil-stamp" />
      </div>
    </div>
  </section>
</template>

<script setup>
import { onMounted, ref, watch } from 'vue';
import { ArrowRight, HeartOff } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { t } from '@/i18n';
import { safePathSegment } from '@/utils/urlSafety';
import ItemCard from '@/components/ItemCard.vue';
import SkeletonCard from '@/components/SkeletonCard.vue';
import CountUpScore from '@/components/fx/CountUpScore.vue';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import KineticText from '@/components/fx/KineticText.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';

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
    errorMsg.value = extractApiError(err, t('errors.loadFavorites'));
  } finally {
    loading.value = false;
  }
}

async function handleUnfavorite(item) {
  const prev = [...favorites.value];
  favorites.value = favorites.value.filter((f) => f.id !== item.id);
  try {
    await api.post(`/items/${safePathSegment(item.id)}/favorite`);
    toast.info(t('toast.removedFavorite', { title: item.title }));
  } catch (err) {
    favorites.value = prev;
    toast.error(extractApiError(err, t('errors.updateFavorite')));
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
