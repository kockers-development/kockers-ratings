<template>
  <Teleport to="body">
    <Transition name="page-fade">
      <div
        v-if="open && rating"
        class="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 overscroll-contain"
        role="dialog"
        aria-modal="true"
        :aria-label="t('review.modalAria', { author: authorName })"
        @click.self="emit('close')"
      >
        <!-- Tinted Backdrop with Subtle Tier Ambient Glow -->
        <div
          class="pointer-events-none fixed inset-0 bg-[#040818]/75 backdrop-blur-sm"
          aria-hidden="true"
        />
        <div
          class="pointer-events-none fixed left-1/2 top-1/2 h-[540px] w-[760px] max-w-[95vw] -translate-x-1/2 -translate-y-1/2 rounded-full opacity-55 blur-[90px]"
          :style="{ background: tierTheme.ring }"
          aria-hidden="true"
        />

        <!-- Collectible Tier-Styled Modal Card -->
        <div
          class="card-tier relative z-10 flex max-h-[88vh] w-full max-w-3xl overflow-visible"
          :class="`card-tier-${tierKey}`"
        >
          <!-- Clipped Inner Container (prevents any side-border-on-rounded-card artifacts) -->
          <div class="relative flex min-w-0 flex-1 flex-row overflow-hidden rounded-[22px]">
            <!-- Main Left Column -->
            <div class="relative flex min-w-0 flex-1 flex-col overflow-hidden">
              <!-- Tier Texture Layer -->
              <div
                v-if="tierKey === 'diamond' || tierKey === 'platinum'"
                class="foil-glitter-light pointer-events-none absolute inset-0 opacity-30"
                aria-hidden="true"
              />
              <div
                v-else-if="tierKey === 'gold'"
                class="foil-glitter-gold pointer-events-none absolute inset-0 opacity-65"
                aria-hidden="true"
              />
              <div
                v-else-if="tierKey === 'dirt'"
                class="bg-halftone pointer-events-none absolute inset-0 opacity-35"
                aria-hidden="true"
              />

              <!-- Modal Tier Header -->
              <div
                class="relative z-10 flex flex-wrap items-center justify-between gap-4 border-b-2 px-5 py-5 sm:px-7"
                :class="isDarkCardSurface ? 'border-white/15' : 'border-[#0B1536]/20'"
              >
                <div class="flex min-w-0 flex-1 items-center gap-3.5">
                  <!-- Spinning 3D Medal of THIS User's Score -->
                  <div class="relative flex h-16 w-16 shrink-0 items-center justify-center sm:h-20 sm:w-20">
                    <img
                      :src="rankMeta.svg"
                      alt=""
                      aria-hidden="true"
                      class="animate-spin-slow absolute inset-0 h-full w-full object-contain"
                      :class="
                        tierKey === 'platinum'
                          ? 'drop-shadow-[0_0_8px_rgba(185,214,248,0.65)]'
                          : 'drop-shadow-[2px_2px_0px_var(--kr-shadow)]'
                      "
                    />
                    <img
                      :src="rankMeta.gif"
                      :alt="rankMeta.label"
                      class="medal-gif relative z-10 h-14 w-14 object-contain sm:h-16 sm:w-16"
                    />
                  </div>

                  <div class="min-w-0">
                    <div class="flex flex-wrap items-center gap-2">
                      <span
                        class="inline-block rounded-full border-2 border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-widest shadow-[2px_2px_0px_var(--kr-shadow)]"
                        :style="{ backgroundColor: rankMeta.bg, color: rankMeta.text }"
                      >
                        {{ rankMeta.label }} · {{ formatScore(rating.result) }} / 25
                      </span>
                      <span
                        v-if="itemTitle"
                        class="max-w-[min(100%,200px)] truncate rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase"
                        :class="
                          isDarkCardSurface
                            ? 'border-white/25 bg-white/10 text-[#E6F7FF]'
                            : 'border-[#0B1536]/30 bg-[#FFFFFF]/85 text-[#33457A]'
                        "
                      >
                        {{ itemTitle }}
                      </span>
                    </div>

                    <h2
                      class="mt-1.5 truncate font-display text-xl font-extrabold sm:text-2xl"
                      :class="isDarkCardSurface ? 'text-[#F5F8FF]' : 'text-[#0B1536]'"
                    >
                      {{ authorName }}
                    </h2>
                    <p
                      class="font-mono text-[11px] font-bold"
                      :class="isDarkCardSurface ? 'text-white/65' : 'text-[#33457A]'"
                    >
                      {{ formattedDate }}
                    </p>
                  </div>
                </div>

                <button
                  type="button"
                  class="btn-street h-10 w-10 shrink-0 bg-[var(--kr-surface)] p-0 text-[var(--kr-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                  :aria-label="t('review.closeModal')"
                  @click="emit('close')"
                >
                  <X class="h-5 w-5" />
                </button>
              </div>

              <!-- Scrollable Body: Criteria Strip + Full Markdown Review -->
              <div class="relative z-10 flex-1 overflow-y-auto px-5 py-5 sm:px-7 sm:py-6">
                <!-- Criteria Chips -->
                <div class="flex flex-wrap gap-2">
                  <span
                    v-for="cfg in visibleCriteria"
                    :key="cfg.key"
                    class="rounded-full border px-2.5 py-1 font-mono text-[10px] font-bold uppercase tracking-wider"
                    :class="
                      isDarkCardSurface
                        ? 'border-white/20 bg-white/10 text-[#E6F7FF]'
                        : 'border-[#0B1536]/25 bg-[#FFFFFF]/85 text-[#0B1536]'
                    "
                  >
                    {{ cfg.label }}:
                    <strong :class="isDarkCardSurface ? 'text-[var(--tier-accent)]' : 'text-[var(--kr-crimson-ink)]'">
                      {{ hasCriterionScore(cfg.key) ? `${rating[cfg.key]}/${cfg.max}` : t('rate.naShort') }}
                    </strong>
                  </span>
                </div>

                <!-- High-Contrast Readable Paper Panel for Full Markdown Review -->
                <div
                  class="mt-5 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-5 shadow-[4px_4px_0px_var(--kr-shadow)] sm:p-6"
                >
                  <div
                    v-if="renderedHtml"
                    class="md-prose text-sm text-[var(--kr-ink)] sm:text-[15px]"
                    v-html="renderedHtml"
                  />
                  <p v-else class="font-mono text-xs uppercase text-[var(--kr-muted)]">
                    {{ t('review.noWrittenReview') }}
                  </p>
                </div>
              </div>
            </div>

            <!-- Hairline Divider (separate from rounded container) -->
            <div
              class="hidden w-[2px] shrink-0 bg-[var(--kr-outline)] sm:block"
              aria-hidden="true"
            />

            <!-- Right Vertical Collectible Foil Spine matching THIS User's Tier -->
            <div
              class="foil-sheen relative hidden w-10 shrink-0 flex-col items-center justify-between overflow-hidden py-6 select-none sm:flex"
              :class="`foil-spine-${tierKey}`"
              aria-hidden="true"
            >
              <div class="flex flex-col items-center gap-3">
                <span class="font-display text-xs font-extrabold leading-none">K</span>
                <span class="writing-vertical font-mono text-[10px] font-bold uppercase tracking-[0.24em]">
                  {{ rankMeta.label }} // {{ t('review.spineLabel') }}
                </span>
              </div>
              <div class="flex flex-col items-center gap-2">
                <span class="h-6 w-[1.5px] bg-current opacity-35" />
                <span class="writing-vertical font-mono text-[11px] font-bold tracking-wider">
                  {{ formatScore(rating.result) }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, onUnmounted, watch } from 'vue';
import { X } from 'lucide-vue-next';
import { formatScore, getCriteriaConfigForCategory, getRankMeta } from '@/utils/ranking';
import { TIER_THEMES_DARK, TIER_THEMES_LIGHT } from '@/store/colorStore';
import { themeStore } from '@/store/themeStore';
import { formatDate, t } from '@/i18n';
import { renderMarkdown } from '@/utils/markdown';
import { useScrollLock } from '@/composables/useScrollLock';

const props = defineProps({
  open: {
    type: Boolean,
    default: false,
  },
  rating: {
    type: Object,
    default: null,
  },
  category: {
    type: Object,
    default: null,
  },
  itemTitle: {
    type: String,
    default: '',
  },
  fallbackAuthor: {
    type: String,
    default: '',
  },
});

const emit = defineEmits(['close']);

useScrollLock(() => Boolean(props.open && props.rating));

const resolvedCategory = computed(
  () => props.category || props.rating?.item?.subcategory?.category || null
);

const criteriaList = computed(() => getCriteriaConfigForCategory(resolvedCategory.value));

function hasCriterionScore(key) {
  const val = props.rating?.[key];
  return val !== null && val !== undefined && Number(val) > 0;
}

const visibleCriteria = computed(() => {
  if (resolvedCategory.value?.rubric_preset) {
    return criteriaList.value;
  }
  const scored = criteriaList.value.filter((cfg) => hasCriterionScore(cfg.key));
  return scored.length > 0 ? scored : criteriaList.value;
});

const rankMeta = computed(() =>
  getRankMeta(props.rating?.icon || props.rating?.result)
);
const tierKey = computed(() => rankMeta.value.key);
const isDarkCardSurface = computed(
  () => themeStore.isDark.value || Boolean(rankMeta.value.isDarkCard)
);
const tierTheme = computed(() => {
  const map = themeStore.isDark.value ? TIER_THEMES_DARK : TIER_THEMES_LIGHT;
  return map[tierKey.value] || map.unrated;
});

const authorName = computed(
  () => props.rating?.user?.username || props.fallbackAuthor || t('common.anonymous')
);

const formattedDate = computed(() => {
  const iso = props.rating?.created_at;
  if (!iso) return t('common.justNow');
  return formatDate(iso);
});

const renderedHtml = computed(() => renderMarkdown(props.rating?.description || ''));

function onKeydown(e) {
  if (e.key === 'Escape' && props.open) {
    emit('close');
  }
}

watch(
  () => props.open,
  (isOpen) => {
    if (typeof window === 'undefined') return;
    if (isOpen) {
      window.addEventListener('keydown', onKeydown);
    } else {
      window.removeEventListener('keydown', onKeydown);
    }
  }
);

onUnmounted(() => {
  if (typeof window !== 'undefined') {
    window.removeEventListener('keydown', onKeydown);
  }
});
</script>
