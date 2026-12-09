<template>
  <header
    class="sticky top-0 z-40 h-[78px] border-b-2 border-[var(--tier-ink)] transition-colors duration-500"
    :class="colorStore.isDynamic ? 'backdrop-blur-md' : ''"
    :style="{ backgroundColor: headerBg }"
  >
    <div class="mx-auto flex h-full max-w-7xl items-center justify-between gap-4 px-5 sm:px-8 lg:px-10">
      <!-- Brand Lockup -->
      <router-link
        to="/"
        class="group flex shrink-0 items-center gap-2.5 focus:outline-none"
      >
        <BrandLogo class="h-9 w-9 shrink-0 transition-transform duration-200 group-hover:-rotate-3 sm:h-10 sm:w-10" />
        <div class="flex items-center gap-2.5">
          <span class="font-display text-lg font-extrabold tracking-tight text-[var(--tier-ink)] transition-colors duration-500 sm:text-xl">
            RATINGS
          </span>
          <span
            class="hidden rounded-full border border-[var(--tier-ink)] bg-[var(--tier-accent)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-contrast-ink)] transition-colors duration-500 lg:inline-block"
          >
            Closed_beta v0.1.1
          </span>
        </div>
      </router-link>

      <!-- Desktop Single-Line Navigation -->
      <nav class="hidden items-center gap-2.5 md:flex" aria-label="Main navigation">
        <router-link
          v-for="link in navLinks"
          :key="link.to"
          :to="link.to"
          class="inline-flex items-center gap-2 whitespace-nowrap rounded-full border-2 px-4 py-1.5 text-sm font-bold transition-all duration-150"
          :class="
            isActive(link)
              ? 'border-[var(--tier-ink)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[3px_3px_0px_var(--tier-ink)]'
              : 'border-transparent text-[var(--tier-ink)] hover:border-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
          "
        >
          <component :is="link.icon" class="h-4 w-4 shrink-0" />
          <span>{{ link.label }}</span>
        </router-link>
      </nav>

      <!-- Desktop Auth Actions + Mobile Burger -->
      <div class="flex shrink-0 items-center gap-3">
        <template v-if="authStore.isAuth.value">
          <router-link
            to="/profile"
            class="btn-street bg-[#FFFBFB] px-3.5 py-1.5 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
          >
            <img
              :src="defaultAvatar"
              alt="Profile"
              class="h-6 w-6 rounded-full border border-[var(--tier-ink)] object-cover"
            />
            <span class="max-w-[115px] truncate font-mono text-xs font-bold uppercase">
              {{ authStore.user.value?.username || 'Profile' }}
            </span>
          </router-link>
        </template>

        <template v-else>
          <router-link
            to="/login"
            class="hidden whitespace-nowrap rounded-full border-2 border-transparent px-4 py-1.5 text-sm font-bold text-[var(--tier-ink)] transition-colors hover:border-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)] md:inline-flex"
          >
            Sign In
          </router-link>
          <router-link
            to="/registration"
            class="btn-street hidden bg-[var(--tier-accent)] px-5 py-1.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)] md:inline-flex"
          >
            Sign Up
          </router-link>
        </template>

        <button
          type="button"
          class="btn-street bg-[#FFFBFB] p-2.5 text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)] md:hidden"
          aria-label="Open menu"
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
import { computed, ref } from 'vue';
import { useRoute } from 'vue-router';
import { Flame, FolderKanban, Heart, Menu, Search } from 'lucide-vue-next';
import { authStore } from '@/store/authStore';
import { colorStore } from '@/store/colorStore';
import { hexToRgba } from '@/utils/colors';
import BrandLogo from '@/components/BrandLogo.vue';
import BurgerMenu from '@/components/BurgerMenu.vue';
import defaultAvatar from '@/assets/default-profile.png';

const route = useRoute();
const menuOpen = ref(false);

const navLinks = [
  { label: 'Home', to: '/', icon: Flame, match: (r) => r.name === 'home' },
  { label: 'Catalog', to: '/categories', icon: FolderKanban, match: (r) => r.path.startsWith('/categories') },
  { label: 'Search', to: '/search', icon: Search, match: (r) => r.name === 'search' },
  { label: 'Favorites', to: '/favorites', icon: Heart, match: (r) => r.name === 'favorites' },
];

const headerBg = computed(() =>
  colorStore.isDynamic ? hexToRgba(colorStore.lightColor, 0.82) : '#FFFBFB'
);

function isActive(link) {
  return link.match(route);
}
</script>
