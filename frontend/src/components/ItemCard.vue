<template>
  <div class="card-tier-arch-host h-full min-w-0">
    <router-link
      :to="rateRoute"
      class="card-tier card-tier-arch group relative flex h-full min-w-0 flex-col overflow-visible"
      :class="`card-tier-${tierKey}`"
    >
      <!-- Floating 4-Point Chrome Sparkles (Diamond: 3, Platinum: 2, Gold: 1) -->
      <svg
        v-if="hasRatings && rankMeta.sparkles >= 1"
        class="animate-sparkle pointer-events-none absolute z-30 h-7 w-7 drop-shadow-[1px_2px_0px_#240A07]"
        :class="showFavorite ? 'left-1 top-6' : 'right-1 top-6'"
        viewBox="0 0 32 32"
        aria-hidden="true"
      >
      <path
        d="M16 1 C17.2 10.5 21.5 14.8 31 16 C21.5 17.2 17.2 21.5 16 31 C14.8 21.5 10.5 17.2 1 16 C10.5 14.8 14.8 10.5 16 1 Z"
        :fill="sparkleFill"
        stroke="#240A07"
        stroke-width="1.6"
        stroke-linejoin="round"
      />
    </svg>

    <svg
      v-if="hasRatings && rankMeta.sparkles >= 2"
      class="animate-sparkle-delay pointer-events-none absolute -bottom-3 -left-2.5 z-30 h-6 w-6 drop-shadow-[1px_2px_0px_#240A07]"
      viewBox="0 0 32 32"
      aria-hidden="true"
    >
      <path
        d="M16 1 C17.2 10.5 21.5 14.8 31 16 C21.5 17.2 17.2 21.5 16 31 C14.8 21.5 10.5 17.2 1 16 C10.5 14.8 14.8 10.5 16 1 Z"
        :fill="sparkleSecondaryFill"
        stroke="#240A07"
        stroke-width="1.6"
        stroke-linejoin="round"
      />
    </svg>

    <svg
      v-if="hasRatings && rankMeta.sparkles >= 3"
      class="animate-sparkle pointer-events-none absolute -left-2.5 top-[48%] z-30 h-5 w-5 drop-shadow-[1px_1px_0px_#240A07]"
      viewBox="0 0 32 32"
      aria-hidden="true"
    >
      <path
        d="M16 1 C17.2 10.5 21.5 14.8 31 16 C21.5 17.2 17.2 21.5 16 31 C14.8 21.5 10.5 17.2 1 16 C10.5 14.8 14.8 10.5 16 1 Z"
        fill="#A3D842"
        stroke="#240A07"
        stroke-width="1.6"
        stroke-linejoin="round"
      />
    </svg>

    <!-- Inner Clipped Tier Texture Layer -->
    <div
      class="pointer-events-none absolute inset-0 overflow-hidden rounded-[inherit]"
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
    </div>

    <!-- Top Arch Dome: Concentric Circular Cover + Score + Medal -->
    <div class="relative z-10 px-3.5 pt-3.5 sm:px-4 sm:pt-4">
      <div class="relative mx-auto aspect-square w-full">
        <div
          class="foil-sheen absolute inset-0 overflow-hidden rounded-full border-2 border-[#240A07] bg-[#FAF3EE]"
          :class="coverRingClass"
        >
          <img
            v-if="coverUrl && !imgFailed"
            :src="coverUrl"
            :alt="item.title"
            loading="lazy"
            class="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
            @error="imgFailed = true"
          />
          <div
            v-else
            class="bg-halftone flex h-full w-full flex-col items-center justify-center p-5 text-center"
          >
            <span class="font-display text-2xl font-extrabold tracking-tight text-[#240A07]/30">
              KOCKERS
            </span>
            <span class="mt-1 font-mono text-[10px] uppercase tracking-widest text-[#4E140E]/60">
              NO COVER
            </span>
          </div>

          <!-- Subtle bottom scrim for clean badge/medal contrast -->
          <div
            class="pointer-events-none absolute inset-x-0 bottom-0 h-24 bg-gradient-to-t from-[#140A12]/60 via-[#140A12]/10 to-transparent"
          />
        </div>

        <!-- Bottom-left Score Stamp Pill -->
        <div
          class="absolute bottom-1 left-0 z-20 inline-flex items-center gap-1.5 rounded-full border-2 border-[#240A07] px-3 py-1 shadow-[3px_3px_0px_#240A07]"
          :style="hasRatings ? { backgroundColor: rankMeta.bg, color: rankMeta.text } : { backgroundColor: '#FAF3EE', color: '#240A07' }"
        >
          <span class="font-mono text-xs font-bold tracking-tight">
            {{ hasRatings ? formatScore(item.avg_result) : 'UNRATED' }}
          </span>
        </div>

        <!-- Optional Favorite Toggle -->
        <button
          v-if="showFavorite"
          type="button"
          class="btn-street absolute right-1 top-1 z-20 h-9 w-9 p-0"
          :class="isFav ? 'bg-[#A8362C] text-[#FFFBFB]' : 'bg-[#FFFBFB] text-[#240A07] hover:bg-[#A3D842]'"
          :aria-label="isFav ? 'Remove from favorites' : 'Save to favorites'"
          @click.prevent.stop="emit('toggle-favorite', item)"
        >
          <Heart class="h-4 w-4" :class="isFav ? 'fill-current' : ''" />
        </button>

        <!-- Bottom-right 3D Spinning Medal + Starburst -->
        <div
          v-if="hasRatings"
          class="pointer-events-none absolute -bottom-3 -right-1 z-20 flex h-[84px] w-[84px] items-center justify-center sm:h-[90px] sm:w-[90px]"
        >
          <img
            :src="rankMeta.svg"
            alt=""
            aria-hidden="true"
            class="animate-spin-slow group-hover-spin-fast absolute inset-0 h-full w-full object-contain"
            :class="
              tierKey === 'platinum'
                ? 'drop-shadow-[0_0_8px_rgba(185,214,248,0.65)]'
                : 'drop-shadow-[3px_3px_0px_#240A07]'
            "
          />
          <img
            :src="rankMeta.gif"
            :alt="rankMeta.label"
            class="medal-gif medal-gif-hover relative z-10 h-[66px] w-[66px] object-contain sm:h-[72px] sm:w-[72px]"
          />
        </div>
      </div>
    </div>

    <!-- Lower Content Area -->
    <div class="relative z-10 flex min-w-0 flex-1 flex-col justify-between gap-3 px-4 pb-4 pt-5">
      <div class="min-w-0">
        <div class="flex flex-wrap items-center gap-1.5">
          <span
            v-if="item.subcategory?.name"
            class="max-w-[min(100%,140px)] truncate rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
            :class="
              isDarkFooter
                ? 'border-white/30 bg-white/10 text-[#E6F7FF]'
                : 'border-[#240A07] bg-[#FFFBFB]/85 text-[#4E140E]'
            "
          >
            {{ item.subcategory.name }}
          </span>
          <span
            class="inline-flex items-center gap-1 rounded-full border border-[#240A07] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
            :class="`foil-spine-${tierKey}`"
          >
            {{ hasRatings ? rankMeta.label : 'OPEN' }}
          </span>
        </div>

        <h3
          class="mt-2 line-clamp-2 [overflow-wrap:anywhere] font-display text-base font-extrabold leading-snug transition-colors sm:text-[17px]"
          :class="
            isDarkFooter
              ? 'text-[#FFFBFB] group-hover:text-[#A4FBF4]'
              : 'text-[#240A07] group-hover:text-[#A8362C]'
          "
        >
          {{ item.title }}
        </h3>
      </div>

      <!-- Bottom Telemetry Row -->
      <div
        class="flex items-end justify-between gap-2 border-t pt-2.5"
        :class="isDarkFooter ? 'border-white/20' : 'border-dashed border-[#240A07]/30'"
      >
        <div class="min-w-0">
          <p
            class="font-mono text-[9px] font-bold uppercase tracking-widest"
            :class="isDarkFooter ? 'text-white/75' : 'text-[#4E140E]/80'"
          >
            {{ hasRatings ? 'EDITION' : 'STATUS' }}
          </p>
          <p
            class="truncate font-mono text-[11px] font-bold uppercase tracking-wider"
            :class="isDarkFooter ? 'text-[#A4FBF4]' : 'text-[#240A07]'"
          >
            {{ hasRatings ? rankMeta.edition : 'FIRST VOTE' }}
          </p>
        </div>

        <div class="shrink-0 text-right">
          <p
            class="font-mono text-[9px] font-bold uppercase tracking-widest"
            :class="isDarkFooter ? 'text-white/75' : 'text-[#4E140E]/80'"
          >
            {{ votesLabel }}
          </p>
          <span
            class="inline-flex items-center gap-1 font-mono text-[11px] font-bold uppercase transition-transform group-hover:translate-x-0.5"
            :class="isDarkFooter ? 'text-[#A3D842]' : 'text-[#240A07]'"
          >
            RATE
            <ArrowRight class="h-3 w-3" />
          </span>
        </div>
      </div>
    </div>
    </router-link>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import { ArrowRight, Heart } from 'lucide-vue-next';
import { resolveMediaUrl } from '@/api/client';
import { formatScore, getRankMeta } from '@/utils/ranking';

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
const isDarkFooter = computed(() => hasRatings.value && Boolean(rankMeta.value.isDarkCard));

const coverRingClass = computed(() => {
  if (!hasRatings.value) return '';
  if (tierKey.value === 'diamond') return 'cover-ring-diamond';
  if (tierKey.value === 'platinum') return 'cover-ring-platinum';
  if (tierKey.value === 'gold') return 'cover-ring-gold';
  return '';
});

const sparkleFill = computed(() => {
  if (tierKey.value === 'diamond') return '#9CF7F1';
  if (tierKey.value === 'platinum') return '#DCEBFF';
  return '#FFE97D';
});

const sparkleSecondaryFill = computed(() => {
  if (tierKey.value === 'diamond') return '#E5B4FF';
  return '#A5C7F0';
});

const isFav = computed(() =>
  props.favorited !== null ? props.favorited : Boolean(props.item?.is_favorite)
);

const votesLabel = computed(() => {
  const count = Number(props.item?.ratings_count || 0);
  if (count === 0) return '0 VOTES';
  return count === 1 ? '1 VOTE' : `${count} VOTES`;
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
