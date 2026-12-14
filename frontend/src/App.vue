<template>
  <div class="relative z-10 flex min-h-screen flex-col">
    <!-- Subtle Concrete / Paper Grain Overlay -->
    <div class="grunge-grain" aria-hidden="true" />

    <!-- Tier-Synced Paint-Wipe Route Transition Overlay -->
    <Transition name="paint-wipe">
      <div
        v-if="showWipe"
        class="pointer-events-none fixed inset-0 z-50 border-y-4 border-[var(--kr-outline)] bg-[var(--tier-accent)]"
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

    <!-- Premium Street Colophon Footer -->
    <footer
      class="relative mt-24 overflow-hidden border-t-2 border-[var(--kr-outline)] py-12 transition-colors duration-500"
      :class="colorStore.isDynamic ? 'backdrop-blur-md' : ''"
      :style="{ backgroundColor: footerBg }"
    >
      <!-- Giant Translucent Typography Watermark -->
      <div
        class="pointer-events-none absolute inset-x-0 -bottom-5 flex select-none justify-center overflow-hidden"
        aria-hidden="true"
      >
        <span
          class="font-display text-[clamp(4.5rem,17vw,11.5rem)] font-extrabold uppercase leading-[0.82] tracking-tighter transition-colors duration-500"
          :class="isPosterFooter ? 'text-[#FF4D8D]/20' : 'text-[var(--tier-ink)]/[0.045]'"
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
    </footer>

    <ToastStack />
    <ClickSparkLayer />
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import { authStore } from '@/store/authStore';
import { colorStore, refreshActiveTheme } from '@/store/colorStore';
import { themeStore } from '@/store/themeStore';
import { t } from '@/i18n';
import { usePerformanceTier } from '@/composables/usePerformanceTier';
import { hexToRgba } from '@/utils/colors';
import BrandLogo from '@/components/BrandLogo.vue';
import ClickSparkLayer from '@/components/fx/ClickSparkLayer.vue';
import Header from '@/components/Header.vue';
import ToastStack from '@/components/ToastStack.vue';

const router = useRouter();
const { canAnimate } = usePerformanceTier();
const showWipe = ref(false);
let wipeTimer = null;

const footerLinks = computed(() => [
  { label: t('nav.home'), to: '/' },
  { label: t('nav.catalog'), to: '/categories' },
  { label: t('nav.search'), to: '/search' },
  { label: t('nav.favorites'), to: '/favorites' },
]);

const isPosterFooter = computed(() => !colorStore.isDynamic);

const footerBg = computed(() => {
  if (colorStore.isDynamic) {
    return hexToRgba(colorStore.lightColor, 0.84);
  }
  return themeStore.isDark.value ? '#07102B' : '#133EC2';
});

router.beforeResolve((to, from) => {
  if (!from.name || to.path === from.path) return;
  if (!canAnimate.value) return;
  if (wipeTimer) clearTimeout(wipeTimer);
  showWipe.value = true;
  wipeTimer = setTimeout(() => {
    showWipe.value = false;
  }, 380);
});

onMounted(() => {
  refreshActiveTheme();
  authStore.init();
});

onUnmounted(() => {
  if (wipeTimer) {
    clearTimeout(wipeTimer);
    wipeTimer = null;
  }
});
</script>
