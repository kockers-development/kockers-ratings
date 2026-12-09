<template>
  <Teleport to="body">
    <Transition name="page-fade">
      <div
        v-if="open"
        class="fixed inset-0 z-50 flex flex-col border-4 border-[var(--tier-ink)] p-6 md:hidden"
        :style="{ backgroundColor: drawerBg }"
      >
        <div class="flex items-center justify-between border-b-2 border-[var(--tier-ink)] pb-4">
          <div class="flex items-center gap-2.5">
            <BrandLogo class="h-8 w-8 shrink-0" />
            <span class="font-display text-xl font-extrabold text-[var(--tier-ink)]">RATINGS</span>
          </div>
          <button
            type="button"
            class="btn-street bg-[#FFFBFB] p-2 text-[var(--tier-ink)]"
            aria-label="Close menu"
            @click="emit('close')"
          >
            <X class="h-5 w-5" />
          </button>
        </div>

        <nav class="mt-8 flex flex-1 flex-col gap-3" aria-label="Mobile navigation">
          <router-link
            v-for="item in links"
            :key="item.to"
            :to="item.to"
            class="card-poster flex items-center justify-between px-5 py-4 text-lg font-bold"
            :class="
              route.path === item.to || (item.to !== '/' && route.path.startsWith(item.to))
                ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                : 'bg-[#FFFBFB] text-[var(--tier-ink)]'
            "
            @click="emit('close')"
          >
            <span class="flex items-center gap-3">
              <component :is="item.icon" class="h-5 w-5" />
              {{ item.label }}
            </span>
            <ArrowUpRight class="h-4 w-4" />
          </router-link>
        </nav>

        <div class="mt-6 border-t-2 border-[var(--tier-ink)] pt-5">
          <template v-if="authStore.isAuth.value">
            <router-link
              to="/profile"
              class="btn-street w-full bg-[#FFFBFB] px-4 py-3 text-sm text-[var(--tier-ink)]"
              @click="emit('close')"
            >
              <img :src="defaultAvatar" alt="Profile" class="h-6 w-6 shrink-0 rounded-full border border-[var(--tier-ink)]" />
              <span class="min-w-0 truncate">{{ authStore.user.value?.username || 'Profile' }}</span>
            </router-link>
          </template>
          <template v-else>
            <div class="grid grid-cols-2 gap-3">
              <router-link
                to="/login"
                class="btn-street bg-[#FFFBFB] px-4 py-3 text-sm text-[var(--tier-ink)]"
                @click="emit('close')"
              >
                Sign In
              </router-link>
              <router-link
                to="/registration"
                class="btn-street bg-[var(--tier-accent)] px-4 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                @click="emit('close')"
              >
                Sign Up
              </router-link>
            </div>
          </template>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, onMounted, onUnmounted, watch } from 'vue';
import { useRoute } from 'vue-router';
import { ArrowUpRight, Flame, FolderKanban, Heart, Search, X } from 'lucide-vue-next';
import { authStore } from '@/store/authStore';
import { colorStore } from '@/store/colorStore';
import BrandLogo from '@/components/BrandLogo.vue';
import defaultAvatar from '@/assets/default-profile.png';

const props = defineProps({
  open: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(['close']);
const route = useRoute();

const links = [
  { label: 'Home', to: '/', icon: Flame },
  { label: 'Explore Catalog', to: '/categories', icon: FolderKanban },
  { label: 'Search All', to: '/search', icon: Search },
  { label: 'Saved Favorites', to: '/favorites', icon: Heart },
];

const drawerBg = computed(() => (colorStore.isDynamic ? colorStore.lightColor : '#FAF3EE'));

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
