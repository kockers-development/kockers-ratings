<template>
  <div class="mt-7 space-y-6">
    <!-- Top Header Strip -->
    <div class="card-poster flex flex-wrap items-center justify-between gap-4 rounded-[26px] p-5 sm:p-6">
      <div class="min-w-0">
        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
          {{ isRu ? 'Трофеи и стикеры' : 'Trophies & Stickers' }}
        </span>
        <h2 class="mt-2 font-display text-2xl font-extrabold text-[var(--tier-ink)]">
          {{ isRu ? 'Архив сезонных наград' : 'Seasonal Trophy Archive' }}
        </h2>
        <p class="mt-0.5 text-sm font-medium text-[var(--tier-muted)]">
          {{
            isRu
              ? '3D-кубки выдаются за 1–3 места сезона, а сезонный стикер — вошедшим в Топ-20%. Закрепи до 4 наград в шапке профиля.'
              : '3D trophies go to 1st–3rd place, and seasonal stickers go to the Top 20%. Pin up to 4 rewards to your header.'
          }}
        </p>
      </div>

      <router-link
        to="/seasons"
        class="btn-street bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
      >
        <Box class="h-4 w-4 shrink-0" />
        <span>{{ isRu ? 'Сезоны' : 'Seasons' }}</span>
      </router-link>
    </div>

    <!-- Earned Trophies Grid -->
    <div v-if="trophies.length > 0" class="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
      <article
        v-for="tr in trophies"
        :key="trophyKey(tr)"
        class="card-poster group flex min-w-0 flex-col justify-between rounded-[26px] p-5"
      >
        <div>
          <div class="flex items-center justify-between gap-2">
            <span
              class="rounded-full border border-[var(--kr-outline)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase text-[#0B1536]"
              :style="{ backgroundColor: assetFor(tr).palette.primary }"
            >
              {{ assetFor(tr).stamp }}
            </span>
            <span
              class="rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase"
              :style="{
                backgroundColor: tierFor(tr).badgeBg,
                color: tierFor(tr).badgeText,
              }"
            >
              {{ isRu ? tierFor(tr).labelRu : tierFor(tr).labelEn }}
            </span>
          </div>

          <div
            class="mt-4 flex h-44 cursor-pointer items-center justify-center rounded-[22px] border-2 border-[var(--kr-outline)] p-3"
            :style="{ backgroundColor: assetFor(tr).palette.bgDark }"
            @click="emit('inspect-trophy', tr)"
          >
            <SeasonSticker
              v-if="tr.reward_kind === 'sticker' || tr.tier === 'TOP_20_STICKER' || tr.tier === 'SEASON_ELITE' || tr.tier === 'FINISHER'"
              :season-code="tr.season_code"
              rank="TOP 20%"
              size="md"
              :show-motto="false"
            />
            <SeasonTrophy3D
              v-else
              :season-code="tr.season_code"
              :tier="tr.tier"
              mode="card"
              size="md"
            />
          </div>

          <h3 class="mt-4 font-display text-lg font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
            {{ getSeasonTrophyName(assetFor(tr), isRu) }}
          </h3>
          <p class="mt-0.5 text-xs font-medium text-[var(--tier-muted)]">
            {{ getSeasonTitle(assetFor(tr), isRu) }}
          </p>
        </div>

        <div class="mt-4 flex flex-wrap items-center justify-between gap-2 border-t-2 border-dashed border-[var(--kr-outline)]/25 pt-3">
          <button
            type="button"
            :disabled="pinningId === trophyKey(tr)"
            class="btn-street flex-1 px-3 py-2 text-xs"
            :class="
              isPinned(tr)
                ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
            "
            @click="togglePin(tr)"
          >
            <Loader2 v-if="pinningId === trophyKey(tr)" class="h-3.5 w-3.5 animate-spin" />
            <Pin v-else class="h-3.5 w-3.5 shrink-0" />
            <span>
              {{
                isPinned(tr)
                  ? (isRu ? 'Закреплён' : 'Pinned')
                  : (isRu ? 'Закрепить в шапке' : 'Pin to header')
              }}
            </span>
          </button>

          <button
            type="button"
            class="btn-street bg-[var(--kr-surface)] px-3 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
            @click="emit('inspect-trophy', tr)"
          >
            <Maximize2 class="h-3.5 w-3.5 shrink-0" />
          </button>
        </div>
      </article>
    </div>

    <!-- Empty Earned Trophies State -->
    <div v-else class="card-poster bg-halftone flex flex-col items-center gap-4 rounded-[26px] p-10 text-center">
      <div class="flex flex-wrap justify-center gap-4">
        <SeasonSticker season-code="WINTER_2027" size="sm" />
      </div>
      <h3 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
        {{ isRu ? 'Сезонных кубков пока нет' : 'No Trophies Earned Yet' }}
      </h3>
      <p class="max-w-md text-sm font-medium text-[var(--tier-muted)]">
        {{
          isRu
            ? 'Ставь оценки и пиши развёрнутые отзывы в активном сезоне, чтобы открыть свой первый 3D-кубок и стикер.'
            : 'Rate items and write reviews during the active season to earn your first 3D trophy and sticker.'
        }}
      </p>
      <router-link
        to="/seasons"
        class="btn-street bg-[var(--tier-accent)] px-6 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
      >
        <Trophy class="h-4 w-4 shrink-0" />
        <span>{{ isRu ? 'Перейти к сезонам' : 'Open Seasons' }}</span>
      </router-link>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import { Box, Loader2, Maximize2, Pin, Trophy } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { localeStore, t } from '@/i18n';
import {
  getSeasonAsset,
  getSeasonTitle,
  getSeasonTrophyName,
  getTrophyTierMeta,
} from '@/data/seasonAssets';
import { mergeUserCustomization, saveLocalProfilePrefs } from '@/data/profileAssets';
import SeasonSticker from '@/components/seasons/SeasonSticker.vue';
import SeasonTrophy3D from '@/components/seasons/SeasonTrophy3D.vue';

const props = defineProps({
  trophies: { type: Array, default: () => [] },
  user: { type: Object, default: null },
});

const emit = defineEmits(['user-updated', 'inspect-trophy']);

const isRu = computed(() => localeStore.isRu.value);
const pinningId = ref('');

function assetFor(tr) {
  return getSeasonAsset(tr?.season_code || tr?.code);
}

function tierFor(tr) {
  return getTrophyTierMeta(tr?.tier);
}

function trophyKey(tr) {
  return tr?.id || `${tr?.season_code}_${tr?.tier || 'FINISHER'}`;
}

function isPinned(tr) {
  const pinned = Array.isArray(props.user?.pinned_trophies) ? props.user.pinned_trophies : [];
  const key = tr?.id || `${tr?.season_code}:${tr?.tier}`;
  const composite = `${tr?.season_code}:${tr?.tier}`;
  return pinned.some((p) =>
    typeof p === 'string'
      ? p === key || p === composite || p === tr?.season_code
      : p?.season_code === tr?.season_code
  );
}

async function togglePin(tr) {
  const tKey = trophyKey(tr);
  if (pinningId.value) return;
  const key = tr?.id || `${tr?.season_code}:${tr?.tier}`;
  const composite = `${tr?.season_code}:${tr?.tier}`;
  const current = Array.isArray(props.user?.pinned_trophies) ? [...props.user.pinned_trophies] : [];
  const idx = current.findIndex((p) =>
    typeof p === 'string'
      ? p === key || p === composite || p === tr?.season_code
      : p?.season_code === tr?.season_code
  );

  if (idx >= 0) {
    current.splice(idx, 1);
  } else {
    if (current.length >= 4) {
      toast.info(isRu.value ? 'В шапке можно закрепить до 4 кубков' : 'You can pin up to 4 trophies');
      return;
    }
    current.push(key);
  }

  pinningId.value = tKey;
  try {
    const { data } = await api.patch('/auth/profile', { pinned_trophies: current });
    saveLocalProfilePrefs(data?.id || props.user?.id, { pinned_trophies: current });
    const merged = mergeUserCustomization({ ...data, pinned_trophies: current });
    authStore.updateUser(merged);
    emit('user-updated', merged);
    toast.success(
      idx >= 0
        ? (isRu.value ? 'Кубок откреплён' : 'Trophy unpinned')
        : (isRu.value ? 'Кубок закреплён в шапке' : 'Trophy pinned to header')
    );
  } catch (err) {
    toast.error(extractApiError(err, t('errors.updateProfile')));
  } finally {
    pinningId.value = '';
  }
}
</script>
