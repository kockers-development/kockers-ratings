<template>
  <div class="card-tier-arch-host h-full min-w-0">
    <TiltHoloCard
      :max-tilt="5"
      :scale="1.012"
      :tier="tierKey"
      class="h-full min-w-0"
    >
      <router-link
        :to="rateRoute"
        class="card-tier card-tier-arch group relative flex h-full min-w-0 flex-col overflow-visible"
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

        <!-- Inner Clipped Specular Foil Glare Layer (strictly inside 2px arch outline) -->
        <div
          class="pointer-events-none absolute inset-0 z-[15] overflow-hidden rounded-[inherit]"
          aria-hidden="true"
        >
          <div
            class="card-foil-glare"
            :class="`card-foil-glare-${tierKey}`"
          />
        </div>

        <!-- Vinyl Arch Bleed: Full-bleed Arch Dome Cover -->
        <div class="vinyl-arch-cover foil-sheen relative z-10 aspect-[1/1.02] w-full shrink-0 overflow-hidden border-b-2 border-[var(--kr-outline)]">
          <template v-if="coverUrl && !imgFailed">
            <img
              :src="coverUrl"
              :alt="item.title"
              loading="lazy"
              class="h-full w-full object-cover transition-transform duration-500 ease-out group-hover:scale-[1.06]"
              @error="imgFailed = true"
            />
            <!-- Subtle bottom scrim ONLY when real cover photo exists -->
            <div
              class="pointer-events-none absolute inset-x-0 bottom-0 h-16 bg-gradient-to-t from-[#140A12]/40 to-transparent"
              aria-hidden="true"
            />
          </template>

          <!-- Tier-Adaptive Vinyl No-Cover Placeholder (zero dark scrim) -->
          <div
            v-else
            class="relative flex h-full w-full flex-col items-center justify-center p-5 text-center"
            :class="isDarkCardSurface ? 'bg-[#141A29]' : 'bg-[#FAF3EE]'"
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
              :class="isDarkCardSurface ? 'border-white/20' : 'border-[#240A07]/22'"
            >
              <span
                class="font-display text-xl font-extrabold tracking-tight"
                :class="isDarkCardSurface ? 'text-white/30' : 'text-[#240A07]/28'"
              >
                KOCKERS
              </span>
              <span
                class="mt-1.5 rounded-full border px-2.5 py-0.5 font-mono text-[9px] font-bold uppercase tracking-widest"
                :class="
                  isDarkCardSurface
                    ? 'border-white/25 bg-white/10 text-white/80'
                    : 'border-[#240A07]/35 bg-[#FFFBFB] text-[#4E140E]'
                "
              >
                {{ t('common.noCover') }}
              </span>
            </div>
          </div>

          <!-- Optional Favorite Toggle (top-right inside arch) -->
          <button
            v-if="showFavorite"
            type="button"
            class="btn-street absolute right-3 top-3 z-20 h-9 w-9 p-0"
            :class="
              isFav
                ? 'bg-[var(--kr-crimson)] text-[#FFFBFB]'
                : 'bg-[var(--kr-surface)] text-[var(--kr-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]'
            "
            :aria-label="isFav ? t('rate.removeFavorite') : t('rate.saveFavorite')"
            @click.prevent.stop="onFavoriteClick"
          >
            <Heart class="h-4 w-4" :class="isFav ? 'fill-current' : ''" />
          </button>
        </div>

        <!-- Seam Stickers (anchored on cover/footer seam, never blocking center artwork) -->
        <div class="relative z-20 -mt-5 flex items-center justify-between gap-2 px-4">
          <div
            v-if="hasRatings"
            class="inline-flex items-center rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-1 font-mono text-sm font-bold leading-tight tracking-tight tabular-nums"
            :class="isDarkCardSurface ? 'sticker-diecut-sm' : 'shadow-[3px_3px_0px_var(--kr-shadow)]'"
            :style="{ backgroundColor: rankMeta.bg, color: rankMeta.text }"
          >
            {{ formatScore(item.avg_result) }}
          </div>
          <div
            v-else
            class="inline-flex items-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3.5 py-1 font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-contrast-ink)] shadow-[3px_3px_0px_var(--kr-shadow)]"
          >
            {{ t('common.openVote') }}
          </div>

          <!-- Floating 3D Spinning Medal + Starburst -->
          <div
            v-if="hasRatings"
            class="tilt-parallax-medal pointer-events-none -my-4 -mr-1 flex h-[78px] w-[78px] shrink-0 items-center justify-center sm:h-[84px] sm:w-[84px]"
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
              class="medal-gif medal-gif-hover relative z-10 h-[62px] w-[62px] object-contain sm:h-[68px] sm:w-[68px]"
            />
          </div>
        </div>

        <!-- Clean Uncluttered Lower Content Area -->
        <div class="relative z-10 flex min-w-0 flex-1 flex-col justify-between gap-3 px-4 pb-4 pt-3">
          <div class="min-w-0">
            <div class="flex flex-wrap items-center gap-1.5">
              <span
                v-if="item.subcategory?.name"
                class="max-w-[min(100%,140px)] truncate rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
                :class="
                  isDarkCardSurface
                    ? 'border-white/25 bg-white/10 text-[#E6F7FF]'
                    : 'border-[#240A07] bg-[#FFFBFB]/85 text-[#4E140E]'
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
            </div>

            <h3
              class="mt-2 line-clamp-2 [overflow-wrap:anywhere] font-display text-[17px] font-extrabold leading-snug transition-colors sm:text-lg"
              :class="
                isDarkCardSurface
                  ? 'text-[#FFFBFB] group-hover:text-[var(--tier-accent)]'
                  : 'text-[#240A07] group-hover:text-[#A8362C]'
              "
            >
              {{ item.title }}
            </h3>
          </div>

          <!-- Bottom Mini Score Scale + Action Row -->
          <div class="pt-1">
            <div
              class="h-2 w-full overflow-hidden rounded-full border"
              :class="isDarkCardSurface ? 'border-white/25 bg-white/10' : 'border-[#240A07]/30 bg-[#240A07]/8'"
            >
              <div
                class="h-full rounded-full transition-all duration-300"
                :style="{
                  width: `${scorePercent}%`,
                  backgroundColor: hasRatings ? rankMeta.bg : 'var(--tier-accent, #A3D842)',
                }"
              />
            </div>

            <div class="mt-2.5 flex items-center justify-between gap-2">
              <span
                class="font-mono text-[11px] font-bold uppercase tracking-wider"
                :class="isDarkCardSurface ? 'text-white/80' : 'text-[#4E140E]'"
              >
                {{ votesLabel }}
              </span>

              <span
                class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)] transition-transform duration-200 group-hover:translate-x-0.5 group-hover:-translate-y-0.5"
              >
                <ArrowUpRight class="h-4 w-4" />
              </span>
            </div>
          </div>
        </div>
      </router-link>
    </TiltHoloCard>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import { ArrowUpRight, Heart } from 'lucide-vue-next';
import { resolveMediaUrl } from '@/api/client';
import { themeStore } from '@/store/themeStore';
import { t, tp, translateSeededName } from '@/i18n';
import { formatScore, getRankMeta } from '@/utils/ranking';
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

const coverUrl = computed(() =>
  resolveMediaUrl(props.item?.photo?.thumbnail_url || props.item?.photo?.url || '')
);

const hasRatings = computed(
  () =>
    props.item?.avg_result !== null &&
    props.item?.avg_result !== undefined &&
    Number(props.item?.ratings_count || 0) > 0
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
          color: isFav.value ? (dark ? '#F5F0EC' : '#240A07') : dark ? '#F06458' : '#A8362C',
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
