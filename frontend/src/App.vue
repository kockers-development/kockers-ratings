<template>
  <div class="relative z-10 min-h-screen flex flex-col">
    <!-- Subtle Concrete / Paper Grain Overlay -->
    <div class="grunge-grain" aria-hidden="true" />

    <!-- Tier-Synced Paint-Wipe Route Transition Overlay -->
    <Transition name="paint-wipe">
      <div
        v-if="showWipe"
        class="pointer-events-none fixed inset-0 z-50 border-y-4 border-[var(--tier-ink)] bg-[var(--tier-accent)]"
        aria-hidden="true"
      />
    </Transition>

    <Header />

    <main class="flex-1">
      <router-view v-slot="{ Component, route }">
        <Transition name="page-fade" mode="out-in">
          <component :is="Component" :key="route.fullPath" />
        </Transition>
      </router-view>
    </main>

    <footer
      class="mt-24 border-t-2 border-[var(--tier-ink)] py-10 transition-colors duration-500"
      :class="colorStore.isDynamic ? 'backdrop-blur-md' : ''"
      :style="{ backgroundColor: footerBg }"
    >
      <div class="mx-auto flex max-w-7xl flex-col items-start justify-between gap-6 px-5 sm:flex-row sm:items-center sm:px-8 lg:px-10">
        <div class="flex items-center gap-3">
          <BrandLogo class="h-8 w-8 shrink-0" />
          <div>
            <p class="font-display text-base font-extrabold text-[var(--tier-ink)] transition-colors duration-500">
              KOCKERS RATINGS
            </p>
            <p class="font-mono text-[11px] font-bold uppercase text-[var(--tier-muted)] transition-colors duration-500">
              RATE ANYTHING // WEIGHTED 25-PT SCALE
            </p>
          </div>
        </div>

        <nav class="flex flex-wrap items-center gap-4 font-mono text-xs font-bold uppercase text-[var(--tier-ink)]" aria-label="Footer navigation">
          <router-link to="/" class="transition-colors hover:text-[var(--tier-logo)] hover:underline">Home</router-link>
          <router-link to="/categories" class="transition-colors hover:text-[var(--tier-logo)] hover:underline">Catalog</router-link>
          <router-link to="/search" class="transition-colors hover:text-[var(--tier-logo)] hover:underline">Search</router-link>
          <router-link to="/favorites" class="transition-colors hover:text-[var(--tier-logo)] hover:underline">Favorites</router-link>
        </nav>
      </div>
    </footer>

    <ToastStack />
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import { authStore } from '@/store/authStore';
import { colorStore } from '@/store/colorStore';
import { hexToRgba } from '@/utils/colors';
import BrandLogo from '@/components/BrandLogo.vue';
import Header from '@/components/Header.vue';
import ToastStack from '@/components/ToastStack.vue';

const router = useRouter();
const showWipe = ref(false);
let wipeTimer = null;

const footerBg = computed(() =>
  colorStore.isDynamic ? hexToRgba(colorStore.lightColor, 0.82) : '#FAF3EE'
);

router.beforeResolve((to, from) => {
  if (!from.name || to.path === from.path) return;
  if (typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    return;
  }
  if (wipeTimer) clearTimeout(wipeTimer);
  showWipe.value = true;
  wipeTimer = setTimeout(() => {
    showWipe.value = false;
  }, 380);
});

onMounted(() => {
  authStore.init();
});
</script>
