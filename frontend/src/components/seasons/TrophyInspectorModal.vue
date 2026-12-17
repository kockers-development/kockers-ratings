<template>
  <Teleport to="body">
    <Transition name="page-fade">
      <div
        v-if="open"
        class="fixed inset-0 z-[95] flex items-center justify-center p-4 sm:p-6"
        role="dialog"
        aria-modal="true"
        :aria-label="t('seasons.inspectTitle')"
        @click.self="emit('close')"
      >
        <div
          class="pointer-events-none fixed inset-0 bg-[#040818]/75 backdrop-blur-sm"
          aria-hidden="true"
        />

        <div class="relative z-10 flex max-h-[90vh] w-full max-w-3xl flex-col overflow-hidden rounded-[28px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] shadow-[8px_8px_0px_var(--kr-shadow)]">
          <!-- Modal Header -->
          <div class="flex items-center justify-between gap-4 border-b-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-6 py-4">
            <div class="min-w-0">
              <div class="flex flex-wrap items-center gap-2">
                <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
                  {{ asset.stamp }}
                </span>
                <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                  {{ getSeasonTitle(asset, isRu) }}
                </span>
              </div>
              <h2 class="mt-1.5 font-display text-2xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                {{ getSeasonTrophyName(asset, isRu) }}
              </h2>
            </div>

            <button
              type="button"
              class="btn-street h-10 w-10 shrink-0 bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
              :aria-label="t('common.close')"
              @click="emit('close')"
            >
              <X class="h-5 w-5" />
            </button>
          </div>

          <!-- Modal Content -->
          <div class="flex-1 overflow-y-auto p-6">
            <div class="grid items-center gap-6 md:grid-cols-12">
              <!-- Interactive Three.js 3D Stage -->
              <div
                class="relative flex flex-col items-center justify-center rounded-[24px] border-2 border-[var(--kr-outline)] p-5 shadow-[4px_4px_0px_var(--kr-shadow)] md:col-span-7"
                :style="{ backgroundColor: asset.palette.bgDark }"
              >
                <SeasonTrophy3D
                  :season-code="asset.code"
                  :tier="activeTier"
                  mode="webgl"
                  size="xl"
                />
                <p class="mt-2 text-center font-mono text-[11px] font-bold text-white/75 [overflow-wrap:anywhere]">
                  {{ t('seasons.dragHint') }}
                </p>
              </div>

              <!-- Right Metadata, Tier Switcher & Die-Cut Sticker -->
              <div class="flex min-w-0 flex-col justify-between gap-5 md:col-span-5">
                <div>
                  <p class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                    {{ t('seasons.tierSelectorLabel') }}
                  </p>
                  <div class="mt-2.5 flex flex-wrap gap-2">
                    <button
                      v-for="tier in visibleTierOptions"
                      :key="tier.key"
                      type="button"
                      class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] px-3 py-1.5 font-mono text-[11px] font-bold uppercase transition-all"
                      :class="
                        activeTier === tier.key
                          ? '-translate-y-0.5 shadow-[3px_3px_0px_var(--kr-shadow)]'
                          : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                      "
                      :style="
                        activeTier === tier.key
                          ? { backgroundColor: tier.badgeBg, color: tier.badgeText }
                          : undefined
                      "
                      @click="activeTier = tier.key"
                    >
                      {{ isRu ? tier.labelRu : tier.labelEn }}
                    </button>
                  </div>
                </div>

                <!-- Matching Season Die-Cut Sticker (Top 20%) -->
                <div
                  class="flex flex-col items-center rounded-[24px] border-2 bg-[var(--kr-surface-soft)] p-4 text-center transition-all"
                  :class="
                    activeTierMeta.rewardKind === 'sticker'
                      ? 'border-[var(--tier-accent)] shadow-[4px_4px_0px_var(--kr-shadow)]'
                      : 'border-[var(--kr-outline)]'
                  "
                >
                  <SeasonSticker
                    :season-code="asset.code"
                    rank="TOP 20%"
                    size="md"
                    :show-motto="true"
                  />
                  <p class="mt-2 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                    {{ isRu ? 'Стикер сезона · Топ-20% ладдера' : 'Season Sticker · Top 20% Ladder' }}
                  </p>
                </div>

                <!-- Palette Swatches -->
                <div class="flex items-center justify-between gap-2 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-3">
                  <span class="font-mono text-[11px] font-bold uppercase text-[var(--tier-muted)]">
                    {{ getSeasonTitle(asset, isRu) }}
                  </span>
                  <div class="flex items-center gap-1.5">
                    <span
                      class="h-5 w-5 rounded-full border border-[var(--kr-outline)]"
                      :style="{ backgroundColor: asset.palette.primary }"
                    />
                    <span
                      class="h-5 w-5 rounded-full border border-[var(--kr-outline)]"
                      :style="{ backgroundColor: asset.palette.secondary }"
                    />
                    <span
                      class="h-5 w-5 rounded-full border border-[var(--kr-outline)]"
                      :style="{ backgroundColor: asset.palette.emissive }"
                    />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, onUnmounted, ref, watch } from 'vue';
import { X } from 'lucide-vue-next';
import { localeStore, t } from '@/i18n';
import {
  getSeasonAsset,
  getSeasonTitle,
  getSeasonTrophyName,
  getTrophyTierMeta,
  SEASON_TROPHY_TIERS,
} from '@/data/seasonAssets';
import SeasonSticker from '@/components/seasons/SeasonSticker.vue';
import SeasonTrophy3D from '@/components/seasons/SeasonTrophy3D.vue';

const props = defineProps({
  open: { type: Boolean, default: false },
  seasonCode: { type: String, default: 'WINTER_2027' },
  initialTier: { type: String, default: 'SEASON_CHAMPION' },
});

const emit = defineEmits(['close']);

const isRu = computed(() => localeStore.isRu.value);
const asset = computed(() => getSeasonAsset(props.seasonCode));
const activeTier = ref(props.initialTier || 'SEASON_CHAMPION');
const activeTierMeta = computed(() => getTrophyTierMeta(activeTier.value));
const visibleTierOptions = computed(() => {
  const trophies = SEASON_TROPHY_TIERS.filter((item) => item.rewardKind === 'trophy');
  if (
    activeTierMeta.value.rewardKind === 'sticker' ||
    String(props.initialTier || '').toUpperCase() === 'TOP_20_STICKER'
  ) {
    const stickerTier = SEASON_TROPHY_TIERS.find((item) => item.key === 'TOP_20_STICKER');
    return stickerTier ? [...trophies, stickerTier] : trophies;
  }
  return trophies;
});

function onKeydown(e) {
  if (e.key === 'Escape' && props.open) emit('close');
}

watch(
  () => props.open,
  (isOpen) => {
    if (isOpen) {
      activeTier.value = props.initialTier || 'SEASON_CHAMPION';
      if (typeof document !== 'undefined') document.body.style.overflow = 'hidden';
      if (typeof window !== 'undefined') window.addEventListener('keydown', onKeydown);
    } else {
      if (typeof document !== 'undefined') document.body.style.overflow = '';
      if (typeof window !== 'undefined') window.removeEventListener('keydown', onKeydown);
    }
  }
);

onUnmounted(() => {
  if (typeof document !== 'undefined') document.body.style.overflow = '';
  if (typeof window !== 'undefined') window.removeEventListener('keydown', onKeydown);
});
</script>
