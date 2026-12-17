<template>
  <section class="mx-auto max-w-7xl px-5 py-10 sm:px-8 sm:py-14 lg:px-10">
    <!-- =================================================================
         BAND 1: CURRENT SEASON HERO + INTERACTIVE THREE.JS 3D TROPHY
         ================================================================= -->
    <div
      class="card-tier relative overflow-hidden rounded-[28px] p-6 text-white sm:p-9"
      :style="{ backgroundColor: currentAsset.palette.bgDark }"
    >
      <!-- Subtle Season Halftone & Radial Accent -->
      <div
        class="pointer-events-none absolute inset-0 opacity-30"
        :style="{
          backgroundImage: `radial-gradient(${currentAsset.palette.primary}38 1.4px, transparent 1.4px)`,
          backgroundSize: '14px 14px',
        }"
        aria-hidden="true"
      />
      <div class="poster-crop-mark left-3 top-3 z-10 !text-white/40" aria-hidden="true" />
      <div class="poster-crop-mark bottom-3 right-3 z-10 !text-white/40" aria-hidden="true" />

      <div class="relative z-10 grid items-center gap-8 lg:grid-cols-12">
        <!-- Left Copy + Countdown + User Season Progress -->
        <div class="min-w-0 space-y-5 lg:col-span-7">
          <div class="flex flex-wrap items-center gap-2">
            <span
              class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[#0B1536] px-3.5 py-1 font-mono text-[11px] font-bold uppercase tracking-widest text-[#0B1536]"
              :style="{ backgroundColor: currentAsset.palette.primary }"
            >
              <Trophy class="h-3.5 w-3.5 shrink-0" />
              <span>{{ t('seasons.currentBadge') }} · {{ currentAsset.stamp }}</span>
            </span>
            <span class="rounded-full border border-white/25 bg-white/10 px-3 py-1 font-mono text-[11px] font-bold uppercase text-white/90">
              {{ t('seasons.eyebrow') }}
            </span>
          </div>

          <div>
            <h1 class="font-display text-3xl font-extrabold leading-tight text-white [overflow-wrap:anywhere] sm:text-5xl">
              {{ getSeasonTitle(currentAsset, isRu) }}
            </h1>
            <p class="mt-2 max-w-2xl text-sm font-medium leading-relaxed text-white/80 [overflow-wrap:anywhere] sm:text-base">
              {{ t('seasons.subtitle') }}
            </p>
          </div>

          <!-- Countdown + Season Telemetry Tiles -->
          <div class="grid gap-3 sm:grid-cols-12">
            <div class="min-w-0 overflow-hidden rounded-[22px] border-2 border-white/20 bg-black/25 p-4 sm:col-span-6">
              <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-white/65">
                {{ t('seasons.endsIn') }}
              </p>
              <p class="mt-1 whitespace-nowrap font-mono text-sm font-extrabold tracking-tight tabular-nums text-white sm:text-base xl:text-lg">
                {{ countdownLabel }}
              </p>
            </div>

            <div class="min-w-0 overflow-hidden rounded-[22px] border-2 border-white/20 bg-black/25 p-4 sm:col-span-3">
              <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-white/65">
                {{ t('seasons.seasonKxp') }}
              </p>
              <p class="mt-1 whitespace-nowrap font-mono text-base font-extrabold tabular-nums text-white xl:text-lg">
                {{ userSeasonKxp }} <span class="text-xs opacity-75">KXP</span>
              </p>
            </div>

            <div class="min-w-0 overflow-hidden rounded-[22px] border-2 border-white/20 bg-black/25 p-4 sm:col-span-3">
              <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-white/65">
                {{ t('seasons.currentTier') }}
              </p>
              <div class="mt-1 flex items-center gap-2">
                <span
                  class="max-w-full truncate rounded-full border border-[#0B1536] px-2.5 py-0.5 font-mono text-xs font-extrabold uppercase"
                  :style="{ backgroundColor: userTierMeta.badgeBg, color: userTierMeta.badgeText }"
                >
                  {{ isRu ? userTierMeta.labelRu : userTierMeta.labelEn }}
                </span>
              </div>
            </div>
          </div>

          <!-- Season KXP Progress Bar -->
          <div class="rounded-[22px] border-2 border-white/20 bg-black/30 p-4">
            <div class="flex flex-wrap items-center justify-between gap-2 font-mono text-xs font-bold">
              <span class="text-white/90">
                {{ getSeasonTrophyName(currentAsset, isRu) }} · {{ t('seasons.seasonRatings') }}: {{ userSeasonRatings }}
              </span>
              <span :style="{ color: currentAsset.palette.primary }">
                {{ seasonProgressPercent }}%
              </span>
            </div>
            <div class="mt-2 h-3 w-full overflow-hidden rounded-full border border-white/25 bg-white/10">
              <div
                class="h-full rounded-full transition-all duration-500"
                :style="{
                  width: `${seasonProgressPercent}%`,
                  background: currentAsset.palette.foilGradient,
                }"
              />
            </div>
          </div>
        </div>

        <!-- Right Interactive Three.js 3D Trophy & Sticker -->
        <div class="flex flex-col items-center justify-center gap-3 lg:col-span-5">
          <div class="relative flex w-full flex-col items-center justify-center rounded-[26px] border-2 border-white/25 bg-black/25 p-5 shadow-[6px_6px_0px_#040818]">
            <SeasonTrophy3D
              :season-code="currentAsset.code"
              :tier="userSeasonTierKey"
              mode="webgl"
              size="lg"
            />
            <div class="mt-2 flex flex-wrap items-center justify-center gap-2">
              <button
                type="button"
                class="btn-street border-[#0B1536] bg-white px-4 py-1.5 text-xs text-[#0B1536] hover:bg-[var(--tier-accent)]"
                @click="openInspector(currentAsset.code, userSeasonTierKey)"
              >
                <Maximize2 class="h-3.5 w-3.5 shrink-0" />
                <span>{{ t('seasons.openInspector') }}</span>
              </button>
            </div>
            <div class="pointer-events-none absolute -bottom-5 -right-3 hidden rotate-6 sm:block">
              <SeasonSticker :season-code="currentAsset.code" size="sm" />
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- =================================================================
         BAND 2: SEASON LEADERBOARD + SEASON PICKS
         ================================================================= -->
    <div class="mt-12 grid gap-8 lg:grid-cols-12">
      <!-- Season Leaderboard (6 cols) -->
      <article class="card-poster flex min-w-0 flex-col rounded-[26px] p-6 lg:col-span-6">
        <div class="flex flex-wrap items-center justify-between gap-3 border-b-2 border-dashed border-[var(--kr-outline)]/30 pb-4">
          <div class="min-w-0">
            <span class="font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-muted)]">
              {{ currentAsset.stamp }}
            </span>
            <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
              {{ t('seasons.leaderboardTitle') }}
            </h2>
          </div>

          <div class="w-56 max-w-full">
            <StreetSelect
              v-model="selectedBoardSeason"
              :options="seasonSelectOptions"
              size="sm"
              :aria-label="t('seasons.leaderboardTitle')"
            />
          </div>
        </div>

        <div v-if="loadingBoard" class="mt-5 space-y-3">
          <div
            v-for="n in 5"
            :key="n"
            class="h-16 animate-pulse rounded-[20px] border-2 border-[var(--kr-outline)]/20 bg-[var(--kr-surface-soft)]"
          />
        </div>

        <div v-else-if="leaderboard.length > 0" class="mt-5 space-y-3">
          <router-link
            v-for="(entry, idx) in leaderboard"
            :key="entry.user_id || entry.username || idx"
            :to="entry.username ? `/u/${safePathSegment(entry.username)}` : '/categories'"
            class="flex min-w-0 items-center justify-between gap-3 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-3 transition-all hover:-translate-y-0.5 hover:bg-[var(--tier-accent-soft)]"
          >
            <div class="flex min-w-0 flex-1 items-center gap-3">
              <span
                class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] font-mono text-xs font-extrabold"
                :style="(entry.rank_position ?? entry.rank ?? idx + 1) <= 3 ? tierStyleForRank(entry.rank_position ?? entry.rank ?? idx + 1) : { backgroundColor: 'var(--kr-surface)', color: 'var(--tier-ink)' }"
              >
                #{{ entry.rank_position ?? entry.rank ?? idx + 1 }}
              </span>

              <div
                class="relative flex h-10 w-10 shrink-0 items-center justify-center rounded-full p-[2px]"
                :style="frameRingStyle(entry.avatar_frame)"
              >
                <img
                  :src="resolveAvatar(entry.avatar_url)"
                  :alt="entry.username || 'User'"
                  class="h-full w-full rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] object-cover"
                />
              </div>

              <div class="min-w-0 flex-1">
                <div class="flex flex-wrap items-center gap-1.5">
                  <span class="truncate font-display text-sm font-extrabold text-[var(--tier-ink)]">
                    @{{ entry.username }}
                  </span>
                  <span
                    v-if="entry.equipped_title"
                    class="rounded-full border border-[var(--kr-outline)]/40 bg-[var(--kr-surface)] px-2 py-0.5 font-mono text-[9px] font-bold uppercase text-[var(--tier-muted)]"
                  >
                    {{ resolveEquippedTitle(entry.equipped_title, isRu) }}
                  </span>
                </div>
                <p class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                  {{ tp('common.ratingsCount', entry.ratings_count || 0) }}
                </p>
              </div>
            </div>

            <div class="shrink-0 text-right">
              <span class="inline-block rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-extrabold tabular-nums text-[var(--tier-contrast-ink)]">
                {{ entry.season_kxp ?? entry.kxp ?? 0 }} KXP
              </span>
            </div>
          </router-link>
        </div>

        <div
          v-else
          class="bg-halftone mt-5 flex flex-1 flex-col items-center justify-center rounded-[22px] border-2 border-dashed border-[var(--kr-outline)]/30 p-8 text-center"
        >
          <Trophy class="h-8 w-8 text-[var(--tier-muted)]" />
          <p class="mt-3 max-w-xs text-sm font-semibold text-[var(--tier-muted)] [overflow-wrap:anywhere]">
            {{ t('seasons.leaderboardEmpty') }}
          </p>
        </div>
      </article>

      <!-- Season Picks (6 cols) -->
      <article class="card-poster flex min-w-0 flex-col rounded-[26px] p-6 lg:col-span-6">
        <div class="flex flex-wrap items-center justify-between gap-3 border-b-2 border-dashed border-[var(--kr-outline)]/30 pb-4">
          <div class="min-w-0">
            <span class="font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-muted)]">
              BAYESIAN TOP PICKS
            </span>
            <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
              {{ t('seasons.picksTitle') }}
            </h2>
          </div>

          <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-1 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)]">
            {{ seasonPicks.length }}
          </span>
        </div>

        <div v-if="loadingPicks" class="mt-5 grid gap-3 sm:grid-cols-2">
          <div
            v-for="n in 4"
            :key="n"
            class="h-28 animate-pulse rounded-[20px] border-2 border-[var(--kr-outline)]/20 bg-[var(--kr-surface-soft)]"
          />
        </div>

        <div v-else-if="seasonPicks.length > 0" class="mt-5 grid gap-3.5 sm:grid-cols-2">
          <router-link
            v-for="(pick, idx) in seasonPicks"
            :key="pick.item_id || pick.id || idx"
            :to="pickRoute(pick)"
            class="group flex min-w-0 items-center gap-3 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3 transition-all hover:-translate-y-0.5 hover:bg-[var(--tier-accent-soft)]"
          >
            <div class="h-20 w-14 shrink-0 overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)]">
              <img
                v-if="pickCover(pick)"
                :src="pickCover(pick)"
                :alt="pick.item_title || pick.title || ''"
                loading="lazy"
                class="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
              />
              <div v-else class="bg-halftone flex h-full w-full items-center justify-center">
                <span class="font-display text-[9px] font-extrabold text-[var(--tier-muted)]">K</span>
              </div>
            </div>

            <div class="min-w-0 flex-1">
              <div class="flex flex-wrap items-center gap-1.5">
                <SeasonSticker
                  :season-code="selectedBoardSeason"
                  :rank="idx + 1"
                  size="xs"
                />
                <span
                  v-if="pick.category_name"
                  class="max-w-full truncate rounded-full border border-[var(--kr-outline)]/35 bg-[var(--kr-surface)] px-2 py-0.5 font-mono text-[9px] font-bold uppercase text-[var(--tier-muted)]"
                >
                  {{ translateSeededName(pick.category_name) }}
                </span>
              </div>

              <p class="mt-1.5 line-clamp-2 font-display text-sm font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                {{ pick.item_title || pick.title }}
              </p>

              <p class="mt-1 font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]">
                {{ formatScore(pick.season_score ?? pick.avg_score ?? pick.bayesian_score ?? pick.avg_result) }} / 25
              </p>
            </div>
          </router-link>
        </div>

        <div
          v-else
          class="bg-halftone mt-5 flex flex-1 flex-col items-center justify-center rounded-[22px] border-2 border-dashed border-[var(--kr-outline)]/30 p-8 text-center"
        >
          <Sparkles class="h-8 w-8 text-[var(--tier-muted)]" />
          <p class="mt-3 max-w-xs text-sm font-semibold text-[var(--tier-muted)] [overflow-wrap:anywhere]">
            {{ t('seasons.picksEmpty') }}
          </p>
        </div>
      </article>
    </div>

    <!-- =================================================================
         BAND 3: PAST SEASONS ARCHIVE (COMPLETED SEASONS ONLY)
         ================================================================= -->
    <section class="mt-14">
      <div class="flex flex-wrap items-end justify-between gap-4 border-b-2 border-[var(--kr-outline)] pb-5">
        <div class="min-w-0">
          <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
            {{ t('seasons.archiveBadge') }}
          </span>
          <h2 class="mt-2 font-display text-2xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-3xl">
            {{ t('seasons.vaultTitle') }}
          </h2>
          <p class="mt-1 max-w-2xl text-sm font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
            {{ t('seasons.vaultSubtitle') }}
          </p>
        </div>

        <!-- Mode Toggle: 3D Trophies / Stickers (only when archive has past seasons) -->
        <div
          v-if="pastSeasonAssets.length > 0"
          class="inline-flex rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-1 shadow-[3px_3px_0px_var(--kr-shadow)]"
        >
          <button
            type="button"
            class="cursor-pointer rounded-full px-4 py-1.5 font-mono text-xs font-bold uppercase transition-colors"
            :class="
              vaultMode === 'trophies'
                ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                : 'text-[var(--tier-ink)] hover:bg-[var(--kr-surface)]'
            "
            @click="vaultMode = 'trophies'"
          >
            {{ t('seasons.modeTrophies') }}
          </button>
          <button
            type="button"
            class="cursor-pointer rounded-full px-4 py-1.5 font-mono text-xs font-bold uppercase transition-colors"
            :class="
              vaultMode === 'stickers'
                ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                : 'text-[var(--tier-ink)] hover:bg-[var(--kr-surface)]'
            "
            @click="vaultMode = 'stickers'"
          >
            {{ t('seasons.modeStickers') }}
          </button>
        </div>
      </div>

      <!-- Archive Filter Pills (only when there are past seasons to filter) -->
      <div
        v-if="pastSeasonAssets.length > 1"
        class="mt-5 flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-center sm:justify-between"
      >
        <div v-if="yearFilters.length > 2" class="flex flex-wrap items-center gap-2">
          <button
            v-for="yr in yearFilters"
            :key="yr.value"
            type="button"
            class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-1.5 font-mono text-xs font-bold uppercase transition-all"
            :class="
              yearFilter === yr.value
                ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
            "
            @click="yearFilter = yr.value"
          >
            {{ yr.label }}
          </button>
        </div>

        <div class="flex flex-wrap items-center gap-2">
          <button
            v-for="sn in seasonFilters"
            :key="sn.value"
            type="button"
            class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-1.5 font-mono text-xs font-bold uppercase transition-all"
            :class="
              seasonFilter === sn.value
                ? 'bg-[var(--kr-ink)] text-[var(--kr-surface)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
            "
            @click="seasonFilter = sn.value"
          >
            {{ sn.label }}
          </button>
        </div>
      </div>

      <!-- Past Seasons Grid -->
      <div
        v-if="filteredPastAssets.length > 0"
        class="mt-7 grid gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4"
      >
        <article
          v-for="asset in filteredPastAssets"
          :key="asset.code"
          class="card-poster group flex min-w-0 cursor-pointer flex-col justify-between overflow-hidden rounded-[26px] p-5"
          @click="openInspector(asset.code, 'SEASON_CHAMPION')"
        >
          <div>
            <div class="flex items-center justify-between gap-2">
              <span
                class="rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[#0B1536]"
                :style="{ backgroundColor: asset.palette.primary }"
              >
                {{ asset.stamp }}
              </span>
              <span class="rounded-full border border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                #{{ String(asset.index).padStart(2, '0') }}
              </span>
            </div>

            <!-- Trophy Card Render or Sticker Sheet Render -->
            <div
              class="mt-4 flex h-48 items-center justify-center rounded-[22px] border-2 border-[var(--kr-outline)] p-3"
              :style="{ backgroundColor: asset.palette.bgDark }"
            >
              <SeasonTrophy3D
                v-if="vaultMode === 'trophies'"
                :season-code="asset.code"
                tier="SEASON_CHAMPION"
                mode="card"
                size="md"
              />
              <SeasonSticker
                v-else
                :season-code="asset.code"
                rank="#1"
                size="md"
                :show-motto="false"
              />
            </div>

            <h3 class="mt-4 font-display text-lg font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
              {{ getSeasonTrophyName(asset, isRu) }}
            </h3>
            <p class="mt-0.5 text-xs font-semibold text-[var(--tier-muted)] [overflow-wrap:anywhere]">
              {{ getSeasonTitle(asset, isRu) }} · {{ isRu ? asset.sticker.mottoRu : asset.sticker.mottoEn }}
            </p>
          </div>

          <div class="mt-4 flex items-center justify-between gap-2 border-t-2 border-dashed border-[var(--kr-outline)]/25 pt-3">
            <span class="truncate font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
              {{ vaultMode === 'trophies' ? asset.archetype : asset.sticker.shape }}
            </span>
            <span class="inline-flex shrink-0 items-center gap-1 rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-1 font-mono text-[10px] font-bold uppercase text-[var(--tier-contrast-ink)]">
              <Box class="h-3 w-3 shrink-0" />
              <span>{{ t('seasons.openInspector') }}</span>
            </span>
          </div>
        </article>
      </div>

      <!-- Empty Archive State (when no past seasons have completed yet) -->
      <div
        v-else
        class="card-poster bg-halftone mt-7 flex flex-col items-center justify-center gap-3 rounded-[26px] p-10 text-center"
      >
        <span class="flex h-12 w-12 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] text-[var(--tier-ink)] shadow-[3px_3px_0px_var(--kr-shadow)]">
          <Trophy class="h-5 w-5" />
        </span>
        <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
          {{ t('seasons.archiveEmptyTitle') }}
        </h3>
        <p class="max-w-md text-sm font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
          {{ t('seasons.archiveEmptyDesc') }}
        </p>
      </div>
    </section>

    <!-- Interactive Three.js 3D Inspector Modal -->
    <TrophyInspectorModal
      :open="inspector.open"
      :season-code="inspector.code"
      :initial-tier="inspector.tier"
      @close="inspector.open = false"
    />
  </section>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from 'vue';
import { Box, Maximize2, Sparkles, Trophy } from 'lucide-vue-next';
import api, { resolveMediaUrl } from '@/api/client';
import { localeStore, t, tp, translateSeededName } from '@/i18n';
import { formatScore } from '@/utils/ranking';
import defaultAvatar from '@/assets/default-profile.png';
import {
  getCurrentSeasonFallback,
  getSeasonAsset,
  getSeasonTitle,
  getSeasonTrophyName,
  getTrophyTierMeta,
  SEASON_ASSETS,
} from '@/data/seasonAssets';
import { getAvatarFrameMeta, resolveEquippedTitle } from '@/data/profileAssets';
import { safePathSegment } from '@/utils/urlSafety';
import StreetSelect from '@/components/StreetSelect.vue';
import SeasonSticker from '@/components/seasons/SeasonSticker.vue';
import SeasonTrophy3D from '@/components/seasons/SeasonTrophy3D.vue';
import TrophyInspectorModal from '@/components/seasons/TrophyInspectorModal.vue';

const isRu = computed(() => localeStore.isRu.value);
const fallbackSeason = getCurrentSeasonFallback();

const currentSeasonData = ref(fallbackSeason);
const catalogSeasons = ref([]);
const selectedBoardSeason = ref(fallbackSeason.code);
const leaderboard = ref([]);
const seasonPicks = ref([]);
const loadingBoard = ref(false);
const loadingPicks = ref(false);

const yearFilter = ref('all');
const seasonFilter = ref('all');
const vaultMode = ref('trophies');

const inspector = reactive({
  open: false,
  code: fallbackSeason.code,
  tier: 'SEASON_CHAMPION',
});

const nowTick = ref(Date.now());
let countdownTimer = null;

const currentSeasonCode = computed(
  () => currentSeasonData.value?.season_code || currentSeasonData.value?.code || fallbackSeason.code
);
const currentAsset = computed(() => getSeasonAsset(currentSeasonCode.value));

const userSeasonKxp = computed(() =>
  Number(currentSeasonData.value?.user_progress?.season_kxp ?? currentSeasonData.value?.my_kxp ?? 0)
);
const userSeasonRatings = computed(() =>
  Number(currentSeasonData.value?.user_progress?.ratings_count ?? currentSeasonData.value?.my_ratings_count ?? 0)
);
const userSeasonTierKey = computed(() => {
  const explicit = currentSeasonData.value?.user_progress?.tier || currentSeasonData.value?.my_tier;
  if (explicit) return explicit;
  const rankPos = Number(currentSeasonData.value?.user_progress?.rank_position ?? 0);
  if (rankPos === 1) return 'SEASON_CHAMPION';
  if (rankPos === 2) return 'TOP_2';
  if (rankPos === 3) return 'TOP_3';
  if (rankPos >= 4 && rankPos <= 20) return 'TOP_20_STICKER';
  return 'FINISHER';
});
const userTierMeta = computed(() => getTrophyTierMeta(userSeasonTierKey.value));
const seasonProgressPercent = computed(() => {
  const kxp = userSeasonKxp.value;
  return Math.min(100, Math.max(4, Math.round((kxp / 1000) * 100)));
});

const countdownLabel = computed(() => {
  const endMs = new Date(currentSeasonData.value?.ends_at || fallbackSeason.ends_at).getTime();
  const diff = Math.max(0, endMs - nowTick.value);
  const days = Math.floor(diff / 86400000);
  const hours = Math.floor((diff % 86400000) / 3600000);
  const mins = Math.floor((diff % 3600000) / 60000);
  const secs = Math.floor((diff % 60000) / 1000);
  const pad = (n) => String(n).padStart(2, '0');
  return isRu.value
    ? `${days}д ${pad(hours)}ч ${pad(mins)}м ${pad(secs)}с`
    : `${days}d ${pad(hours)}h ${pad(mins)}m ${pad(secs)}s`;
});

const pastSeasonAssets = computed(() => {
  if (catalogSeasons.value.length > 0) {
    const pastCodes = new Set(
      catalogSeasons.value
        .filter((s) => Boolean(s?.is_past))
        .map((s) => String(s.season_code || s.code || '').toUpperCase())
    );
    return SEASON_ASSETS.filter((a) => pastCodes.has(a.code)).reverse();
  }
  const activeIdx = currentAsset.value?.index ?? 1;
  return SEASON_ASSETS.filter((a) => a.index < activeIdx).reverse();
});

const seasonSelectOptions = computed(() => {
  const available = [currentAsset.value, ...pastSeasonAssets.value].filter(Boolean);
  const seen = new Set();
  return available
    .filter((s) => {
      if (seen.has(s.code)) return false;
      seen.add(s.code);
      return true;
    })
    .map((s) => ({
      value: s.code,
      label: `${s.stamp} (${getSeasonTitle(s, isRu.value)})`,
    }));
});

const yearFilters = computed(() => {
  const years = [...new Set(pastSeasonAssets.value.map((a) => a.year))].sort((a, b) => b - a);
  return [
    { value: 'all', label: t('seasons.filterAllYears') },
    ...years.map((y) => ({ value: String(y), label: String(y) })),
  ];
});

const seasonFilters = computed(() => [
  { value: 'all', label: t('seasons.filterAllSeasons') },
  { value: 'winter', label: t('seasons.seasonWinter') },
  { value: 'spring', label: t('seasons.seasonSpring') },
  { value: 'summer', label: t('seasons.seasonSummer') },
  { value: 'autumn', label: t('seasons.seasonAutumn') },
]);

const filteredPastAssets = computed(() =>
  pastSeasonAssets.value.filter((a) => {
    if (yearFilter.value !== 'all' && String(a.year) !== yearFilter.value) return false;
    if (seasonFilter.value !== 'all' && a.season !== seasonFilter.value) return false;
    return true;
  })
);

function openInspector(code, tier = 'SEASON_CHAMPION') {
  inspector.code = code;
  inspector.tier = tier;
  inspector.open = true;
}

function resolveAvatar(raw) {
  return raw ? resolveMediaUrl(raw) || defaultAvatar : defaultAvatar;
}

function frameRingStyle(frameId) {
  return getAvatarFrameMeta(frameId).ringStyle;
}

function tierStyleForRank(rank) {
  if (rank === 1) return { backgroundColor: '#F4D35E', color: '#0B1536' };
  if (rank === 2) return { backgroundColor: '#D6E6FF', color: '#0B1536' };
  if (rank === 3) return { backgroundColor: '#E39B6D', color: '#0B1536' };
  return { backgroundColor: 'var(--kr-surface)', color: 'var(--tier-ink)' };
}

function pickRoute(pick) {
  const catId = pick.category_id || pick.subcategory?.category_id || 'archive';
  const subId = pick.subcategory_id || pick.subcategory?.id || 'general';
  const itemId = pick.item_id || pick.id;
  return `/categories/${safePathSegment(catId)}/${safePathSegment(subId)}/${safePathSegment(itemId)}/rate`;
}

function pickCover(pick) {
  const raw = pick.thumbnail_url || pick.photo?.thumbnail_url || pick.photo?.url || '';
  return resolveMediaUrl(raw);
}

async function fetchCurrentSeason() {
  const [currentRes, catalogRes] = await Promise.allSettled([
    api.get('/seasons/current'),
    api.get('/seasons/catalog'),
  ]);

  if (catalogRes.status === 'fulfilled') {
    const raw = catalogRes.value.data;
    catalogSeasons.value = Array.isArray(raw) ? raw : (raw?.seasons || raw?.items || []);
  }

  const currentPayload = currentRes.status === 'fulfilled' ? currentRes.value.data : null;
  const resolvedCode = currentPayload?.season_code || currentPayload?.code;
  if (resolvedCode) {
    currentSeasonData.value = currentPayload;
    selectedBoardSeason.value = resolvedCode;
    if (Array.isArray(currentPayload.picks)) {
      seasonPicks.value = currentPayload.picks;
    }
  } else {
    // Graceful fallback to deterministic current season metadata
    currentSeasonData.value = fallbackSeason;
  }
}

async function fetchBoardAndPicks(code) {
  loadingBoard.value = true;
  loadingPicks.value = true;
  try {
    const encodedCode = safePathSegment(code);
    const [boardRes, picksRes] = await Promise.allSettled([
      api.get(`/seasons/${encodedCode}/leaderboard`),
      api.get(`/seasons/${encodedCode}/picks`),
    ]);

    if (boardRes.status === 'fulfilled') {
      const payload = boardRes.value.data;
      leaderboard.value = Array.isArray(payload) ? payload : (payload?.entries || payload?.items || []);
    } else {
      leaderboard.value = [];
    }

    if (picksRes.status === 'fulfilled') {
      const payload = picksRes.value.data;
      seasonPicks.value = Array.isArray(payload) ? payload : (payload?.picks || payload?.items || []);
    } else if (code !== currentSeasonCode.value) {
      seasonPicks.value = [];
    }
  } finally {
    loadingBoard.value = false;
    loadingPicks.value = false;
  }
}

watch(selectedBoardSeason, (code) => {
  if (code) fetchBoardAndPicks(code);
});

onMounted(async () => {
  countdownTimer = setInterval(() => {
    nowTick.value = Date.now();
  }, 1000);
  await fetchCurrentSeason();
  await fetchBoardAndPicks(selectedBoardSeason.value);
});

onUnmounted(() => {
  if (countdownTimer) {
    clearInterval(countdownTimer);
    countdownTimer = null;
  }
});
</script>
