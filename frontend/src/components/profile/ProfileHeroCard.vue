<template>
  <TiltHoloCard
    :max-tilt="4.5"
    :scale="1.008"
    :tier="activeCardTheme"
  >
    <div
      class="card-tier relative flex flex-row overflow-visible"
      :class="`card-tier-${activeCardTheme}`"
    >
      <!-- Top Masking Tape Accent -->
      <div
        class="street-tape pointer-events-none absolute -top-2.5 left-10 z-20 h-5 w-24 -rotate-2 rounded-full"
        aria-hidden="true"
      />

      <!-- Clipped Inner Container (prevents side-border artifacts on rounded cards) -->
      <div class="relative flex min-w-0 flex-1 flex-row overflow-hidden rounded-[22px]">
        <!-- Main Card Body -->
        <div class="relative min-w-0 flex-1 p-6 sm:p-9">
          <!-- Tier Texture Layer -->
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

          <!-- Specular Foil Glare -->
          <div
            class="card-foil-glare"
            :class="`card-foil-glare-${activeCardTheme}`"
            aria-hidden="true"
          />

          <!-- Print Registration Crop Marks -->
          <div
            class="poster-crop-mark left-3 top-3 z-10"
            :class="isDarkFoilCard ? '!text-white/45' : ''"
            aria-hidden="true"
          />
          <div
            class="poster-crop-mark bottom-3 right-3 z-10"
            :class="isDarkFoilCard ? '!text-white/45' : ''"
            aria-hidden="true"
          />

          <!-- Top Header: Identity + Actions -->
          <div class="relative z-10 flex flex-col gap-6 xl:flex-row xl:items-start xl:justify-between">
            <!-- Left: Avatar & User Identity -->
            <div class="flex min-w-0 flex-1 flex-col gap-5 sm:flex-row sm:items-start">
              <!-- Quick-Upload Avatar Circle -->
              <div class="relative shrink-0 self-start">
                <input
                  ref="avatarInputRef"
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  class="sr-only"
                  :aria-label="t('profile.uploadAvatar')"
                  @change="onAvatarFileChange"
                />
                <button
                  type="button"
                  :disabled="uploadingAvatar"
                  class="group/avatar relative block h-24 w-24 cursor-pointer overflow-hidden rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] shadow-[4px_4px_0px_var(--kr-shadow)] transition-transform duration-200 hover:-translate-y-0.5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--tier-accent)]"
                  :aria-label="user?.avatar_url ? t('profile.changeAvatar') : t('profile.uploadAvatar')"
                  @click="triggerAvatarPicker"
                >
                  <img
                    :src="avatarSrc"
                    :alt="user?.username || t('nav.profile')"
                    class="h-full w-full object-cover transition-transform duration-300 group-hover/avatar:scale-105"
                    @error="avatarFailed = true"
                  />
                  <span
                    class="absolute inset-0 flex flex-col items-center justify-center gap-0.5 bg-[#111014]/65 text-[#FFFBFB] transition-opacity duration-200"
                    :class="uploadingAvatar ? 'opacity-100' : 'opacity-0 group-hover/avatar:opacity-100 group-focus-visible/avatar:opacity-100'"
                  >
                    <Loader2 v-if="uploadingAvatar" class="h-6 w-6 animate-spin" />
                    <Camera v-else class="h-6 w-6" />
                  </span>
                </button>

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

              <!-- User Info & Badges -->
              <div class="min-w-0 flex-1">
                <div class="flex flex-wrap items-center gap-2">
                  <!-- Critic Level Pill -->
                  <span
                    class="inline-flex max-w-full items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]"
                  >
                    <component :is="criticLevel.icon" class="h-3.5 w-3.5 shrink-0" />
                    <span class="truncate">{{ criticLevel.label }}</span>
                  </span>

                  <!-- Role Pill (admin / moderator) -->
                  <span
                    v-if="roleLabel"
                    class="inline-flex max-w-full items-center gap-1 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-crimson)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-wider text-[#FFFBFB] shadow-[2px_2px_0px_var(--kr-shadow)]"
                  >
                    <ShieldCheck class="h-3.5 w-3.5 shrink-0" />
                    <span>{{ roleLabel }}</span>
                  </span>

                  <!-- Pass Foil Skin Pill -->
                  <span
                    class="inline-flex max-w-full items-center gap-1.5 rounded-full border px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
                    :class="
                      isDarkFoilCard
                        ? 'border-white/25 bg-black/25 text-[#FFFBFB]'
                        : 'border-[#240A07]/25 bg-[#FFFBFB]/80 text-[#240A07]'
                    "
                  >
                    <span>{{ skinRankMeta.label }} · {{ skinRankMeta.edition }}</span>
                  </span>
                </div>

                <!-- Username -->
                <h1
                  class="mt-2.5 font-display text-3xl font-extrabold leading-tight tracking-tight [overflow-wrap:anywhere] sm:text-4xl"
                  :class="isDarkFoilCard ? 'text-[#FFFBFB]' : 'text-[#240A07]'"
                >
                  {{ user?.username }}
                </h1>

                <!-- Bio Block or Quick Add Bio CTA -->
                <div v-if="user?.bio" class="mt-3 max-w-2xl">
                  <p
                    class="rounded-[20px] border px-4 py-2.5 text-sm font-medium leading-relaxed whitespace-pre-line [overflow-wrap:anywhere]"
                    :class="
                      isDarkFoilCard
                        ? 'border-white/20 bg-black/25 text-white/90'
                        : 'border-[#240A07]/20 bg-[#FFFBFB]/75 text-[#240A07]'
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
                      isDarkFoilCard
                        ? 'border-white/35 bg-white/10 text-white/85 hover:bg-white/20'
                        : 'border-[#240A07]/35 bg-[#FFFBFB]/70 text-[#4E140E] hover:bg-[#FFFBFB]'
                    "
                    @click="emit('open-edit', 'profile')"
                  >
                    <PenLine class="h-3 w-3 shrink-0" />
                    <span>{{ addBioLabel }}</span>
                  </button>
                </div>

                <!-- Meta Line: Email, Registration Date, Top Category -->
                <div class="mt-3.5 flex flex-wrap items-center gap-x-4 gap-y-2">
                  <span
                    class="inline-flex min-w-0 max-w-full items-center gap-1.5 font-mono text-xs font-bold [overflow-wrap:anywhere]"
                    :class="mutedAccentClass"
                  >
                    <Mail class="h-3.5 w-3.5 shrink-0" />
                    <span class="[overflow-wrap:anywhere]">{{ user?.email }}</span>
                  </span>

                  <span
                    v-if="joinedFormatted"
                    class="inline-flex items-center gap-1.5 font-mono text-xs font-bold"
                    :class="isDarkFoilCard ? 'text-white/75' : 'text-[#4E140E]'"
                  >
                    <Calendar class="h-3.5 w-3.5 shrink-0" />
                    <span>{{ joinedLabel }}</span>
                  </span>

                  <span
                    v-if="topCategoryLabel"
                    class="inline-flex max-w-full items-center gap-1.5 rounded-full border px-3 py-0.5 font-mono text-[11px] font-bold"
                    :class="
                      isDarkFoilCard
                        ? 'border-white/25 bg-white/10 text-[#FFFBFB]'
                        : 'border-[#240A07]/25 bg-[#FFFBFB]/80 text-[#240A07]'
                    "
                  >
                    <Tag class="h-3 w-3 shrink-0" />
                    <span class="truncate">{{ t('profile.favoriteCategory') }}: {{ topCategoryLabel }}</span>
                  </span>
                </div>
              </div>
            </div>

            <!-- Right: Action Buttons (all rounded-full, cursor-pointer) -->
            <div class="flex flex-wrap items-center gap-2.5 self-start xl:justify-end">
              <button
                type="button"
                class="btn-street bg-[var(--tier-accent)] px-4 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                @click="emit('open-edit', 'profile')"
              >
                <Pencil class="h-3.5 w-3.5 shrink-0" />
                <span>{{ t('profile.editProfile') }}</span>
              </button>

              <button
                type="button"
                class="btn-street bg-[var(--kr-surface)] px-4 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
                @click="copyCriticCard"
              >
                <Check v-if="cardCopied" class="h-3.5 w-3.5 shrink-0 text-[var(--tier-bar)]" />
                <Copy v-else class="h-3.5 w-3.5 shrink-0" />
                <span>{{ cardCopied ? t('common.copied') : copyCardLabel }}</span>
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

          <!-- 4 Collectible Stat Stamps -->
          <div class="relative z-10 mt-8 grid gap-3.5 sm:grid-cols-2 lg:grid-cols-4">
            <!-- 1. Ratings Count -->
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

            <!-- 2. Avg Score Given + Mini Rank Pill -->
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

            <!-- 3. Favorites Count -->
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

            <!-- 4. Created Objects Count -->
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

        <!-- Crisp 2px Vertical Divider (separate from rounded container) -->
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
  Award,
  Calendar,
  Camera,
  Check,
  Compass,
  Copy,
  Crown,
  Heart,
  Layers,
  Loader2,
  LogOut,
  Mail,
  PenLine,
  Pencil,
  ShieldCheck,
  Sparkles,
  Star,
  Tag,
  Zap,
} from 'lucide-vue-next';
import { resolveMediaUrl } from '@/api/client';
import { themeStore } from '@/store/themeStore';
import { toast } from '@/store/toastStore';
import { formatDate, localeStore, t, translateSeededName } from '@/i18n';
import { formatScore, getRankMeta } from '@/utils/ranking';
import defaultAvatar from '@/assets/default-profile.png';
import CountUpScore from '@/components/fx/CountUpScore.vue';
import ScrambleText from '@/components/fx/ScrambleText.vue';
import TiltHoloCard from '@/components/fx/TiltHoloCard.vue';

const ALLOWED_THEMES = ['diamond', 'platinum', 'gold', 'silver', 'bronze', 'dirt'];
const ALLOWED_MIME_TYPES = new Set(['image/jpeg', 'image/png', 'image/webp']);
const MAX_AVATAR_BYTES = 5 * 1024 * 1024;

const props = defineProps({
  user: {
    type: Object,
    required: true,
  },
  stats: {
    type: Object,
    default: () => ({}),
  },
  loggingOut: {
    type: Boolean,
    default: false,
  },
  uploadingAvatar: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(['open-edit', 'upload-avatar', 'logout']);

const avatarInputRef = ref(null);
const avatarFailed = ref(false);
const cardCopied = ref(false);
let copiedTimer = null;

const activeCardTheme = computed(() => {
  const raw = String(props.user?.card_theme || 'diamond').toLowerCase();
  return ALLOWED_THEMES.includes(raw) ? raw : 'diamond';
});

const skinRankMeta = computed(() => getRankMeta(activeCardTheme.value));

const isDarkFoilCard = computed(
  () =>
    themeStore.isDark.value ||
    activeCardTheme.value === 'diamond' ||
    activeCardTheme.value === 'platinum'
);

const DARK_FOIL_ACCENT_TEXT = {
  diamond: 'text-[#A4FBF4]',
  platinum: 'text-[#B9D6F8]',
  gold: 'text-[#F7D76B]',
  silver: 'text-[#C8DAEE]',
  bronze: 'text-[#EBB07F]',
  dirt: 'text-[#DEC7B0]',
};

const mutedAccentClass = computed(() =>
  isDarkFoilCard.value
    ? DARK_FOIL_ACCENT_TEXT[activeCardTheme.value] || 'text-[#A4FBF4]'
    : 'text-[#4E140E]'
);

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

const criticLevel = computed(() => {
  const count = Number(props.stats?.ratings_count || 0);
  const ru = localeStore.isRu.value;
  if (count >= 25) return { label: ru ? 'Легенда' : 'Legend', icon: Crown };
  if (count >= 10) return { label: ru ? 'Мастер вердиктов' : 'Verdict Master', icon: Award };
  if (count >= 5) return { label: ru ? 'Куратор' : 'Curator', icon: Compass };
  if (count >= 1) return { label: ru ? 'Уличный критик' : 'Street Critic', icon: Zap };
  return { label: ru ? 'Новичок' : 'Newcomer', icon: Sparkles };
});

const roleLabel = computed(() => {
  const role = String(props.user?.role || '').toLowerCase();
  const ru = localeStore.isRu.value;
  if (role === 'admin') return ru ? 'Админ' : 'Admin';
  if (role === 'moderator') return ru ? 'Модератор' : 'Moderator';
  return '';
});

const joinedFormatted = computed(() => formatDate(props.user?.created_at));
const joinedLabel = computed(() => {
  if (!joinedFormatted.value) return '';
  return localeStore.isRu.value
    ? `С нами с ${joinedFormatted.value}`
    : `Joined ${joinedFormatted.value}`;
});

const addBioLabel = computed(() =>
  localeStore.isRu.value ? 'Добавить био' : 'Add bio'
);

const copyCardLabel = computed(() =>
  localeStore.isRu.value ? 'Поделиться карточкой' : t('profile.copyCardBtn')
);

const topCategoryLabel = computed(() => {
  const raw = props.stats?.top_category;
  return raw ? translateSeededName(raw) : '';
});

function triggerAvatarPicker() {
  if (props.uploadingAvatar) return;
  avatarInputRef.value?.click();
}

function onAvatarFileChange(event) {
  const input = event.target;
  const file = input?.files?.[0];
  if (input) input.value = '';
  if (!file) return;

  const ru = localeStore.isRu.value;
  const extAllowed = /\.(jpe?g|png|webp)$/i.test(file.name || '');
  if (!ALLOWED_MIME_TYPES.has(file.type) && !extAllowed) {
    toast.error(ru ? 'Поддерживаются только JPEG, PNG и WEBP' : 'Only JPEG, PNG, and WEBP are supported');
    return;
  }
  if (file.size > MAX_AVATAR_BYTES) {
    toast.error(ru ? 'Файл больше лимита в 5 МБ' : 'Image exceeds 5 MB limit');
    return;
  }

  emit('upload-avatar', file);
}

function buildShareCardText() {
  const ru = localeStore.isRu.value;
  const name = props.user?.username || t('common.anonymous');
  const ratingsCount = Number(props.stats?.ratings_count || 0);
  const favoritesCount = Number(props.stats?.favorites_count || 0);
  const createdCount = Number(props.stats?.created_items_count || 0);
  const avgScore = hasAvgScoreGiven.value
    ? `${formatScore(props.stats?.avg_score_given)} / 25.00 (${avgRankMeta.value.label})`
    : '—';

  const lines = ru
    ? [
        `KOCKERS CRITIC PASS — @${name}`,
        `Уровень: ${criticLevel.value.label}`,
        `Оценок: ${ratingsCount} • Средний балл: ${avgScore}`,
        `Избранное: ${favoritesCount} • Создано объектов: ${createdCount}`,
      ]
    : [
        `KOCKERS CRITIC PASS — @${name}`,
        `Level: ${criticLevel.value.label}`,
        `Verdicts: ${ratingsCount} • Avg Score: ${avgScore}`,
        `Favorites: ${favoritesCount} • Objects: ${createdCount}`,
      ];

  if (topCategoryLabel.value) {
    lines.push(
      ru
        ? `Любимая тема: ${topCategoryLabel.value}`
        : `Top Category: ${topCategoryLabel.value}`
    );
  }
  if (props.user?.bio) {
    lines.push(`«${props.user.bio}»`);
  }
  return lines.join('\n');
}

async function copyCriticCard() {
  const text = buildShareCardText();
  let ok = false;

  try {
    if (typeof navigator !== 'undefined' && navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(text);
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
    toast.success(t('toast.cardCopied'));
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
