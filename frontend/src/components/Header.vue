<template>
  <header
    class="sticky top-0 z-40 h-[76px] sm:h-[88px]"
    :class="overPosterHero ? 'header-on-poster' : ''"
    :style="{ '--blur-p': blurP, '--poster-p': posterP }"
  >
    <!-- Progressive blur curtain: no border line, blur fades out below the header -->
    <div v-show="blurP > 0" class="header-blur-curtain" aria-hidden="true">
      <span class="header-blur-layer header-blur-layer-1" />
      <span class="header-blur-layer header-blur-layer-2" />
      <span class="header-blur-layer header-blur-layer-3" />
      <span class="header-blur-layer header-blur-layer-4" />
      <span class="header-blur-layer header-blur-layer-5" />
      <span class="header-blur-layer header-blur-layer-6" />
      <span class="header-blur-tint" :style="pageBlurTintStyle" />
      <span class="header-blur-tint header-blur-tint-poster" :style="posterBlurTintStyle" />
    </div>
    <div class="header-solid" aria-hidden="true" />
    <div class="header-top-line" aria-hidden="true" />

    <div class="relative z-10 mx-auto flex h-full min-w-0 max-w-7xl items-center justify-between gap-2 px-3.5 sm:gap-4 sm:px-8 lg:px-10">
      <!-- Premium Street Masthead Lockup -->
      <MagneticWrap :strength="0.18" :max-offset="4" class="shrink-0">
        <router-link
          to="/"
          class="group flex shrink-0 items-center gap-2 focus:outline-none sm:gap-2.5"
        >
          <BrandLogo class="h-8 w-8 shrink-0 transition-transform duration-200 group-hover:-rotate-3 sm:h-9 sm:w-9" />
          <span
            class="font-display text-base font-extrabold tracking-tight transition-[color,filter] duration-400 ease-out sm:text-lg"
            :class="overPosterHero ? 'text-white drop-shadow-[2px_2px_0px_#08112B]' : 'text-[var(--tier-ink)] drop-shadow-none'"
          >
            Ratings
          </span>
        </router-link>
      </MagneticWrap>

      <!-- Desktop Street Nav Dock with Sliding Pill -->
      <nav
        ref="navRef"
        class="street-nav-dock relative hidden shrink-0 items-center gap-1 lg:flex"
        :aria-label="t('nav.mainNav')"
      >
        <div
          class="nav-pill-indicator left-0 top-0"
          :style="pillStyle"
          aria-hidden="true"
        />
        <router-link
          v-for="(link, idx) in primaryNavLinks"
          :key="link.to"
          :ref="(el) => setNavLinkRef(el, idx)"
          :to="link.to"
          class="relative z-10 inline-flex shrink-0 items-center gap-2 whitespace-nowrap rounded-full px-3.5 py-1.5 text-sm font-bold transition-colors duration-150 xl:px-4"
          :class="
            isActive(link)
              ? 'text-[var(--tier-contrast-ink)]'
              : 'text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
          "
        >
          <component :is="link.icon" class="h-4 w-4 shrink-0" />
          <span>{{ link.label }}</span>
        </router-link>

        <!-- Hub / More Dropdown Trigger -->
        <button
          :ref="setHubBtnRef"
          type="button"
          :aria-expanded="hubOpen"
          aria-haspopup="menu"
          class="relative z-10 inline-flex shrink-0 cursor-pointer items-center gap-1.5 whitespace-nowrap rounded-full px-3.5 py-1.5 text-sm font-bold transition-colors duration-150 xl:px-4"
          :class="
            isHubActive
              ? 'text-[var(--tier-contrast-ink)]'
              : 'text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
          "
          @click="toggleHubMenu"
        >
          <Sparkles class="h-4 w-4 shrink-0" />
          <span>{{ t('nav.more') }}</span>
          <ChevronDown
            class="h-3.5 w-3.5 shrink-0 transition-transform duration-150"
            :class="hubOpen ? 'rotate-180' : ''"
          />
        </button>

        <Transition name="dropdown-pop">
          <div
            v-if="hubOpen"
            ref="hubMenuRef"
            role="menu"
            class="absolute right-0 top-[calc(100%+12px)] z-50 w-72 space-y-1 rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-2 shadow-[6px_6px_0px_var(--kr-shadow)]"
          >
            <router-link
              v-for="item in hubLinks"
              :key="item.to"
              :to="item.to"
              role="menuitem"
              class="flex items-start gap-3 rounded-[20px] border-2 px-3.5 py-2.5 transition-all"
              :class="
                item.match(route)
                  ? 'border-[var(--kr-outline)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                  : 'border-transparent text-[var(--tier-ink)] hover:border-[var(--kr-outline)]/35 hover:bg-[var(--tier-accent-soft)]'
              "
              @click="hubOpen = false"
            >
              <span
                class="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-[var(--kr-outline)]"
                :class="
                  item.match(route)
                    ? 'bg-[var(--kr-surface)] text-[var(--kr-ink)]'
                    : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)]'
                "
              >
                <component :is="item.icon" class="h-4 w-4" />
              </span>
              <span class="min-w-0 flex-1">
                <span class="block font-display text-sm font-extrabold leading-tight">
                  {{ item.label }}
                </span>
                <span
                  class="mt-0.5 block text-[11px] font-medium leading-snug [overflow-wrap:anywhere]"
                  :class="item.match(route) ? 'text-[var(--tier-contrast-ink)]/85' : 'text-[var(--tier-muted)]'"
                >
                  {{ item.desc }}
                </span>
              </span>
            </router-link>
          </div>
        </Transition>
      </nav>

      <!-- Desktop Controls + Auth Actions + Mobile Burger -->
      <div class="flex min-w-0 items-center gap-1.5 sm:gap-3">
        <!-- Language Toggle Pill -->
        <button
          type="button"
          class="btn-street hidden h-9 min-w-[4.25rem] bg-[var(--kr-surface)] px-3 py-1 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)] sm:inline-flex"
          :aria-label="t('common.switchLang')"
          @click="localeStore.toggleLocale()"
        >
          <Languages class="h-3.5 w-3.5 shrink-0" />
          <span class="font-mono font-bold uppercase">{{ localeStore.locale.value }}</span>
        </button>

        <!-- Theme Toggle Pill -->
        <button
          type="button"
          class="btn-street hidden h-9 w-9 bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)] sm:inline-flex"
          :aria-label="t('common.switchTheme')"
          @click="themeStore.toggleTheme()"
        >
          <Sun v-if="themeStore.isDark.value" class="h-4 w-4 transition-transform duration-200" />
          <Moon v-else class="h-4 w-4 transition-transform duration-200" />
        </button>

        <template v-if="authStore.isAuth.value">
          <NotificationBell class="shrink-0" />
          <router-link
            v-if="isModerator"
            to="/moderation"
            class="btn-street hidden h-9 bg-[var(--kr-crimson)] px-3 py-1 text-xs text-white lg:inline-flex"
            :aria-label="t('nav.moderation')"
          >
            <ShieldAlert class="h-4 w-4 shrink-0" />
          </router-link>
          <router-link
            to="/profile"
            class="btn-street h-9 min-w-0 bg-[var(--kr-surface)] px-2 py-1 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)] sm:px-3"
          >
            <img
              :src="avatarSrc"
              :alt="t('nav.profile')"
              class="h-6 w-6 shrink-0 rounded-full border border-[var(--kr-outline)] object-cover"
              @error="avatarFailed = true"
            />
            <span class="max-w-[72px] truncate font-mono text-xs font-bold uppercase min-[390px]:max-w-[96px] sm:max-w-[115px]">
              {{ authStore.user.value?.username || t('nav.profile') }}
            </span>
          </router-link>
        </template>

        <template v-else>
          <router-link
            to="/login"
            class="hidden h-9 items-center whitespace-nowrap rounded-full border-2 border-transparent px-4 text-sm font-bold transition-colors lg:inline-flex"
            :class="
              overPosterHero
                ? 'text-white hover:border-white/70 hover:bg-white/15'
                : 'text-[var(--tier-ink)] hover:border-[var(--kr-outline)] hover:bg-[var(--tier-accent-soft)]'
            "
          >
            {{ t('nav.signIn') }}
          </router-link>
          <router-link
            to="/registration"
            class="btn-street hidden h-9 bg-[var(--tier-accent)] px-5 py-1 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)] lg:inline-flex"
          >
            {{ t('nav.signUp') }}
          </router-link>
        </template>

        <button
          type="button"
          class="btn-street h-9 w-9 shrink-0 bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)] lg:hidden"
          :aria-label="t('nav.openMenu')"
          @click="menuOpen = true"
        >
          <Menu class="h-5 w-5" />
        </button>
      </div>
    </div>

    <BurgerMenu :open="menuOpen" @close="menuOpen = false" />
  </header>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import {
  ChevronDown,
  Flame,
  FolderKanban,
  GitCompareArrows,
  Heart,
  Languages,
  Layers,
  Menu,
  Moon,
  Rss,
  Search,
  ShieldAlert,
  Sparkles,
  Sun,
  Trophy,
} from 'lucide-vue-next';
import { resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { colorStore } from '@/store/colorStore';
import { themeStore } from '@/store/themeStore';
import { hexToRgba } from '@/utils/colors';
import { isWrappedAvailable } from '@/utils/wrappedAvailability';
import { localeStore, t } from '@/i18n';
import BrandLogo from '@/components/BrandLogo.vue';
import BurgerMenu from '@/components/BurgerMenu.vue';
import NotificationBell from '@/components/NotificationBell.vue';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import defaultAvatar from '@/assets/default-profile.png';

const route = useRoute();
const menuOpen = ref(false);
const hubOpen = ref(false);
const navRef = ref(null);
const hubBtnRef = ref(null);
const hubMenuRef = ref(null);
const navLinkEls = [];
const avatarFailed = ref(false);

const pillState = ref({
  x: 0,
  y: 0,
  w: 0,
  h: 0,
  visible: false,
  animate: false,
});

const isModerator = computed(() => {
  const role = authStore.user.value?.role;
  return role === 'admin' || role === 'moderator';
});

const primaryNavLinks = computed(() => [
  { label: t('nav.home'), to: '/', icon: Flame, match: (r) => r.name === 'home' },
  {
    label: t('nav.catalog'),
    to: '/categories',
    icon: FolderKanban,
    match: (r) => r.path.startsWith('/categories'),
  },
  { label: t('nav.seasons'), to: '/seasons', icon: Trophy, match: (r) => r.name === 'seasons' },
  { label: t('nav.search'), to: '/search', icon: Search, match: (r) => r.name === 'search' },
]);

const wrappedOpen = isWrappedAvailable();

const hubLinks = computed(() => {
  const items = [];
  if (wrappedOpen) {
    items.push({
      label: t('nav.wrapped'),
      desc: t('nav.wrappedDesc'),
      to: '/wrapped',
      icon: Sparkles,
      match: (r) => r.name === 'wrapped',
    });
  }
  items.push(
    {
      label: t('nav.feed'),
      desc: t('nav.feedDesc'),
      to: '/feed',
      icon: Rss,
      match: (r) => r.name === 'feed',
    },
    {
      label: t('nav.collections'),
      desc: t('nav.collectionsDesc'),
      to: '/collections',
      icon: Layers,
      match: (r) => r.path.startsWith('/collections'),
    },
    {
      label: t('nav.compareFull'),
      desc: t('nav.compareDesc'),
      to: '/compare',
      icon: GitCompareArrows,
      match: (r) => r.name === 'compare',
    },
    {
      label: t('nav.favorites'),
      desc: t('nav.favoritesDesc'),
      to: '/favorites',
      icon: Heart,
      match: (r) => r.name === 'favorites',
    }
  );
  return items;
});

const isHubActive = computed(() => hubLinks.value.some((link) => link.match(route)));

function toggleHubMenu() {
  hubOpen.value = !hubOpen.value;
}

const avatarSrc = computed(() => {
  const raw = authStore.user.value?.avatar_url;
  if (!avatarFailed.value && raw) {
    return resolveMediaUrl(raw) || defaultAvatar;
  }
  return defaultAvatar;
});

watch(
  () => authStore.user.value?.avatar_url,
  () => {
    avatarFailed.value = false;
  }
);

const blurP = ref(0);
const posterP = ref(route.name === 'home' ? 1 : 0);

const overPosterHero = computed(() => {
  return route.name === 'home' && posterP.value > 0.45;
});

function buildBlurGradient(baseHex) {
  const stops = themeStore.isDark.value
    ? [
        [0, 0.84],
        [15, 0.78],
        [33, 0.66],
        [48, 0.50],
        [57, 0.36],
        [63, 0.25],
        [70, 0.16],
        [76, 0.09],
        [86, 0.03],
        [100, 0],
      ]
    : [
        [0, 0.86],
        [15, 0.80],
        [33, 0.68],
        [48, 0.52],
        [57, 0.38],
        [63, 0.27],
        [70, 0.18],
        [76, 0.10],
        [86, 0.04],
        [100, 0],
      ];
  const gradient = stops
    .map(([pos, alpha]) => `${alpha === 0 ? 'transparent' : hexToRgba(baseHex, alpha)} ${pos}%`)
    .join(', ');
  return { background: `linear-gradient(to bottom, ${gradient})` };
}

const pageBlurTintStyle = computed(() => {
  const baseHex = colorStore.bgColor || (themeStore.isDark.value ? '#0A1330' : '#F3F6FF');
  return buildBlurGradient(baseHex);
});

const posterBlurTintStyle = computed(() => {
  const baseHex = themeStore.isDark.value ? '#0E277A' : '#1646CE';
  return buildBlurGradient(baseHex);
});

function updatePosterProgress() {
  if (route.name !== 'home' || typeof document === 'undefined') {
    posterP.value = 0;
    return;
  }
  const heroEl = document.querySelector('.poster-hero-bg');
  if (!heroEl) {
    posterP.value = window.scrollY < 540 ? 1 : 0;
    return;
  }
  const bottom = heroEl.getBoundingClientRect().bottom;
  // Smoothly crossfade from cobalt poster tint (1) to page tint (0)
  // as the bottom edge of the Hero passes through the header zone (220px -> 48px)
  posterP.value = Math.min(Math.max((bottom - 48) / 172, 0), 1);
}

function onScroll() {
  blurP.value = Math.min(Math.max(window.scrollY / 48, 0), 1);
  updatePosterProgress();
}

const pillStyle = computed(() => ({
  transform: `translate3d(${pillState.value.x}px, ${pillState.value.y}px, 0)`,
  width: `${pillState.value.w}px`,
  height: `${pillState.value.h}px`,
  opacity: pillState.value.visible ? 1 : 0,
  transition: pillState.value.animate ? undefined : 'none',
}));

function setNavLinkRef(el, idx) {
  if (!el) return;
  navLinkEls[idx] = el?.$el || el;
}

function setHubBtnRef(el) {
  hubBtnRef.value = el;
  if (el) {
    navLinkEls[primaryNavLinks.value.length] = el;
  }
}

function isActive(link) {
  return link.match(route);
}

function updateNavPill(enableTransition = true) {
  let activeIdx = primaryNavLinks.value.findIndex((link) => isActive(link));
  if (activeIdx < 0 && isHubActive.value) {
    activeIdx = primaryNavLinks.value.length;
  }
  const el = activeIdx >= 0 ? navLinkEls[activeIdx] : null;
  if (!el || el.offsetWidth === 0) {
    pillState.value = {
      ...pillState.value,
      visible: false,
      animate: enableTransition,
    };
    return;
  }

  pillState.value = {
    x: el.offsetLeft,
    y: el.offsetTop,
    w: el.offsetWidth,
    h: el.offsetHeight,
    visible: true,
    animate: enableTransition,
  };
}

function onDocPointerDown(e) {
  if (!hubOpen.value) return;
  const target = e.target;
  if (hubBtnRef.value?.contains(target) || hubMenuRef.value?.contains(target)) {
    return;
  }
  hubOpen.value = false;
}

function onWindowKeydown(e) {
  if (e.key === 'Escape' && hubOpen.value) {
    hubOpen.value = false;
    hubBtnRef.value?.focus();
  }
}

let navResizeObserver = null;

function onWindowResize() {
  updateNavPill(false);
}

watch(
  () => [route.path, route.name],
  async () => {
    hubOpen.value = false;
    await nextTick();
    updateNavPill(pillState.value.visible);
    updatePosterProgress();
  }
);

watch(
  () => localeStore.locale.value,
  async () => {
    await nextTick();
    updateNavPill(false);
  }
);

onMounted(async () => {
  if (hubBtnRef.value) {
    navLinkEls[primaryNavLinks.value.length] = hubBtnRef.value;
  }
  await nextTick();
  updateNavPill(false);

  if (typeof document !== 'undefined') {
    document.addEventListener('pointerdown', onDocPointerDown, true);
    if (document.fonts?.ready) {
      document.fonts.ready.then(() => {
        updateNavPill(false);
      });
    }
  }

  if (navRef.value && typeof ResizeObserver !== 'undefined') {
    navResizeObserver = new ResizeObserver(() => {
      updateNavPill(false);
    });
    navResizeObserver.observe(navRef.value);
  }

  if (typeof window !== 'undefined') {
    window.addEventListener('resize', onWindowResize, { passive: true });
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('keydown', onWindowKeydown);
    onScroll();
  }
});

onUnmounted(() => {
  if (navResizeObserver) {
    navResizeObserver.disconnect();
    navResizeObserver = null;
  }
  if (typeof document !== 'undefined') {
    document.removeEventListener('pointerdown', onDocPointerDown, true);
  }
  if (typeof window !== 'undefined') {
    window.removeEventListener('resize', onWindowResize);
    window.removeEventListener('scroll', onScroll);
    window.removeEventListener('keydown', onWindowKeydown);
  }
});
</script>
