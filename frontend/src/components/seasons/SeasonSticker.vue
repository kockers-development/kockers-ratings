<template>
  <!-- Compact Inline Die-Cut Pill (ItemCard / RatePage cover badges) -->
  <span
    v-if="size === 'xs'"
    class="sticker-diecut-sm inline-flex max-w-full items-center gap-1 rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider text-[#0B1536]"
    :style="{ background: asset.sticker.foilGradient }"
    :title="fullTitle"
  >
    <Sparkles class="h-2.5 w-2.5 shrink-0" />
    <span class="truncate">{{ badgeText }}</span>
  </span>

  <!-- Full Collectible Die-Cut Vinyl Sticker -->
  <div
    v-else
    class="group/sticker relative inline-flex select-none flex-col items-center"
    :class="wrapperClass"
  >
    <div
      class="relative flex items-center justify-center transition-transform duration-300 group-hover/sticker:-rotate-3 group-hover/sticker:scale-105"
      :class="svgBoxClass"
    >
      <svg
        viewBox="0 0 180 180"
        class="h-full w-full overflow-visible drop-shadow-[4px_5px_0px_var(--kr-shadow)]"
        role="img"
        :aria-label="fullTitle"
      >
        <defs>
          <linearGradient :id="`foil-${uid}`" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" :stop-color="asset.palette.primary" />
            <stop offset="50%" :stop-color="asset.palette.metal" />
            <stop offset="100%" :stop-color="asset.palette.secondary" />
          </linearGradient>
          <linearGradient :id="`sheen-${uid}`" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0" />
            <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.48" />
            <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0" />
          </linearGradient>
        </defs>

        <!-- Die-cut White Vinyl Outer Rim -->
        <path
          :d="shapePath"
          fill="#FFFFFF"
          stroke="#0B1536"
          stroke-width="14"
          stroke-linejoin="round"
        />
        <path
          :d="shapePath"
          fill="#FFFFFF"
          stroke="#FFFFFF"
          stroke-width="9"
          stroke-linejoin="round"
        />

        <!-- Colored Foil Body -->
        <path
          :d="shapePath"
          :fill="`url(#foil-${uid})`"
          stroke="#0B1536"
          stroke-width="3.5"
          stroke-linejoin="round"
        />

        <!-- Inner Halftone / Tech Ring -->
        <circle
          cx="90"
          cy="86"
          r="38"
          fill="#0B1536"
          fill-opacity="0.14"
          stroke="#0B1536"
          stroke-width="2"
          stroke-dasharray="4 4"
        />

        <!-- Unique Season Emblem -->
        <g transform="translate(90, 80)" stroke="#0B1536" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
          <!-- Snowflake / Core / Spire -->
          <template v-if="['snowflake', 'core', 'spire'].includes(asset.sticker.iconKind)">
            <path d="M0 -24 V24 M-21 -12 L21 12 M-21 12 L21 -12" fill="none" />
            <polygon points="0,-11 9,0 0,11 -9,0" fill="#FFFFFF" />
          </template>

          <!-- Spray / Bolt -->
          <template v-else-if="['spray', 'bolt'].includes(asset.sticker.iconKind)">
            <polygon points="4,-24 -14,2 0,2 -5,24 15,-4 1,-4" fill="#FFFFFF" />
          </template>

          <!-- Sun / Orb / Horizon -->
          <template v-else-if="['sun', 'orb', 'horizon'].includes(asset.sticker.iconKind)">
            <circle cx="0" cy="-2" r="14" fill="#FFFFFF" />
            <path d="M0 -25 V-20 M0 16 V21 M-23 -2 H-18 M18 -2 H23 M-16 -18 L-12 -14 M12 10 L16 14 M16 -18 L12 -14 M-12 10 L-16 14" fill="none" />
          </template>

          <!-- Crown / Crest -->
          <template v-else-if="['crown', 'crest'].includes(asset.sticker.iconKind)">
            <path d="M-22 14 L-18 -12 L-7 2 L0 -18 L7 2 L18 -12 L22 14 Z" fill="#FFFFFF" />
            <rect x="-22" y="14" width="44" height="7" rx="3.5" fill="#0B1536" />
          </template>

          <!-- Prism / Pyramid -->
          <template v-else-if="['prism', 'pyramid'].includes(asset.sticker.iconKind)">
            <polygon points="0,-24 22,16 -22,16" fill="#FFFFFF" />
            <path d="M0 -24 L0 16 M-11 -4 L11 -4" fill="none" />
          </template>

          <!-- Helix / Aurora -->
          <template v-else-if="['helix', 'aurora'].includes(asset.sticker.iconKind)">
            <path d="M-14 -20 C14 -12, -14 12, 14 20 M14 -20 C-14 -12, 14 12, -14 20" fill="none" stroke-width="4" />
            <circle cx="0" cy="0" r="6" fill="#FFFFFF" />
          </template>

          <!-- Shield / Monolith / Anvil -->
          <template v-else-if="['shield', 'monolith', 'anvil'].includes(asset.sticker.iconKind)">
            <path d="M-18 -20 H18 V2 C18 14 0 24 0 24 C0 24 -18 14 -18 2 Z" fill="#FFFFFF" />
            <path d="M-7 -4 L0 -12 L7 -4 L0 8 Z" :fill="asset.palette.secondary" />
          </template>

          <!-- Wing / Star -->
          <template v-else-if="['wing', 'star'].includes(asset.sticker.iconKind)">
            <polygon points="0,-24 7,-7 25,-7 10,4 16,22 0,11 -16,22 -10,4 -25,-7 -7,-7" fill="#FFFFFF" />
          </template>

          <!-- Default Goblet / Grail / Torch / Gear / Tower -->
          <template v-else>
            <path d="M-15 -18 H15 L10 4 C8 11 -8 11 -10 4 Z" fill="#FFFFFF" />
            <path d="M0 9 V20 M-12 20 H12" fill="none" stroke-width="3.5" />
          </template>
        </g>

        <!-- Stamp Banner Pill Inside Sticker -->
        <rect
          x="26"
          y="118"
          width="128"
          height="26"
          rx="13"
          fill="#0B1536"
          stroke="#FFFFFF"
          stroke-width="2"
        />
        <text
          x="90"
          y="135"
          text-anchor="middle"
          fill="#FFFFFF"
          font-family="monospace"
          font-size="11.5"
          font-weight="800"
          letter-spacing="1"
        >
          {{ badgeText }}
        </text>

        <!-- Optional Rank Pill on Top -->
        <g v-if="rankBadge">
          <rect
            x="56"
            y="14"
            width="68"
            height="22"
            rx="11"
            :fill="asset.palette.primary"
            stroke="#0B1536"
            stroke-width="2.5"
          />
          <text
            x="90"
            y="29"
            text-anchor="middle"
            fill="#0B1536"
            font-family="monospace"
            font-size="11"
            font-weight="800"
          >
            {{ rankBadge }}
          </text>
        </g>
      </svg>
    </div>

    <p
      v-if="showMotto"
      class="mt-2 max-w-[160px] text-center font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)] [overflow-wrap:anywhere]"
    >
      {{ isRu ? asset.sticker.mottoRu : asset.sticker.mottoEn }}
    </p>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { Sparkles } from 'lucide-vue-next';
import { localeStore } from '@/i18n';
import { getSeasonAsset, getSeasonTitle } from '@/data/seasonAssets';

const props = defineProps({
  seasonCode: { type: String, default: 'WINTER_2027' },
  rank: { type: [String, Number], default: '' },
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['xs', 'sm', 'md', 'lg'].includes(v),
  },
  showMotto: { type: Boolean, default: false },
  labelOverride: { type: String, default: '' },
});

const uid = Math.random().toString(36).slice(2, 9);
const isRu = computed(() => localeStore.isRu.value);
const asset = computed(() => getSeasonAsset(props.seasonCode));

const rankBadge = computed(() => {
  if (props.rank === null || props.rank === undefined || props.rank === '') return '';
  const str = String(props.rank).trim();
  if (/^\d+$/.test(str)) return `#${str}`;
  return str.toUpperCase();
});

const badgeText = computed(() => {
  if (props.labelOverride) return props.labelOverride;
  if (rankBadge.value && props.size === 'xs') {
    return `${rankBadge.value} ${asset.value.stamp}`;
  }
  return asset.value.stamp;
});

const fullTitle = computed(() => {
  const seasonLabel = getSeasonTitle(asset.value, isRu.value);
  return rankBadge.value ? `${rankBadge.value} · ${seasonLabel}` : seasonLabel;
});

const SHAPE_PATHS = {
  starburst:
    'M90,14 L112,28 L138,22 L144,48 L166,64 L154,90 L166,116 L144,132 L138,158 L112,152 L90,166 L68,152 L42,158 L36,132 L14,116 L26,90 L14,64 L36,48 L42,22 L68,28 Z',
  shield:
    'M30,26 L90,16 L150,26 L150,94 C150,132 90,164 90,164 C90,164 30,132 30,94 Z',
  hex:
    'M90,16 L152,52 L152,128 L90,164 L28,128 L28,52 Z',
  ticket:
    'M30,28 H150 V68 A16,16 0 0 0 150,108 V152 H30 V108 A16,16 0 0 0 30,68 Z',
  oval:
    'M90,18 C138,18 164,48 164,90 C164,132 138,162 90,162 C42,162 16,132 16,90 C16,48 42,18 90,18 Z',
  crest:
    'M26,38 C56,16 124,16 154,38 L146,120 C138,144 90,164 90,164 C90,164 42,144 34,120 Z',
  diamond:
    'M90,14 L164,90 L90,166 L16,90 Z',
  badge:
    'M90,16 C128,16 160,36 160,90 C160,144 128,164 90,164 C52,164 20,144 20,90 C20,36 52,16 90,16 Z',
};

const shapePath = computed(
  () => SHAPE_PATHS[asset.value.sticker.shape] || SHAPE_PATHS.badge
);

const wrapperClass = computed(() => {
  if (props.size === 'sm') return 'p-1';
  if (props.size === 'lg') return 'p-2';
  return 'p-1.5';
});

const svgBoxClass = computed(() => {
  if (props.size === 'sm') return 'h-20 w-20';
  if (props.size === 'lg') return 'h-36 w-36 sm:h-40 sm:w-40';
  return 'h-28 w-28';
});
</script>
