<template>
  <Teleport to="body">
    <Transition name="page-fade">
      <div
        v-if="open"
        class="fixed inset-0 z-50 box-border flex w-full max-w-full flex-col overflow-x-hidden overscroll-contain border-4 border-[var(--kr-outline)] p-4 sm:p-6 lg:hidden"
        :style="{ backgroundColor: drawerBg }"
      >
        <div class="flex items-center justify-between gap-2 border-b-2 border-[var(--kr-outline)] pb-4">
          <div class="flex min-w-0 items-center gap-2.5">
            <BrandLogo class="h-8 w-8 shrink-0" />
            <span class="truncate font-display text-xl font-extrabold text-[var(--tier-ink)]">RATINGS</span>
          </div>
          <button
            type="button"
            class="btn-street shrink-0 bg-[var(--kr-surface)] p-2 text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
            :aria-label="t('nav.closeMenu')"
            @click="emit('close')"
          >
            <X class="h-5 w-5" />
          </button>
        </div>

        <nav class="-mx-1.5 mt-6 flex flex-1 flex-col gap-3 overflow-y-auto px-1.5 pb-2" :aria-label="t('nav.mobileNav')">
          <router-link
            v-for="item in links"
            :key="item.to"
            :to="item.to"
            class="card-poster flex items-center justify-start gap-3 px-5 py-4 text-lg font-bold"
            :class="
              route.path === item.to || (item.to !== '/' && route.path.startsWith(item.to))
                ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                : 'bg-[var(--kr-surface)] text-[var(--tier-ink)]'
            "
            @click="emit('close')"
          >
            <component :is="item.icon" class="h-5 w-5 shrink-0" />
            <span class="min-w-0 truncate">{{ item.label }}</span>
          </router-link>
        </nav>

        <!-- Locale & Theme Controls -->
        <div class="mt-4 grid grid-cols-2 gap-3 pt-2">
          <button
            type="button"
            class="btn-street bg-[var(--kr-surface)] px-4 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
            :aria-label="t('common.switchLang')"
            @click="localeStore.toggleLocale()"
          >
            <Languages class="h-4 w-4 shrink-0" />
            <span class="font-mono font-bold uppercase">{{ localeStore.locale.value }}</span>
          </button>

          <button
            type="button"
            class="btn-street bg-[var(--kr-surface)] px-4 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
            :aria-label="t('common.switchTheme')"
            @click="themeStore.toggleTheme()"
          >
            <Sun v-if="themeStore.isDark.value" class="h-4 w-4 shrink-0" />
            <Moon v-else class="h-4 w-4 shrink-0" />
            <span>{{ themeStore.isDark.value ? t('common.lightShort') : t('common.darkShort') }}</span>
          </button>
        </div>

        <div class="mt-4 border-t-2 border-[var(--kr-outline)] pt-4">
          <template v-if="authStore.isAuth.value">
            <router-link
              to="/profile"
              class="btn-street w-full bg-[var(--kr-surface)] px-4 py-3 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
              @click="emit('close')"
            >
              <img
                :src="avatarSrc"
                :alt="t('nav.profile')"
                class="h-6 w-6 shrink-0 rounded-full border border-[var(--kr-outline)] object-cover"
                @error="avatarFailed = true"
              />
              <span class="min-w-0 truncate">{{ authStore.user.value?.username || t('nav.profile') }}</span>
            </router-link>
          </template>
          <template v-else>
            <div class="grid grid-cols-2 gap-3">
              <router-link
                to="/login"
                class="btn-street bg-[var(--kr-surface)] px-4 py-3 text-sm text-[var(--tier-ink)]"
                @click="emit('close')"
              >
                {{ t('nav.signIn') }}
              </router-link>
              <router-link
                to="/registration"
                class="btn-street bg-[var(--tier-accent)] px-4 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                @click="emit('close')"
              >
                {{ t('nav.signUp') }}
              </router-link>
            </div>
          </template>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import {
  Flame,
  FolderKanban,
  GitCompareArrows,
  Heart,
  Languages,
  Layers,
  Moon,
  Rss,
  Search,
  ShieldAlert,
  Sparkles,
  Sun,
  Trophy,
  X,
} from 'lucide-vue-next';
import { resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { colorStore } from '@/store/colorStore';
import { themeStore } from '@/store/themeStore';
import { localeStore, t } from '@/i18n';
import { isWrappedAvailable } from '@/utils/wrappedAvailability';
import BrandLogo from '@/components/BrandLogo.vue';
import { useScrollLock } from '@/composables/useScrollLock';
import defaultAvatar from '@/assets/default-profile.png';

const props = defineProps({
  open: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(['close']);
useScrollLock(() => props.open);
const route = useRoute();
const avatarFailed = ref(false);

const wrappedOpen = isWrappedAvailable();

const links = computed(() => {
  const base = [
    { label: t('nav.home'), to: '/', icon: Flame },
    { label: t('nav.exploreCatalog'), to: '/categories', icon: FolderKanban },
    { label: t('nav.seasons'), to: '/seasons', icon: Trophy },
    ...(wrappedOpen ? [{ label: t('nav.wrapped'), to: '/wrapped', icon: Sparkles }] : []),
    { label: t('nav.searchAll'), to: '/search', icon: Search },
    { label: t('nav.feedFull'), to: '/feed', icon: Rss },
    { label: t('nav.collectionsFull'), to: '/collections', icon: Layers },
    { label: t('nav.compareFull'), to: '/compare', icon: GitCompareArrows },
    { label: t('nav.savedFavorites'), to: '/favorites', icon: Heart },
  ];
  const role = authStore.user.value?.role;
  if (role === 'admin' || role === 'moderator') {
    base.push({ label: t('nav.moderation'), to: '/moderation', icon: ShieldAlert });
  }
  return base;
});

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

const drawerBg = computed(() =>
  colorStore.isDynamic ? colorStore.lightColor : 'var(--kr-surface-soft)'
);

watch(
  () => route.fullPath,
  () => {
    if (props.open) emit('close');
  }
);

function onKeydown(e) {
  if (e.key === 'Escape' && props.open) emit('close');
}

onMounted(() => window.addEventListener('keydown', onKeydown));
onUnmounted(() => window.removeEventListener('keydown', onKeydown));
</script>
