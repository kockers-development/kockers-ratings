<template>
  <div class="mt-7 space-y-6">
    <!-- Top Summary & Progress Bar X / 52 -->
    <div class="card-poster rounded-[26px] p-5 sm:p-6">
      <div class="flex flex-wrap items-center justify-between gap-4">
        <div class="min-w-0">
          <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
            {{ isRu ? '52 достижения' : '52 Achievements' }}
          </span>
          <h2 class="mt-2 font-display text-2xl font-extrabold text-[var(--tier-ink)]">
            {{ t('profile.achievementsTitle') }}
          </h2>
          <p class="mt-0.5 text-sm font-medium text-[var(--tier-muted)]">
            {{ t('profile.achievementsSubtitle') }}
          </p>
        </div>

        <div class="flex flex-col items-end gap-1.5">
          <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-1.5 font-mono text-sm font-extrabold tabular-nums text-[var(--tier-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]">
            {{ unlockedCount }} / {{ achievements.length }}
          </span>
          <span class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
            {{ overallPercent }}%
          </span>
        </div>
      </div>

      <div class="mt-4 h-3 w-full overflow-hidden rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)]">
        <div
          class="h-full rounded-full bg-[var(--tier-accent)] transition-all duration-500"
          :style="{ width: `${overallPercent}%` }"
        />
      </div>

      <!-- Search + Status Filter -->
      <div class="mt-5 flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <div class="relative min-w-0 flex-1 md:max-w-sm">
          <Search class="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--tier-muted)]" />
          <input
            v-model="searchQuery"
            type="search"
            :placeholder="isRu ? 'Найти достижение или награду…' : 'Search achievement or reward...'"
            class="input-street py-2.5 pl-11 text-sm"
          />
        </div>

        <div class="flex flex-wrap items-center gap-2">
          <button
            v-for="st in statusFilters"
            :key="st.key"
            type="button"
            class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-1.5 font-mono text-xs font-bold uppercase transition-all"
            :class="
              statusFilter === st.key
                ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
            "
            @click="statusFilter = st.key"
          >
            {{ st.label }}
          </button>
        </div>
      </div>

      <!-- 8 Category Filter Pills -->
      <div class="mt-3.5 flex flex-wrap gap-2 border-t-2 border-dashed border-[var(--kr-outline)]/25 pt-3.5">
        <button
          v-for="cat in ACHIEVEMENT_CATEGORIES"
          :key="cat.key"
          type="button"
          class="cursor-pointer rounded-full border border-[var(--kr-outline)] px-3 py-1 font-mono text-[11px] font-bold uppercase transition-all"
          :class="
            categoryFilter === cat.key
              ? 'bg-[var(--kr-ink)] text-[var(--kr-surface)] shadow-[2px_2px_0px_var(--kr-shadow)]'
              : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
          "
          @click="categoryFilter = cat.key"
        >
          {{ isRu ? cat.labelRu : cat.labelEn }}
        </button>
      </div>
    </div>

    <!-- Achievements Grid -->
    <div v-if="filteredAchievements.length > 0" class="grid gap-4 md:grid-cols-2">
      <article
        v-for="ach in filteredAchievements"
        :key="ach.key"
        class="flex min-w-0 flex-col justify-between gap-4 rounded-[24px] border-2 p-5 transition-all"
        :class="
          ach.unlocked
            ? 'border-[var(--kr-outline)] bg-[var(--kr-surface)] shadow-[4px_4px_0px_var(--kr-shadow)]'
            : 'border-dashed border-[var(--kr-outline)]/40 bg-[var(--kr-surface-soft)] opacity-85'
        "
      >
        <div class="flex items-start gap-3.5">
          <!-- Icon Bubble -->
          <div
            class="flex h-12 w-12 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)]"
            :class="
              ach.unlocked
                ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                : 'bg-[var(--kr-surface)] text-[var(--tier-muted)]'
            "
          >
            <component :is="getAchievementIcon(ach.icon)" class="h-5 w-5" />
          </div>

          <div class="min-w-0 flex-1">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span
                class="rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-[9px] font-extrabold uppercase tracking-wider"
                :style="{
                  backgroundColor: rarityInfo(ach.rarity).bg,
                  color: rarityInfo(ach.rarity).text,
                }"
              >
                {{ isRu ? rarityInfo(ach.rarity).labelRu : rarityInfo(ach.rarity).labelEn }}
              </span>

              <span class="rounded-full border border-[var(--kr-outline)]/40 bg-[var(--kr-surface-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold tabular-nums text-[var(--tier-ink)]">
                {{ ach.progress }} / {{ ach.target }}
              </span>
            </div>

            <h3 class="mt-2 font-display text-lg font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere]">
              {{ isRu ? ach.titleRu : ach.titleEn }}
            </h3>
            <p class="mt-0.5 text-xs font-medium leading-relaxed text-[var(--tier-muted)] [overflow-wrap:anywhere]">
              {{ isRu ? ach.descRu : ach.descEn }}
            </p>
          </div>
        </div>

        <!-- Progress Bar -->
        <div>
          <div class="h-2 w-full overflow-hidden rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)]">
            <div
              class="h-full rounded-full transition-all duration-500"
              :style="{
                width: `${progressPercent(ach)}%`,
                backgroundColor: ach.unlocked ? 'var(--tier-accent)' : 'var(--tier-bar)',
              }"
            />
          </div>

          <!-- Reward Strip + Equip Button -->
          <div class="mt-3 flex flex-wrap items-center justify-between gap-2">
            <div class="flex min-w-0 flex-wrap items-center gap-1.5">
              <span class="rounded-full border border-[var(--kr-outline)]/40 bg-[var(--kr-surface-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold text-[var(--tier-ink)]">
                +{{ ach.kxpReward }} KXP
              </span>
              <span
                v-if="ach.reward"
                class="max-w-full truncate rounded-full border border-[var(--kr-outline)]/35 bg-[var(--tier-accent-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold text-[var(--tier-ink)]"
              >
                {{ isRu ? ach.reward.labelRu : ach.reward.labelEn }}
              </span>
            </div>

            <button
              v-if="ach.unlocked && ach.reward"
              type="button"
              :disabled="equippingKey === ach.key || isRewardEquipped(ach)"
              class="btn-street shrink-0 px-3.5 py-1.5 font-mono text-[10px] uppercase"
              :class="
                isRewardEquipped(ach)
                  ? 'bg-[var(--kr-surface-soft)] text-[var(--tier-muted)]'
                  : 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]'
              "
              @click="equipReward(ach)"
            >
              <Loader2 v-if="equippingKey === ach.key" class="h-3 w-3 animate-spin" />
              <Check v-else-if="isRewardEquipped(ach)" class="h-3 w-3" />
              <span>
                {{
                  isRewardEquipped(ach)
                    ? (isRu ? 'Надето' : 'Equipped')
                    : (isRu ? 'Надеть' : 'Equip')
                }}
              </span>
            </button>
          </div>
        </div>
      </article>
    </div>

    <div v-else class="card-poster bg-halftone rounded-[24px] p-10 text-center">
      <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
        {{ isRu ? 'По этому фильтру достижений не нашлось' : 'No achievements match your filter' }}
      </p>
      <button
        type="button"
        class="btn-street mt-4 bg-[var(--tier-accent)] px-5 py-2 text-xs text-[var(--tier-contrast-ink)]"
        @click="resetFilters"
      >
        {{ t('search.resetFilters') }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import { Check, Loader2, Search } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { localeStore, t } from '@/i18n';
import {
  ACHIEVEMENT_CATEGORIES,
  getAchievementIcon,
  mergeUserCustomization,
  RARITY_META,
  saveLocalProfilePrefs,
} from '@/data/profileAssets';

const props = defineProps({
  achievements: { type: Array, default: () => [] },
  user: { type: Object, default: null },
});

const emit = defineEmits(['user-updated']);

const isRu = computed(() => localeStore.isRu.value);
const categoryFilter = ref('all');
const statusFilter = ref('all');
const searchQuery = ref('');
const equippingKey = ref('');

const statusFilters = computed(() => [
  { key: 'all', label: isRu.value ? 'Все' : 'All' },
  { key: 'unlocked', label: isRu.value ? 'Открытые' : 'Unlocked' },
  { key: 'in_progress', label: isRu.value ? 'В процессе' : 'In Progress' },
]);

const unlockedCount = computed(
  () => props.achievements.filter((a) => a.unlocked).length
);

const overallPercent = computed(() => {
  if (!props.achievements.length) return 0;
  return Math.round((unlockedCount.value / props.achievements.length) * 100);
});

const filteredAchievements = computed(() => {
  const q = searchQuery.value.trim().toLowerCase();
  return props.achievements.filter((a) => {
    if (categoryFilter.value !== 'all' && a.category !== categoryFilter.value) return false;
    if (statusFilter.value === 'unlocked' && !a.unlocked) return false;
    if (statusFilter.value === 'in_progress' && a.unlocked) return false;
    if (q) {
      const hay = `${a.titleRu} ${a.titleEn} ${a.descRu} ${a.descEn} ${a.reward?.labelRu || ''} ${a.reward?.labelEn || ''}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
});

function rarityInfo(rarity) {
  return RARITY_META[rarity] || RARITY_META.common;
}

function progressPercent(ach) {
  const target = Math.max(1, Number(ach.target || 1));
  return Math.min(100, Math.round((Number(ach.progress || 0) / target) * 100));
}

function isRewardEquipped(ach) {
  if (!ach?.reward || !props.user) return false;
  const { type, id } = ach.reward;
  if (type === 'banner') return props.user.profile_banner_theme === id;
  if (type === 'frame') return props.user.avatar_frame === id;
  if (type === 'title') return props.user.equipped_title === id;
  if (type === 'sticker') {
    const badges = Array.isArray(props.user.pinned_badges) ? props.user.pinned_badges : [];
    return badges.includes(id);
  }
  return false;
}

async function equipReward(ach) {
  if (!ach?.reward || !ach.unlocked || equippingKey.value) return;
  equippingKey.value = ach.key;
  const { type, id } = ach.reward;
  const patch = {};

  if (type === 'banner') {
    patch.profile_banner_theme = id;
  } else if (type === 'frame') {
    patch.avatar_frame = id;
  } else if (type === 'title') {
    patch.equipped_title = id;
  } else if (type === 'sticker') {
    const current = Array.isArray(props.user?.pinned_badges) ? [...props.user.pinned_badges] : [];
    if (!current.includes(id)) {
      if (current.length >= 6) current.shift();
      current.push(id);
    }
    patch.pinned_badges = current;
  }

  try {
    const { data } = await api.patch('/auth/profile', patch);
    saveLocalProfilePrefs(data?.id || props.user?.id, patch);
    const merged = mergeUserCustomization({ ...data, ...patch });
    authStore.updateUser(merged);
    emit('user-updated', merged);
    toast.success(isRu.value ? 'Награда надета в профиль' : 'Reward equipped');
  } catch (err) {
    toast.error(extractApiError(err, t('errors.updateProfile')));
  } finally {
    equippingKey.value = '';
  }
}

function resetFilters() {
  categoryFilter.value = 'all';
  statusFilter.value = 'all';
  searchQuery.value = '';
}
</script>
