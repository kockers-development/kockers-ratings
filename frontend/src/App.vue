<template>
  <div class="relative z-10 flex min-h-screen flex-col">
    <!-- Subtle Concrete / Paper Grain Overlay -->
    <div class="grunge-grain" aria-hidden="true" />

    <div @click.capture="handleHeaderNavigationClick">
      <Header />
    </div>

    <main class="flex-1">
      <CrashFallbackScreen
        v-if="crashStore.hasCrash"
        @retry="handleCrashRetry"
        @go-home="handleCrashHome"
      />
      <router-view v-else v-slot="{ Component, route: activeRoute }">
        <Transition name="page-fade" mode="out-in">
          <component :is="Component" :key="`${activeRoute.path}:${crashRetryCount}`" />
        </Transition>
      </router-view>
    </main>

    <!-- Premium Street Colophon Footer -->
    <footer
      class="relative mt-24 overflow-hidden border-t-2 border-[var(--kr-outline)] pb-16 pt-12 transition-colors duration-500 sm:pb-16 sm:pt-12"
      :class="isPosterFooter ? 'poster-footer-bg' : 'backdrop-blur-md'"
      :style="colorStore.isDynamic ? { backgroundColor: footerBg } : undefined"
    >
      <!-- Poster Paper Distress & Fold Creases -->
      <div
        v-if="isPosterFooter"
        class="poster-distress opacity-30"
        aria-hidden="true"
      />
      <div
        v-if="isPosterFooter"
        class="poster-fold-line left-1/2 hidden -translate-x-1/2 lg:block"
        aria-hidden="true"
      />
      <div
        v-if="isPosterFooter"
        class="poster-fold-line-h top-1/2 -translate-y-1/2"
        aria-hidden="true"
      />

      <!-- Giant Translucent Typography Watermark -->
      <div
        class="pointer-events-none absolute inset-x-0 -bottom-5 flex select-none justify-center overflow-hidden"
        aria-hidden="true"
      >
        <span
          class="font-display text-[clamp(4.5rem,17vw,11.5rem)] font-extrabold uppercase leading-[0.82] tracking-tighter transition-colors duration-500"
          :class="isPosterFooter ? 'text-white/[0.04]' : 'text-[var(--tier-ink)]/[0.045]'"
        >
          KOCKERS
        </span>
      </div>

      <div class="relative z-10 mx-auto flex max-w-7xl flex-col items-start justify-between gap-6 px-5 sm:flex-row sm:items-center sm:px-8 lg:px-10">
        <div class="flex items-center gap-3.5">
          <BrandLogo class="h-9 w-9 shrink-0" />
          <div class="min-w-0">
            <div class="flex flex-wrap items-center gap-2">
              <p
                class="font-display text-base font-extrabold tracking-tight transition-colors duration-500"
                :class="isPosterFooter ? 'text-white' : 'text-[var(--tier-ink)]'"
              >
                KOCKERS
              </p>
              <span
                class="rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider transition-colors duration-500"
                :class="
                  isPosterFooter
                    ? 'border-[#0B1536] bg-[var(--tier-accent)] text-[#0B1536]'
                    : 'border-[var(--kr-outline)] bg-[var(--kr-shadow)] text-[var(--tier-accent)]'
                "
              >
                RATINGS
              </span>
              <GraffitiArt
                kind="star"
                color="var(--tier-accent)"
                class="h-5 w-5 shrink-0 rotate-6"
              />
            </div>
            <p
              class="mt-1 font-mono text-[11px] font-bold uppercase tracking-[0.14em] transition-colors duration-500"
              :class="isPosterFooter ? 'text-white/80' : 'text-[var(--tier-muted)]'"
            >
              {{ t('footer.tagline') }}
            </p>
          </div>
        </div>

        <nav
          class="flex flex-wrap items-center gap-1.5 font-mono text-xs font-bold uppercase"
          :class="isPosterFooter ? 'text-white' : 'text-[var(--tier-ink)]'"
          :aria-label="t('nav.footerNav')"
        >
          <router-link
            v-for="link in footerLinks"
            :key="link.to"
            :to="link.to"
            class="rounded-full border border-transparent px-3.5 py-1.5 transition-all"
            :class="
              isPosterFooter
                ? 'hover:border-[#0B1536] hover:bg-[var(--tier-accent)] hover:text-[#0B1536]'
                : 'hover:border-[var(--kr-outline)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]'
            "
          >
            {{ link.label }}
          </router-link>
        </nav>
      </div>

      <!-- Bottom-Right Footer Zine Stencil Stamp -->
      <div
        class="pointer-events-none absolute bottom-2.5 right-5 z-10 max-w-[calc(100%-2.5rem)] opacity-45 sm:right-6"
        :class="isPosterFooter ? 'text-white' : 'text-[var(--tier-ink)]'"
        aria-hidden="true"
      >
        <GraffitiArt kind="stencil-stamp" />
      </div>
    </footer>

    <ToastStack />
    <ClickSparkLayer />
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { authStore } from '@/store/authStore';
import { colorStore, refreshActiveTheme } from '@/store/colorStore';
import { crashStore, resetCrash } from '@/store/crashStore';
import { t } from '@/i18n';
import { hexToRgba } from '@/utils/colors';
import { isWrappedAvailable } from '@/utils/wrappedAvailability';
import { useGlobalHotkeys } from '@/composables/useHotkeys';
import BrandLogo from '@/components/BrandLogo.vue';
import CrashFallbackScreen from '@/components/CrashFallbackScreen.vue';
import ClickSparkLayer from '@/components/fx/ClickSparkLayer.vue';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import Header from '@/components/Header.vue';
import ToastStack from '@/components/ToastStack.vue';

const route = useRoute();
const router = useRouter();
const crashRetryCount = ref(0);

function handleCrashRetry() {
  crashRetryCount.value += 1;
  resetCrash();
}

function handleCrashHome() {
  resetCrash();
  if (route.path === '/') {
    crashRetryCount.value += 1;
  } else {
    router.push('/');
  }
}

function handleHeaderNavigationClick(event) {
  if (!crashStore.hasCrash) return;
  if (event?.target?.closest?.('a[href]')) {
    crashRetryCount.value += 1;
    resetCrash();
  }
}

watch(
  () => route.fullPath,
  () => {
    if (crashStore.hasCrash) {
      resetCrash();
    }
  }
);

const wrappedOpen = isWrappedAvailable();

const footerLinks = computed(() => [
  { label: t('nav.home'), to: '/' },
  { label: t('nav.catalog'), to: '/categories' },
  { label: t('nav.seasons'), to: '/seasons' },
  ...(wrappedOpen ? [{ label: t('nav.wrapped'), to: '/wrapped' }] : []),
  { label: t('nav.search'), to: '/search' },
  { label: t('nav.feed'), to: '/feed' },
  { label: t('nav.collections'), to: '/collections' },
  { label: t('nav.compare'), to: '/compare' },
  { label: t('nav.favorites'), to: '/favorites' },
]);

useGlobalHotkeys({
  onFocusSearch: async () => {
    if (route.name !== 'search') {
      await router.push('/search');
      await nextTick();
    }
    setTimeout(() => {
      const input = document.querySelector('input[type="search"], #search-query-input, main input[type="text"]');
      if (input && typeof input.focus === 'function') {
        input.focus();
        input.select?.();
      }
    }, 60);
  },
});

const isPosterFooter = computed(() => !colorStore.isDynamic);

const footerBg = computed(() =>
  colorStore.isDynamic ? hexToRgba(colorStore.lightColor, 0.84) : undefined
);

onMounted(() => {
  refreshActiveTheme();
  authStore.init();
});
</script>
