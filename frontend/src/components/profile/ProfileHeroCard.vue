<template>
  <TiltHoloCard
    :max-tilt="4"
    :scale="1.006"
    :tier="activeCardTheme"
  >
    <div
      class="card-tier relative flex flex-row overflow-visible"
      :class="bannerMeta.id === 'default' ? `card-tier-${activeCardTheme}` : 'bg-[var(--kr-surface)]'"
    >
      <!-- Top Masking Tape Accent -->
      <div
        class="street-tape pointer-events-none absolute -top-2.5 left-10 z-20 h-5 w-24 -rotate-2 rounded-full"
        aria-hidden="true"
      />

      <!-- Clipped Inner Container -->
      <div
        class="relative flex min-w-0 flex-1 flex-row overflow-hidden rounded-[22px]"
        :style="bannerMeta.style || undefined"
      >
        <!-- Main Card Body -->
        <div class="relative min-w-0 flex-1 p-6 sm:p-9">
          <!-- Default Zine Tier Texture Layers (when banner is default) -->
          <template v-if="bannerMeta.id === 'default'">
            <div
              v-if="activeCardTheme === 'diamond' || activeCardTheme === 'platinum'"
              class="foil-glitter-light pointer-events-none absolute inset-0 opacity-35"
              aria-hidden="true"
            />
            <div
              v-else-if="activeCardTheme === 'gold'"
              class="foil-glitter-gold pointer-events-none absolute inset-0 opacity-70"
              aria-hidden="true"
            />
            <div
              v-else-if="activeCardTheme === 'dirt'"
              class="bg-halftone pointer-events-none absolute inset-0 opacity-40"
              aria-hidden="true"
            />
          </template>

          <div
            class="card-foil-glare"
            :class="`card-foil-glare-${activeCardTheme}`"
            aria-hidden="true"
          />

          <div
            class="poster-crop-mark left-3 top-3 z-10"
            :class="isDarkSurface ? '!text-white/45' : ''"
            aria-hidden="true"
          />
          <div
            class="poster-crop-mark bottom-3 right-3 z-10"
            :class="isDarkSurface ? '!text-white/45' : ''"
            aria-hidden="true"
          />

          <!-- Top Header: Avatar + Identity + Actions -->
          <div class="relative z-10 flex flex-col gap-6 xl:flex-row xl:items-start xl:justify-between">
            <div class="flex min-w-0 flex-1 flex-col gap-5 sm:flex-row sm:items-start">
              <!-- Circular Avatar with Custom Frame Ring -->
              <div class="relative shrink-0 self-start">
                <input
                  ref="avatarInputRef"
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  class="sr-only"
                  :aria-label="t('profile.uploadAvatar')"
                  @change="onAvatarFileChange"
                />
                <div
                  class="rounded-full p-[5px] transition-transform duration-200 hover:-translate-y-0.5"
                  :style="{
                    background: frameMeta.ringStyle.replace(/^background:\s*/i, '').replace(/;$/, ''),
                    boxShadow: `${frameMeta.glowShadow}, 4px 4px 0px var(--kr-shadow)`,
                  }"
                >
                  <button
                    type="button"
                    :disabled="uploadingAvatar || isAvatarLocked"
                    class="group/avatar relative block h-24 w-24 overflow-hidden rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--tier-accent)]"
                    :class="isAvatarLocked ? 'cursor-not-allowed' : 'cursor-pointer'"
                    :aria-label="
                      isAvatarLocked
                        ? t('profile.avatarLockedTitle')
                        : user?.avatar_url
                          ? t('profile.changeAvatar')
                          : t('profile.uploadAvatar')
                    "
                    @click="triggerAvatarPicker"
                  >
                    <img
                      :src="avatarSrc"
                      :alt="user?.username || t('nav.profile')"
                      class="h-full w-full object-cover transition-transform duration-300"
                      :class="isAvatarLocked ? '' : 'group-hover/avatar:scale-105'"
                      @error="avatarFailed = true"
                    />
                    <span
                      class="absolute inset-0 flex flex-col items-center justify-center gap-0.5 bg-[#0A1330]/65 text-[#FFFFFF] transition-opacity duration-200"
                      :class="
                        uploadingAvatar || isAvatarLocked
                          ? 'opacity-100'
                          : 'opacity-0 group-hover/avatar:opacity-100 group-focus-visible/avatar:opacity-100'
                      "
                    >
                      <Loader2 v-if="uploadingAvatar" class="h-6 w-6 animate-spin" />
                      <Lock v-else-if="isAvatarLocked" class="h-6 w-6" />
                      <Camera v-else class="h-6 w-6" />
                    </span>
                  </button>
                </div>

                <!-- Mini Skin Medal Dot on Avatar Rim -->
                <span
                  class="pointer-events-none absolute -bottom-1 -right-1 flex h-8 w-8 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] shadow-[2px_2px_0px_var(--kr-shadow)]"
                  :title="skinRankMeta.label"
                >
                  <img
                    :src="skinRankMeta.gif"
                    :alt="skinRankMeta.label"
                    class="h-6 w-6 object-contain"
                  />
                </span>
              </div>

              <!-- User Identity, Rank KXP, Title, Bio & Streak -->
              <div class="min-w-0 flex-1">
                <div class="flex flex-wrap items-center gap-2">
                  <!-- User KXP Rank Pill -->
                  <span
                    class="inline-flex max-w-full items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-wider shadow-[2px_2px_0px_var(--kr-shadow)]"
                    :style="{ backgroundColor: rankInfo.current.color, color: rankInfo.current.text }"
                  >
                    <Crown class="h-3.5 w-3.5 shrink-0" />
                    <span class="truncate">{{ isRu ? rankInfo.current.labelRu : rankInfo.current.labelEn }}</span>
                  </span>

                  <!-- Equipped Title Pill -->
                  <span
                    v-if="equippedTitle"
                    class="inline-flex max-w-full items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]"
                  >
                    <Sparkles class="h-3.5 w-3.5 shrink-0" />
                    <span class="truncate">{{ equippedTitle }}</span>
                  </span>

                  <!-- Streak Pill -->
                  <span
                    class="inline-flex max-w-full items-center gap-1 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--kr-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]"
                  >
                    <Flame class="h-3.5 w-3.5 shrink-0 text-[#FF5A36]" />
                    <span>{{ t('profile.streakLabel', { days: streakDays }) }}</span>
                  </span>

                  <!-- Role Pill (admin / moderator) -->
                  <span
                    v-if="roleLabel"
                    class="inline-flex max-w-full items-center gap-1 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-crimson)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-wider text-[#0B1536] shadow-[2px_2px_0px_var(--kr-shadow)]"
                  >
                    <ShieldCheck class="h-3.5 w-3.5 shrink-0" />
                    <span>{{ roleLabel }}</span>
                  </span>
                </div>

                <!-- Username -->
                <h1
                  class="mt-2.5 font-display text-3xl font-extrabold leading-tight tracking-tight [overflow-wrap:anywhere] sm:text-4xl"
                  :class="isDarkSurface ? 'text-[#F5F8FF]' : 'text-[#0B1536]'"
                >
                  {{ user?.username }}
                </h1>

                <!-- KXP Progress Bar -->
                <div
                  class="mt-3 max-w-md rounded-[20px] border-2 border-[var(--kr-outline)] px-3.5 py-2.5"
                  :class="isDarkSurface ? 'bg-black/30 text-white' : 'bg-white/80 text-[#0B1536]'"
                >
                  <div class="flex flex-wrap items-center justify-between gap-2 font-mono text-[11px] font-bold">
                    <span class="tabular-nums">{{ rankInfo.kxp }} KXP</span>
                    <span class="opacity-85">
                      {{
                        rankInfo.next
                          ? t('profile.nextRankHint', {
                              rank: isRu ? rankInfo.next.labelRu : rankInfo.next.labelEn,
                              need: rankInfo.needed,
                            })
                          : t('profile.maxRankReached')
                      }}
                    </span>
                  </div>
                  <div class="mt-1.5 h-2 w-full overflow-hidden rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)]">
                    <div
                      class="h-full rounded-full transition-all duration-500"
                      :style="{
                        width: `${rankInfo.percent}%`,
                        backgroundColor: rankInfo.current.color,
                      }"
                    />
                  </div>
                </div>

                <!-- Bio Block or Quick Add Bio CTA -->
                <div v-if="user?.bio" class="mt-3 max-w-2xl">
                  <p
                    class="rounded-[20px] border px-4 py-2.5 text-sm font-medium leading-relaxed whitespace-pre-line [overflow-wrap:anywhere]"
                    :class="
                      isDarkSurface
                        ? 'border-white/20 bg-black/25 text-white/90'
                        : 'border-[#0B1536]/20 bg-[#FFFFFF]/80 text-[#0B1536]'
                    "
                  >
                    {{ user.bio }}
                  </p>
                </div>
                <div v-else class="mt-2.5">
                  <button
                    type="button"
                    class="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-dashed px-3.5 py-1 font-mono text-[11px] font-bold transition-colors"
                    :class="
                      isDarkSurface
                        ? 'border-white/35 bg-white/10 text-white/85 hover:bg-white/20'
                        : 'border-[#0B1536]/35 bg-[#FFFFFF]/75 text-[#33457A] hover:bg-[#FFFFFF]'
                    "
                    @click="emit('open-edit', 'account')"
                  >
                    <PenLine class="h-3 w-3 shrink-0" />
                    <span>{{ addBioLabel }}</span>
                  </button>
                </div>

                <!-- Meta Line -->
                <div class="mt-3 flex flex-wrap items-center gap-x-4 gap-y-2">
                  <span
                    v-if="user?.email"
                    class="inline-flex min-w-0 max-w-full items-center gap-1.5 font-mono text-xs font-bold [overflow-wrap:anywhere]"
                    :class="isDarkSurface ? 'text-white/80' : 'text-[#33457A]'"
                  >
                    <Mail class="h-3.5 w-3.5 shrink-0" />
                    <span class="[overflow-wrap:anywhere]">{{ user.email }}</span>
                  </span>

                  <span
                    v-if="joinedFormatted"
                    class="inline-flex items-center gap-1.5 font-mono text-xs font-bold"
                    :class="isDarkSurface ? 'text-white/75' : 'text-[#33457A]'"
                  >
                    <Calendar class="h-3.5 w-3.5 shrink-0" />
                    <span>{{ joinedLabel }}</span>
                  </span>

                  <span
                    v-if="topCategoryLabel"
                    class="inline-flex max-w-full items-center gap-1.5 rounded-full border px-3 py-0.5 font-mono text-[11px] font-bold"
                    :class="
                      isDarkSurface
                        ? 'border-white/25 bg-white/10 text-[#F5F8FF]'
                        : 'border-[#0B1536]/25 bg-[#FFFFFF]/85 text-[#0B1536]'
                    "
                  >
                    <Tag class="h-3 w-3 shrink-0" />
                    <span class="truncate">{{ t('profile.favoriteCategory') }}: {{ topCategoryLabel }}</span>
                  </span>
                </div>

                <!-- Pinned Badges Strip (up to 6 achievement stickers) -->
                <div v-if="pinnedBadgeItems.length > 0" class="mt-4">
                  <p
                    class="mb-1.5 font-mono text-[10px] font-bold uppercase tracking-wider"
                    :class="isDarkSurface ? 'text-white/70' : 'text-[#33457A]'"
                  >
                    {{ t('profile.pinnedBadgesTitle') }}
                  </p>
                  <div class="flex flex-wrap gap-1.5">
                    <span
                      v-for="badge in pinnedBadgeItems"
                      :key="badge.key"
                      class="sticker-diecut-sm inline-flex max-w-full items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-1 font-mono text-[10px] font-bold uppercase text-[var(--kr-ink)]"
                    >
                      <component :is="getAchievementIcon(badge.icon)" class="h-3 w-3 shrink-0 text-[var(--tier-logo)]" />
                      <span class="truncate">{{ isRu ? badge.titleRu : badge.titleEn }}</span>
                    </span>
                  </div>
                </div>
              </div>
            </div>

            <!-- Right: Action Buttons (all rounded-full) -->
            <div class="flex flex-wrap items-center gap-2.5 self-start xl:max-w-[340px] xl:justify-end">
              <button
                type="button"
                class="btn-street bg-[var(--tier-accent)] px-4 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                @click="emit('open-edit', 'style')"
              >
                <Palette class="h-3.5 w-3.5 shrink-0" />
                <span>{{ t('profile.customizeBtn') }}</span>
              </button>

              <router-link
                to="/seasons"
                class="btn-street bg-[var(--kr-surface)] px-4 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
              >
                <Trophy class="h-3.5 w-3.5 shrink-0" />
                <span>{{ t('profile.seasonsBtn') }}</span>
              </router-link>

              <router-link
                v-if="wrappedOpen"
                to="/wrapped"
                class="btn-street bg-[var(--kr-surface)] px-4 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
              >
                <Sparkles class="h-3.5 w-3.5 shrink-0 text-[var(--kr-crimson)]" />
                <span>{{ t('profile.wrappedBtn') }}</span>
              </router-link>

              <button
                type="button"
                class="btn-street bg-[var(--kr-surface)] px-4 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
                @click="copyCriticCard"
              >
                <Check v-if="cardCopied" class="h-3.5 w-3.5 shrink-0 text-[var(--tier-bar)]" />
                <Share2 v-else class="h-3.5 w-3.5 shrink-0" />
                <span>{{ cardCopied ? t('common.copied') : t('profile.shareProfile') }}</span>
              </button>

              <button
                type="button"
                :disabled="loggingOut"
                class="btn-street bg-[var(--kr-surface)] px-4 py-2.5 text-xs text-[var(--kr-crimson)] hover:bg-[var(--kr-danger-bg)]"
                @click="emit('logout')"
              >
                <LogOut class="h-3.5 w-3.5 shrink-0" />
                <span>{{ loggingOut ? t('profile.loggingOut') : t('profile.logout') }}</span>
              </button>
            </div>
          </div>

          <!-- Pinned 3D Trophies Showcase (up to 4) -->
          <div v-if="pinnedTrophyItems.length > 0" class="relative z-10 mt-6">
            <p
              class="mb-2.5 font-mono text-[10px] font-bold uppercase tracking-wider"
              :class="isDarkSurface ? 'text-white/75' : 'text-[#33457A]'"
            >
              {{ t('profile.pinnedTrophiesTitle') }}
            </p>
            <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
              <button
                v-for="tr in pinnedTrophyItems"
                :key="`${tr.season_code}-${tr.tier}`"
                type="button"
                class="group flex min-w-0 cursor-pointer items-center gap-2.5 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-2.5 text-left shadow-[3px_3px_0px_var(--kr-shadow)] transition-transform hover:-translate-y-0.5"
                @click="emit('inspect-trophy', tr)"
              >
                <div
                  class="flex h-16 w-16 shrink-0 items-center justify-center rounded-[20px] border border-[var(--kr-outline)] p-1"
                  :style="{ backgroundColor: getSeasonAsset(tr.season_code).palette.bgDark }"
                >
                  <SeasonTrophy3D
                    :season-code="tr.season_code"
                    :tier="tr.tier"
                    mode="card"
                    size="sm"
                    class="!h-14 !w-14"
                  />
                </div>
                <div class="min-w-0 flex-1">
                  <span class="block truncate font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                    {{ getSeasonAsset(tr.season_code).stamp }}
                  </span>
                  <span class="block truncate font-display text-xs font-extrabold text-[var(--kr-ink)]">
                    {{ getSeasonTrophyName(getSeasonAsset(tr.season_code), isRu) }}
                  </span>
                </div>
              </button>
            </div>
          </div>

          <!-- 4 Collectible Stat Stamps -->
          <div class="relative z-10 mt-7 grid gap-3.5 sm:grid-cols-2 lg:grid-cols-4">
            <div class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-4 shadow-[3px_3px_0px_var(--kr-shadow)] transition-transform duration-200 hover:-translate-y-0.5 sm:p-5">
              <div class="flex items-center justify-between gap-2">
                <p class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('profile.statsVerdicts') }}
                </p>
                <Star class="h-4 w-4 shrink-0 text-[var(--tier-muted)]" />
              </div>
              <p class="mt-1.5 font-mono text-3xl font-bold tabular-nums text-[var(--tier-ink)]">
                <CountUpScore :value="Number(stats?.ratings_count ?? 0)" :decimals="0" />
              </p>
            </div>

            <div class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-4 shadow-[3px_3px_0px_var(--kr-shadow)] transition-transform duration-200 hover:-translate-y-0.5 sm:p-5">
              <div class="flex items-center justify-between gap-2">
                <p class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('profile.statsAvgScore') }}
                </p>
                <span
                  v-if="hasAvgScoreGiven"
                  class="inline-flex items-center gap-1 rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase"
                  :style="{ backgroundColor: avgRankMeta.bg, color: avgRankMeta.text }"
                >
                  {{ avgRankMeta.label }}
                </span>
              </div>
              <div class="mt-1.5 flex items-baseline gap-2">
                <p class="font-mono text-3xl font-bold tabular-nums text-[var(--tier-ink)]">
                  <CountUpScore
                    v-if="hasAvgScoreGiven"
                    :value="Number(stats?.avg_score_given)"
                    :decimals="2"
                  />
                  <template v-else>—</template>
                </p>
                <span
                  v-if="hasAvgScoreGiven"
                  class="font-mono text-xs font-bold text-[var(--tier-muted)]"
                >
                  {{ t('common.outOf25') }}
                </span>
              </div>
            </div>

            <div class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-4 shadow-[3px_3px_0px_var(--kr-shadow)] transition-transform duration-200 hover:-translate-y-0.5 sm:p-5">
              <div class="flex items-center justify-between gap-2">
                <p class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('profile.statsFavorites') }}
                </p>
                <Heart class="h-4 w-4 shrink-0 text-[var(--kr-crimson)]" />
              </div>
              <p class="mt-1.5 font-mono text-3xl font-bold tabular-nums text-[var(--tier-ink)]">
                <CountUpScore :value="Number(stats?.favorites_count ?? 0)" :decimals="0" />
              </p>
            </div>

            <div class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-4 shadow-[3px_3px_0px_var(--kr-shadow)] transition-transform duration-200 hover:-translate-y-0.5 sm:p-5">
              <div class="flex items-center justify-between gap-2">
                <p class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('profile.statsCreated') }}
                </p>
                <Layers class="h-4 w-4 shrink-0 text-[var(--tier-muted)]" />
              </div>
              <p class="mt-1.5 font-mono text-3xl font-bold tabular-nums text-[var(--tier-ink)]">
                <CountUpScore :value="Number(stats?.created_items_count ?? 0)" :decimals="0" />
              </p>
            </div>
          </div>
        </div>

        <!-- Crisp 2px Vertical Divider -->
        <div
          class="hidden w-[2px] shrink-0 bg-[var(--kr-outline)] sm:block"
          aria-hidden="true"
        />

        <!-- Vertical Collectible Foil Spine -->
        <div
          class="foil-sheen relative hidden w-10 shrink-0 flex-col items-center justify-between overflow-hidden py-6 select-none sm:flex"
          :class="`foil-spine-${activeCardTheme}`"
          aria-hidden="true"
        >
          <div class="flex flex-col items-center gap-3">
            <span class="font-display text-xs font-extrabold leading-none">K</span>
            <span class="writing-vertical font-mono text-[10px] font-bold uppercase tracking-[0.24em]">
              <ScrambleText :text="t('profile.cardSpine')" trigger="mount" />
            </span>
          </div>
          <div class="flex flex-col items-center gap-2">
            <span class="h-5 w-[1.5px] bg-current opacity-35" />
            <span class="writing-vertical font-mono text-[10px] font-bold uppercase">
              {{ skinRankMeta.tierCode }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </TiltHoloCard>
</template>

<script setup>
import { computed, onUnmounted, ref, watch } from 'vue';
import {
  Calendar,
  Camera,
  Check,
  Crown,
  Flame,
  Heart,
  Layers,
  Loader2,
  Lock,
  LogOut,
  Mail,
  Palette,
  PenLine,
  Share2,
  ShieldCheck,
  Sparkles,
  Star,
  Tag,
  Trophy,
} from 'lucide-vue-next';
import { resolveMediaUrl } from '@/api/client';
import { themeStore } from '@/store/themeStore';
import { toast } from '@/store/toastStore';
import { formatDate, localeStore, t, translateSeededName } from '@/i18n';
import { formatScore, getRankMeta } from '@/utils/ranking';
import { isWrappedAvailable } from '@/utils/wrappedAvailability';
import { getSeasonAsset, getSeasonTrophyName } from '@/data/seasonAssets';
import {
  ACHIEVEMENTS_CATALOG,
  getAchievementIcon,
  getAvatarFrameMeta,
  getBannerThemeMeta,
  getUserRankInfo,
  resolveEquippedTitle,
} from '@/data/profileAssets';
import defaultAvatar from '@/assets/default-profile.png';
import CountUpScore from '@/components/fx/CountUpScore.vue';
import ScrambleText from '@/components/fx/ScrambleText.vue';
import TiltHoloCard from '@/components/fx/TiltHoloCard.vue';
import SeasonTrophy3D from '@/components/seasons/SeasonTrophy3D.vue';

const ALLOWED_THEMES = ['diamond', 'platinum', 'gold', 'silver', 'bronze', 'dirt'];
const ALLOWED_MIME_TYPES = new Set(['image/jpeg', 'image/png', 'image/webp']);
const MAX_AVATAR_BYTES = 5 * 1024 * 1024;

const props = defineProps({
  user: { type: Object, required: true },
  stats: { type: Object, default: () => ({}) },
  trophies: { type: Array, default: () => [] },
  loggingOut: { type: Boolean, default: false },
  uploadingAvatar: { type: Boolean, default: false },
});

const emit = defineEmits(['open-edit', 'upload-avatar', 'logout', 'inspect-trophy']);

const avatarInputRef = ref(null);
const avatarFailed = ref(false);
const cardCopied = ref(false);
let copiedTimer = null;

const isRu = computed(() => localeStore.isRu.value);
const wrappedOpen = isWrappedAvailable();

const activeCardTheme = computed(() => {
  const raw = String(props.user?.card_theme || 'diamond').toLowerCase();
  return ALLOWED_THEMES.includes(raw) ? raw : 'diamond';
});

const bannerMeta = computed(() => getBannerThemeMeta(props.user?.profile_banner_theme));
const frameMeta = computed(() => getAvatarFrameMeta(props.user?.avatar_frame));
const skinRankMeta = computed(() => getRankMeta(activeCardTheme.value));

const isDarkSurface = computed(() => {
  if (bannerMeta.value.id !== 'default' && typeof bannerMeta.value.isDark === 'boolean') {
    return bannerMeta.value.isDark;
  }
  return (
    themeStore.isDark.value ||
    activeCardTheme.value === 'diamond' ||
    activeCardTheme.value === 'platinum'
  );
});

const rankInfo = computed(() =>
  getUserRankInfo(props.user?.total_kxp ?? 0, props.user?.user_rank || '')
);
const streakDays = computed(() => Number(props.user?.streak_days ?? props.user?.current_streak ?? 0));
const equippedTitle = computed(() =>
  resolveEquippedTitle(props.user?.equipped_title, [], isRu.value)
);

const pinnedBadgeItems = computed(() => {
  const keys = Array.isArray(props.user?.pinned_badges) ? props.user.pinned_badges : [];
  return keys
    .slice(0, 6)
    .map((k) => ACHIEVEMENTS_CATALOG.find((a) => a.reward?.id === k || a.key === k))
    .filter(Boolean);
});

const pinnedTrophyItems = computed(() => {
  const pinned = Array.isArray(props.user?.pinned_trophies) ? props.user.pinned_trophies : [];
  if (pinned.length === 0) return [];
  return pinned.slice(0, 4).map((entry) => {
    if (typeof entry === 'string') {
      const matched = (props.trophies || []).find(
        (tr) => tr.id === entry || `${tr.season_code}:${tr.tier}` === entry || tr.season_code === entry
      );
      if (matched) return matched;
      const [code, tier] = entry.includes(':') ? entry.split(':') : [entry, 'SEASON_CHAMPION'];
      return { season_code: code, tier: tier || 'SEASON_CHAMPION' };
    }
    return {
      season_code: entry?.season_code || entry?.code || 'WINTER_2027',
      tier: entry?.tier || 'SEASON_CHAMPION',
    };
  });
});

const avatarSrc = computed(() => {
  const raw = props.user?.avatar_url;
  if (!avatarFailed.value && raw) {
    return resolveMediaUrl(raw) || defaultAvatar;
  }
  return defaultAvatar;
});

watch(
  () => props.user?.avatar_url,
  () => {
    avatarFailed.value = false;
  }
);

const hasAvgScoreGiven = computed(() => {
  const val = Number(props.stats?.avg_score_given);
  return (
    props.stats?.avg_score_given !== null &&
    props.stats?.avg_score_given !== undefined &&
    Number.isFinite(val) &&
    val > 0
  );
});

const avgRankMeta = computed(() => getRankMeta(props.stats?.avg_score_given || 0));

const roleLabel = computed(() => {
  const role = String(props.user?.role || '').toLowerCase();
  if (role === 'admin') return isRu.value ? 'Админ' : 'Admin';
  if (role === 'moderator') return isRu.value ? 'Модератор' : 'Moderator';
  return '';
});

const joinedFormatted = computed(() => formatDate(props.user?.created_at));
const joinedLabel = computed(() => {
  if (!joinedFormatted.value) return '';
  return isRu.value ? `С нами с ${joinedFormatted.value}` : `Joined ${joinedFormatted.value}`;
});
const addBioLabel = computed(() => (isRu.value ? 'Добавить био' : 'Add bio'));
const topCategoryLabel = computed(() => {
  const raw = props.stats?.top_category;
  return raw ? translateSeededName(raw) : '';
});

const isAvatarLocked = computed(() => Boolean(props.user?.avatar_locked));

function triggerAvatarPicker() {
  if (props.uploadingAvatar || isAvatarLocked.value) return;
  avatarInputRef.value?.click();
}

function onAvatarFileChange(event) {
  const input = event.target;
  const file = input?.files?.[0];
  if (input) input.value = '';
  if (!file || isAvatarLocked.value) return;

  const extAllowed = /\.(jpe?g|png|webp)$/i.test(file.name || '');
  if (!ALLOWED_MIME_TYPES.has(file.type) || !extAllowed) {
    toast.error(isRu.value ? 'Поддерживаются только JPEG, PNG и WEBP' : 'Only JPEG, PNG, and WEBP are supported');
    return;
  }
  if (file.size > MAX_AVATAR_BYTES) {
    toast.error(isRu.value ? 'Файл больше лимита в 5 МБ' : 'Image exceeds 5 MB limit');
    return;
  }

  emit('upload-avatar', file);
}

async function copyCriticCard() {
  const name = props.user?.username || t('common.anonymous');
  const url =
    typeof window !== 'undefined'
      ? `${window.location.origin}/u/${encodeURIComponent(name)}`
      : `/u/${name}`;
  const text = `${url}\nKOCKERS — @${name} · ${rankInfo.value.kxp} KXP`;

  let ok = false;
  try {
    if (typeof navigator !== 'undefined' && navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(url);
      ok = true;
    }
  } catch {
    ok = false;
  }

  if (!ok && typeof document !== 'undefined') {
    try {
      const textarea = document.createElement('textarea');
      textarea.value = text;
      textarea.setAttribute('readonly', '');
      textarea.style.position = 'fixed';
      textarea.style.opacity = '0';
      document.body.appendChild(textarea);
      textarea.select();
      ok = document.execCommand('copy');
      document.body.removeChild(textarea);
    } catch {
      ok = false;
    }
  }

  if (ok) {
    cardCopied.value = true;
    toast.success(t('toast.profileShareCopied'));
    if (copiedTimer) clearTimeout(copiedTimer);
    copiedTimer = setTimeout(() => {
      cardCopied.value = false;
    }, 2200);
  } else {
    toast.error(t('toast.copyFailed'));
  }
}

onUnmounted(() => {
  if (copiedTimer) {
    clearTimeout(copiedTimer);
    copiedTimer = null;
  }
});
</script>
