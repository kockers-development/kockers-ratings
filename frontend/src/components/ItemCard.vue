<template>
  <TiltHoloCard
    :max-tilt="5"
    :scale="1.012"
    :tier="tierKey"
    class="h-full min-w-0"
  >
    <router-link
      :to="rateRoute"
      class="card-tier group relative flex h-full min-w-0 flex-col overflow-visible rounded-full"
      :class="`card-tier-${tierKey}`"
    >
      <!-- Inner Clipped Tier Texture Layer -->
      <div
        class="pointer-events-none absolute inset-0 z-0 overflow-hidden rounded-[inherit]"
        aria-hidden="true"
      >
        <div
          v-if="tierKey === 'diamond' || tierKey === 'platinum'"
          class="foil-glitter-light h-full w-full opacity-35"
        />
        <div
          v-else-if="tierKey === 'gold'"
          class="foil-glitter-gold h-full w-full opacity-75"
        />
        <div
          v-else-if="tierKey === 'dirt'"
          class="bg-halftone h-full w-full opacity-45"
        />
        <div
          v-else-if="tierKey === 'unrated'"
          class="bg-halftone h-full w-full opacity-25"
        />
      </div>

      <!-- Inner Clipped Specular Foil Glare Layer (strictly inside 2px outline) -->
      <div
        class="pointer-events-none absolute inset-0 z-[15] overflow-hidden rounded-[inherit]"
        aria-hidden="true"
      >
        <div
          class="card-foil-glare"
          :class="`card-foil-glare-${tierKey}`"
        />
      </div>

      <!-- Top Half of Capsule: Full-Bleed Cover down to Horizontal Capsule Seam -->
      <div class="relative z-10 shrink-0">
        <div class="foil-sheen relative aspect-[1/0.96] w-full overflow-hidden rounded-t-[9999px] border-b-2 border-[var(--kr-outline)]">
          <template v-if="coverUrl && !imgFailed">
            <img
              :key="coverUrl"
              :src="coverUrl"
              :alt="item.title"
              loading="lazy"
              decoding="async"
              class="h-full w-full object-cover transition-transform duration-500 ease-out group-hover:scale-[1.06]"
              @error="onImgError"
            />
            <!-- Subtle bottom scrim ONLY when real cover photo exists -->
            <div
              class="pointer-events-none absolute inset-x-0 bottom-0 h-16 bg-gradient-to-t from-[#0B1536]/40 to-transparent"
              aria-hidden="true"
            />
          </template>

          <!-- Tier-Adaptive Vinyl No-Cover Placeholder (zero dark scrim) -->
          <div
            v-else
            class="relative flex h-full w-full flex-col items-center justify-center p-5 text-center"
            :class="isDarkCardSurface ? 'bg-[#0D1635]' : 'bg-[#E6EEFF]'"
          >
            <div
              class="pointer-events-none absolute inset-0"
              :class="isDarkCardSurface ? 'opacity-20' : 'bg-halftone opacity-85'"
              :style="
                isDarkCardSurface
                  ? {
                      backgroundImage: 'radial-gradient(rgba(255, 255, 255, 0.24) 1.2px, transparent 1.2px)',
                      backgroundSize: '12px 12px',
                    }
                  : undefined
              "
              aria-hidden="true"
            />
            <div
              class="relative z-10 flex aspect-square w-[76%] flex-col items-center justify-center rounded-full border-2 border-dashed p-3"
              :class="isDarkCardSurface ? 'border-white/20' : 'border-[#0B1536]/22'"
            >
              <span
                class="font-display text-xl font-extrabold tracking-tight"
                :class="isDarkCardSurface ? 'text-white/30' : 'text-[#0B1536]/28'"
              >
                KOCKERS
              </span>
              <span
                class="mt-1.5 rounded-full border px-2.5 py-0.5 font-mono text-[9px] font-bold uppercase tracking-widest"
                :class="
                  isDarkCardSurface
                    ? 'border-white/25 bg-white/10 text-white/80'
                    : 'border-[#0B1536]/35 bg-[#FFFFFF] text-[#33457A]'
                "
              >
                {{ t('common.noCover') }}
              </span>
            </div>
          </div>

          <!-- Optional Favorite Toggle (anchored neatly on upper-right edge) -->
        </div>
        <button
          v-if="showFavorite"
          type="button"
          class="btn-street absolute right-4 top-5 z-20 h-9 w-9 p-0"
          :class="
            isFav
              ? 'bg-[var(--kr-crimson)] text-[#FFFFFF]'
              : 'bg-[var(--kr-surface)] text-[var(--kr-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]'
          "
          :aria-label="isFav ? t('rate.removeFavorite') : t('rate.saveFavorite')"
          @click.prevent.stop="onFavoriteClick"
        >
          <Heart class="h-4 w-4" :class="isFav ? 'fill-current' : ''" />
        </button>
      </div>

      <!-- Capsule Center Seam: Centered Larger 3D Rank Medal (or Open-Vote Pill) -->
      <div
        class="relative z-20 flex items-center justify-center px-5"
        :class="hasRatings ? '-mt-11 -mb-1 sm:-mt-12' : '-mt-4'"
      >
        <!-- Floating 3D Spinning Medal + Starburst -->
        <div
          v-if="hasRatings"
          class="tilt-parallax-medal pointer-events-none flex h-[88px] w-[88px] shrink-0 items-center justify-center sm:h-[96px] sm:w-[96px]"
        >
          <img
            :src="rankMeta.svg"
            alt=""
            aria-hidden="true"
            class="animate-spin-slow group-hover-spin-fast absolute inset-0 h-full w-full object-contain"
            :class="
              tierKey === 'platinum'
                ? 'drop-shadow-[0_0_8px_rgba(185,214,248,0.65)]'
                : 'drop-shadow-[3px_3px_0px_var(--kr-shadow)]'
            "
          />
          <img
            :src="rankMeta.gif"
            :alt="rankMeta.label"
            class="medal-gif medal-gif-hover relative z-10 h-[70px] w-[70px] object-contain sm:h-[76px] sm:w-[76px]"
          />
        </div>
        <div
          v-else
          class="score-badge-pill bg-[var(--tier-accent)] text-xs uppercase tracking-wider text-[var(--tier-contrast-ink)]"
        >
          {{ t('common.openVote') }}
        </div>
      </div>

      <!-- Bottom Half of Capsule: Centered Typography + Pill CTA -->
      <div class="relative z-10 flex min-w-0 flex-1 flex-col items-center justify-between gap-3 px-6 pb-6 pt-2.5 text-center">
          <div class="flex min-w-0 w-full flex-col items-center">
            <div class="flex flex-wrap items-center justify-center gap-1.5">
              <span
                v-if="item.subcategory?.name"
                class="max-w-[min(100%,140px)] truncate rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
                :class="
                  isDarkCardSurface
                    ? 'border-white/25 bg-white/10 text-[#E6F7FF]'
                    : 'border-[#0B1536] bg-[#FFFFFF]/90 text-[#33457A]'
                "
              >
                {{ translateSeededName(item.subcategory.name) }}
              </span>
              <span
                v-if="hasRatings"
                class="inline-flex items-center gap-1 rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
                :class="`foil-spine-${tierKey}`"
              >
                {{ rankMeta.label }}
              </span>
              <span
                v-else
                class="inline-flex items-center gap-1 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--kr-ink)]"
              >
                {{ t('common.firstVote') }}
              </span>
              <span
                v-if="containerCountLabel"
                class="inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
                :class="
                  isDarkCardSurface
                    ? 'border-white/25 bg-white/10 text-[#E6F7FF]'
                    : 'border-[#0B1536] bg-[#FFFFFF]/90 text-[#33457A]'
                "
              >
                {{ containerCountLabel }}
              </span>
              <SeasonSticker
                v-for="(badge, bIdx) in seasonBadges"
                :key="bIdx"
                :season-code="badge.seasonCode"
                :rank="badge.rank"
                :label-override="badge.label"
                size="xs"
              />
            </div>

            <h3
              class="mt-2 line-clamp-2 w-full [overflow-wrap:anywhere] font-display text-[17px] font-extrabold leading-snug transition-colors sm:text-lg"
              :class="
                isDarkCardSurface
                  ? 'text-[#F5F8FF] group-hover:text-[var(--tier-accent)]'
                  : 'text-[#0B1536] group-hover:text-[var(--kr-crimson-ink)]'
              "
            >
              {{ item.title }}
            </h3>

            <p
              v-if="metaLine"
              class="mt-1 w-full min-w-0 font-mono text-[11px] font-bold leading-snug [overflow-wrap:anywhere]"
              :class="isDarkCardSurface ? 'text-white/75' : 'text-[#33457A]'"
            >
              {{ metaLine }}
            </p>
          </div>

          <!-- Compact Capsule Footer Pill: Votes + Arrow -->
          <div
            class="mt-1 inline-flex items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] py-1 pl-3.5 pr-1 shadow-[2px_2px_0px_var(--kr-shadow)]"
            :class="isDarkCardSurface ? 'bg-white/10 text-[#F5F8FF]' : 'bg-[var(--kr-surface)] text-[#0B1536]'"
          >
            <span class="font-mono text-[10.5px] font-bold uppercase tracking-wider">
              {{ votesLabel }}
            </span>
            <span
              class="flex h-7 w-7 shrink-0 items-center justify-center overflow-hidden rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]"
            >
              <ArrowUpRight class="h-3.5 w-3.5 transition-transform duration-200 group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
            </span>
          </div>
      </div>
    </router-link>
  </TiltHoloCard>
</template>

<script setup>
import { computed, ref } from 'vue';
import { ArrowUpRight, Heart } from 'lucide-vue-next';
import { resolveMediaUrl } from '@/api/client';
import { themeStore } from '@/store/themeStore';
import { t, tp, translateSeededName } from '@/i18n';
import { getRankMeta } from '@/utils/ranking';
import { SEASON_ASSETS } from '@/data/seasonAssets';
import SeasonSticker from '@/components/seasons/SeasonSticker.vue';
import TiltHoloCard from '@/components/fx/TiltHoloCard.vue';

const props = defineProps({
  item: {
    type: Object,
    required: true,
  },
  categoryId: {
    type: [String, Number],
    default: '',
  },
  showFavorite: {
    type: Boolean,
    default: false,
  },
  favorited: {
    type: Boolean,
    default: null,
  },
});

const emit = defineEmits(['toggle-favorite']);
const imgFailed = ref(false);
const coverIdx = ref(0);

const coverCandidates = computed(() => {
  const list = [
    resolveMediaUrl(props.item?.photo?.thumbnail_url || ''),
    resolveMediaUrl(props.item?.photo?.url || ''),
  ].filter(Boolean);
  return [...new Set(list)];
});

const coverUrl = computed(() => coverCandidates.value[coverIdx.value] || '');

function onImgError() {
  if (coverIdx.value + 1 < coverCandidates.value.length) {
    coverIdx.value += 1;
    return;
  }
  imgFailed.value = true;
}

const hasRatings = computed(
  () =>
    props.item?.avg_result !== null &&
    props.item?.avg_result !== undefined &&
    (Number(props.item?.ratings_count || 0) > 0 ||
      (props.item?.item_kind === 'container' &&
        Number(props.item?.children_rated_count || 0) > 0))
);

const rankMeta = computed(() => getRankMeta(props.item?.icon || props.item?.avg_result));
const tierKey = computed(() => (hasRatings.value ? rankMeta.value.key : 'unrated'));
const isDarkCardSurface = computed(
  () => themeStore.isDark.value || (hasRatings.value && Boolean(rankMeta.value.isDarkCard))
);

const scorePercent = computed(() => {
  if (!hasRatings.value) return 0;
  const val = Number(props.item?.avg_result || 0);
  if (!Number.isFinite(val) || val <= 0) return 0;
  return Math.min(100, Math.max(4, Math.round((val / 25) * 100)));
});

const isFav = computed(() =>
  props.favorited !== null ? props.favorited : Boolean(props.item?.is_favorite)
);

function onFavoriteClick(e) {
  if (typeof window !== 'undefined') {
    const dark = themeStore.isDark.value;
    window.dispatchEvent(
      new CustomEvent('kockers:spark', {
        detail: {
          x: e?.clientX,
          y: e?.clientY,
          count: 12,
          color: isFav.value ? (dark ? '#F5F8FF' : '#0B1536') : dark ? '#FF5C97' : '#FF4D8D',
          boost: true,
        },
      })
    );
  }
  emit('toggle-favorite', props.item);
}

const votesLabel = computed(() => {
  const count = Number(props.item?.ratings_count || 0);
  return tp('common.votes', count);
});

const containerCountLabel = computed(() => {
  if (props.item?.item_kind !== 'container') return '';
  const count = Number(props.item?.children_count || 0);
  if (count <= 0) return '';
  const tpl = props.item?.subcategory?.category?.meta_template;
  const key = tpl === 'music' ? 'catalog.tracksCount' : 'catalog.partsCount';
  return tp(key, count);
});

const metaLine = computed(() => {
  const parts = [];
  if (props.item?.creator?.name) {
    parts.push(String(props.item.creator.name).trim());
  }
  if (props.item?.release_year !== null && props.item?.release_year !== undefined && props.item?.release_year !== '') {
    parts.push(String(props.item.release_year));
  }
  return parts.filter(Boolean).join(' · ');
});

const seasonBadges = computed(() => {
  const raw = props.item?.season_badges;
  if (!Array.isArray(raw) || raw.length === 0) return [];
  return raw.slice(0, 2).map((entry) => {
    if (typeof entry === 'string') {
      const upper = entry.toUpperCase();
      const matched = SEASON_ASSETS.find(
        (s) => upper.includes(s.stamp) || upper.includes(s.code)
      );
      return {
        seasonCode: matched ? matched.code : 'WINTER_2027',
        rank: '',
        label: entry,
      };
    }
    return {
      seasonCode: entry?.season_code || entry?.code || 'WINTER_2027',
      rank: entry?.rank || '',
      label: entry?.label || '',
    };
  });
});

const rateRoute = computed(() => {
  const catId =
    props.item?.subcategory?.category_id ||
    props.item?.subcategory?.category?.id ||
    props.categoryId ||
    'archive';
  const subId = props.item?.subcategory_id || props.item?.subcategory?.id || 'general';
  return {
    name: 'rate',
    params: {
      category_id: String(catId),
      subcategory_id: String(subId),
      item_id: String(props.item.id),
    },
  };
});
</script>
