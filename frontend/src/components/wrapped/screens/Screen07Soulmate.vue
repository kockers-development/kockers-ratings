<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="space-y-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[#32E05B] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest text-[#0B1536]">
          <Users class="h-3.5 w-3.5 shrink-0" />
          <span>07 // SOULMATE MATCH</span>
        </span>
        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)]">
          Синхронизация вкуса
        </span>
      </div>
      <h2 class="font-display text-3xl font-extrabold leading-tight text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl">
        Твой вкус-близнец
      </h2>
    </div>

    <!-- Soulmate Card -->
    <div
      v-if="soulmate"
      class="card-zine-deck relative overflow-hidden rounded-[28px] p-6 sm:p-8"
    >
      <div class="bg-halftone pointer-events-none absolute inset-0 opacity-30" aria-hidden="true" />
      <div class="relative z-10 flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
        <div class="flex min-w-0 flex-col items-start gap-5 sm:flex-row sm:items-center">
          <div class="relative shrink-0">
            <img
              :src="avatarSrc"
              :alt="soulmate.username"
              class="h-24 w-24 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] object-cover shadow-[4px_4px_0px_var(--kr-shadow)] sm:h-28 sm:w-28"
              @error="avatarBroken = true"
            />
            <span class="absolute -bottom-1 -right-1 rounded-full border-2 border-[var(--kr-outline)] bg-[#32E05B] px-2.5 py-0.5 font-mono text-xs font-extrabold text-[#0B1536] shadow-[2px_2px_0px_var(--kr-shadow)]">
              {{ soulmate.matchPercent }}%
            </span>
          </div>

          <div class="min-w-0 space-y-2">
            <span class="inline-flex items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)]">
              <Heart class="h-3.5 w-3.5 shrink-0 fill-current text-[#FF4D8D]" />
              <span>Максимальное совпадение</span>
            </span>

            <h3 class="font-display text-3xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-4xl">
              @{{ soulmate.username }}
            </h3>

            <p class="text-sm font-semibold text-[var(--tier-muted)]">
              Совпадение вкусов <strong class="text-[var(--tier-ink)]">{{ soulmate.matchPercent }}%</strong> по
              <strong class="text-[var(--tier-ink)]">{{ sharedCountLabel }}</strong> за год.
            </p>
          </div>
        </div>

        <div class="flex flex-wrap items-center gap-3">
          <router-link
            :to="`/u/${encodeURIComponent(soulmate.username)}`"
            class="btn-street bg-[var(--tier-accent)] px-5 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
          >
            <User class="h-4 w-4 shrink-0" />
            <span>Открыть профиль</span>
          </router-link>

          <button
            type="button"
            :disabled="compareLoading"
            class="btn-street bg-[var(--kr-surface-soft)] px-5 py-3 text-sm text-[var(--tier-ink)] hover:bg-[#FF4D8D] hover:text-[#0B1536]"
            @click="toggleCompareShelves"
          >
            <GitCompareArrows class="h-4 w-4 shrink-0" />
            <span>{{ compareLoading ? 'Загружаем…' : compareOpen ? 'Скрыть сравнение' : 'Сравнить полки' }}</span>
          </button>
        </div>
      </div>

      <!-- Progress Bar -->
      <div class="relative z-10 mt-6 h-4 w-full overflow-hidden rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)]">
        <div
          class="h-full rounded-full bg-gradient-to-r from-[#32E05B] to-[#FF4D8D] transition-all duration-700"
          :style="{ width: `${Math.max(4, soulmate.matchPercent)}%` }"
        />
      </div>

      <!-- Interactive Shelf Comparison Drawer -->
      <Transition name="dropdown-pop">
        <div
          v-if="compareOpen"
          class="relative z-10 mt-6 space-y-4 border-t-2 border-dashed border-[var(--kr-outline)]/30 pt-5"
        >
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h4 class="font-display text-lg font-extrabold text-[var(--tier-ink)]">
                Общие оценки на полках
              </h4>
              <p class="text-xs font-medium text-[var(--tier-muted)]">
                Твои баллы рядом с оценками @{{ soulmate.username }}
              </p>
            </div>

            <router-link
              v-if="compareRadarRoute"
              :to="compareRadarRoute"
              class="btn-street bg-[#1646CE] px-4 py-2 text-xs text-white hover:bg-[#0F34A3]"
            >
              <span>Дуэль на радаре</span>
              <ArrowUpRight class="h-3.5 w-3.5 shrink-0" />
            </router-link>
          </div>

          <div
            v-if="shelfItems.length"
            class="grid gap-3 sm:grid-cols-2 lg:grid-cols-3"
          >
            <router-link
              v-for="item in shelfItems"
              :key="item.id || item.title"
              :to="item.route"
              class="group flex min-w-0 items-center gap-3 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3 transition-transform hover:-translate-y-0.5 hover:bg-[var(--tier-accent-soft)]"
            >
              <WrappedItemThumb
                :src="item.coverUrl"
                :title="item.title"
                class="h-16 w-12"
              />
              <div class="min-w-0 flex-1">
                <p class="truncate font-display text-sm font-extrabold text-[var(--tier-ink)] group-hover:underline">
                  {{ item.title }}
                </p>
                <p class="mt-1 font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                  Ты: <span class="text-[var(--tier-ink)]">{{ formatScore2(item.viewerScore) }}</span>
                  · @{{ soulmate.username }}: <span class="text-[var(--tier-ink)]">{{ formatScore2(item.targetScore) }}</span>
                </p>
              </div>
              <ArrowUpRight class="h-4 w-4 shrink-0 text-[var(--tier-muted)]" />
            </router-link>
          </div>
          <p
            v-else
            class="rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] px-4 py-4 text-center text-xs font-medium text-[var(--tier-muted)]"
          >
            Открой профиль @{{ soulmate.username }}, чтобы посмотреть полную ленту оценок.
          </p>
        </div>
      </Transition>
    </div>

    <!-- Empty Fallback -->
    <div
      v-else
      class="card-poster bg-halftone flex flex-col items-center gap-3 rounded-[28px] p-10 text-center"
    >
      <Users class="h-10 w-10 text-[#FF4D8D]" />
      <h3 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
        Вкус-близнец ещё не найден
      </h3>
      <p class="max-w-md text-sm font-medium text-[var(--tier-muted)]">
        Оцени больше популярных объектов в каталоге, чтобы алгоритм сравнил твои полки с другими участниками.
      </p>
      <router-link
        to="/categories"
        class="btn-street mt-2 bg-[var(--tier-accent)] px-5 py-2.5 text-sm text-[var(--tier-contrast-ink)]"
      >
        Перейти в каталог
      </router-link>
    </div>

    <!-- Social Activity Row -->
    <div
      v-if="socialStats.followersGained || socialStats.likesReceived || socialStats.commentsWritten"
      class="grid gap-4 sm:grid-cols-3"
    >
      <div class="card-poster rounded-[24px] p-4 text-center">
        <p class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
          Подписчиков
        </p>
        <p class="mt-1 font-display text-2xl font-extrabold tabular-nums text-[var(--tier-ink)]">
          {{ socialStats.followersGained }}
        </p>
      </div>
      <div class="card-poster rounded-[24px] p-4 text-center">
        <p class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
          Лайков на отзывы
        </p>
        <p class="mt-1 font-display text-2xl font-extrabold tabular-nums text-[var(--tier-ink)]">
          {{ socialStats.likesReceived }}
        </p>
      </div>
      <div class="card-poster rounded-[24px] p-4 text-center">
        <p class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
          Комментариев
        </p>
        <p class="mt-1 font-display text-2xl font-extrabold tabular-nums text-[var(--tier-ink)]">
          {{ socialStats.commentsWritten }}
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue';
import { ArrowUpRight, GitCompareArrows, Heart, User, Users } from 'lucide-vue-next';
import api from '@/api/client';
import defaultAvatar from '@/assets/default-profile.png';
import {
  formatScore2,
  normalizeItem,
  normalizeSoulmateScreen,
  pluralRu,
} from '../wrappedHelpers';
import WrappedItemThumb from '../WrappedItemThumb.vue';

const props = defineProps({
  raw: { type: Object, default: () => ({}) },
});

const parsed = computed(() => normalizeSoulmateScreen(props.raw));
const soulmate = computed(() => parsed.value.soulmate);
const socialStats = computed(() => parsed.value.social);
const avatarBroken = ref(false);
const compareOpen = ref(false);
const compareLoading = ref(false);
const fetchedSharedItems = ref([]);

watch(
  () => props.raw,
  () => {
    avatarBroken.value = false;
    compareOpen.value = false;
    fetchedSharedItems.value = [];
  }
);

const avatarSrc = computed(() =>
  !avatarBroken.value && soulmate.value?.avatarUrl ? soulmate.value.avatarUrl : defaultAvatar
);

const sharedCountLabel = computed(() =>
  pluralRu(soulmate.value?.sharedCount || 0, 'общему объекту', 'общим объектам', 'общим объектам')
);

const shelfItems = computed(() => {
  if (fetchedSharedItems.value.length) return fetchedSharedItems.value;
  return soulmate.value?.sharedItems || [];
});

const compareRadarRoute = computed(() => {
  const ids = shelfItems.value
    .map((it) => it.id)
    .filter(Boolean)
    .slice(0, 3);
  if (ids.length < 2) return null;
  return `/compare?ids=${ids.join(',')}`;
});

async function toggleCompareShelves() {
  if (compareOpen.value) {
    compareOpen.value = false;
    return;
  }
  compareOpen.value = true;
  if (shelfItems.value.length > 0 || !soulmate.value?.username) return;

  compareLoading.value = true;
  try {
    const { data } = await api.get(
      `/users/${encodeURIComponent(soulmate.value.username)}/compatibility`
    );
    const list = Array.isArray(data?.shared_items) ? data.shared_items : [];
    fetchedSharedItems.value = list.map((it) => ({
      ...normalizeItem(it),
      viewerScore: it.viewer_score ?? null,
      targetScore: it.target_score ?? null,
    }));
  } catch {
    // Fallback cleanly to profile button
  } finally {
    compareLoading.value = false;
  }
}
</script>
