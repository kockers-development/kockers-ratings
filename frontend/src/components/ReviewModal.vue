<template>
  <Teleport to="body">
    <Transition name="page-fade">
      <div
        v-if="open && rating"
        class="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6"
        role="dialog"
        aria-modal="true"
        :aria-label="`Full review by ${authorName}`"
        @click.self="emit('close')"
      >
        <!-- Tinted Backdrop with Subtle Tier Ambient Glow -->
        <div
          class="pointer-events-none fixed inset-0 bg-[#140A0B]/70 backdrop-blur-sm"
          aria-hidden="true"
        />
        <div
          class="pointer-events-none fixed left-1/2 top-1/2 h-[540px] w-[760px] max-w-[95vw] -translate-x-1/2 -translate-y-1/2 rounded-full opacity-55 blur-[90px]"
          :style="{ background: tierTheme.ring }"
          aria-hidden="true"
        />

        <!-- Collectible Tier-Styled Modal Card -->
        <div
          class="card-tier relative z-10 flex max-h-[88vh] w-full max-w-3xl flex-row overflow-visible"
          :class="`card-tier-${tierKey}`"
        >
          <!-- Floating 4-Point Sparkles for Gold / Platinum / Diamond -->
          <svg
            v-if="rankMeta.sparkles >= 1"
            class="animate-sparkle pointer-events-none absolute -right-3 -top-3.5 z-30 h-8 w-8 drop-shadow-[2px_2px_0px_#240A07]"
            viewBox="0 0 32 32"
            aria-hidden="true"
          >
            <path
              d="M16 1 C17.2 10.5 21.5 14.8 31 16 C21.5 17.2 17.2 21.5 16 31 C14.8 21.5 10.5 17.2 1 16 C10.5 14.8 14.8 10.5 16 1 Z"
              :fill="tierKey === 'diamond' ? '#9CF7F1' : tierKey === 'platinum' ? '#DCEBFF' : '#FFE97D'"
              stroke="#240A07"
              stroke-width="1.6"
              stroke-linejoin="round"
            />
          </svg>
          <svg
            v-if="rankMeta.sparkles >= 2"
            class="animate-sparkle-delay pointer-events-none absolute -bottom-3.5 -left-3 z-30 h-7 w-7 drop-shadow-[2px_2px_0px_#240A07]"
            viewBox="0 0 32 32"
            aria-hidden="true"
          >
            <path
              d="M16 1 C17.2 10.5 21.5 14.8 31 16 C21.5 17.2 17.2 21.5 16 31 C14.8 21.5 10.5 17.2 1 16 C10.5 14.8 14.8 10.5 16 1 Z"
              :fill="tierKey === 'diamond' ? '#E5B4FF' : '#A5C7F0'"
              stroke="#240A07"
              stroke-width="1.6"
              stroke-linejoin="round"
            />
          </svg>

          <!-- Main Left Column -->
          <div class="relative flex min-w-0 flex-1 flex-col overflow-hidden rounded-l-[22px] sm:rounded-r-none rounded-r-[22px]">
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
              :class="isDarkCard ? 'border-white/15' : 'border-[#240A07]/20'"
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
                        : 'drop-shadow-[2px_2px_0px_#240A07]'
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
                      class="inline-block rounded-full border-2 border-[#240A07] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-widest shadow-[2px_2px_0px_#240A07]"
                      :style="{ backgroundColor: rankMeta.bg, color: rankMeta.text }"
                    >
                      {{ rankMeta.label }} · {{ formatScore(rating.result) }} / 25
                    </span>
                    <span
                      v-if="itemTitle"
                      class="max-w-[min(100%,200px)] truncate rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase"
                      :class="
                        isDarkCard
                          ? 'border-white/25 bg-white/10 text-[#E6F7FF]'
                          : 'border-[#240A07]/30 bg-[#FFFBFB]/80 text-[#4E140E]'
                      "
                    >
                      {{ itemTitle }}
                    </span>
                  </div>

                  <h2
                    class="mt-1.5 truncate font-display text-xl font-extrabold sm:text-2xl"
                    :class="isDarkCard ? 'text-[#FFFBFB]' : 'text-[#240A07]'"
                  >
                    {{ authorName }}
                  </h2>
                  <p
                    class="font-mono text-[11px] font-bold"
                    :class="isDarkCard ? 'text-white/65' : 'text-[#4E140E]'"
                  >
                    {{ formattedDate }}
                  </p>
                </div>
              </div>

              <button
                type="button"
                class="btn-street h-10 w-10 shrink-0 bg-[#FFFBFB] p-0 text-[#240A07] hover:bg-[#A3D842]"
                aria-label="Close review modal"
                @click="emit('close')"
              >
                <X class="h-5 w-5" />
              </button>
            </div>

            <!-- Scrollable Body: Criteria Strip + Full Markdown Review -->
            <div class="relative z-10 flex-1 overflow-y-auto px-5 py-5 sm:px-7 sm:py-6">
              <!-- Full 7 Criteria Chips -->
              <div class="flex flex-wrap gap-2">
                <span
                  v-for="cfg in CRITERIA_CONFIG"
                  :key="cfg.key"
                  class="rounded-full border px-2.5 py-1 font-mono text-[10px] font-bold uppercase tracking-wider"
                  :class="
                    isDarkCard
                      ? 'border-white/20 bg-white/10 text-[#E6F7FF]'
                      : 'border-[#240A07]/25 bg-[#FFFBFB]/85 text-[#240A07]'
                  "
                >
                  {{ cfg.label }}:
                  <strong :class="isDarkCard ? 'text-[#A3D842]' : 'text-[#A8362C]'">
                    {{ rating[cfg.key] }}/{{ cfg.max }}
                  </strong>
                </span>
              </div>

              <!-- High-Contrast Readable Paper Panel for Full Markdown Review -->
              <div
                class="mt-5 rounded-[20px] border-2 border-[#240A07] bg-[#FFFBFB] p-5 shadow-[4px_4px_0px_#240A07] sm:p-6"
              >
                <div
                  v-if="renderedHtml"
                  class="md-prose text-sm text-[#240A07] sm:text-[15px]"
                  v-html="renderedHtml"
                />
                <p v-else class="font-mono text-xs uppercase text-[#4E140E]/70">
                  No written review attached to this rating.
                </p>
              </div>
            </div>
          </div>

          <!-- Right Vertical Collectible Foil Spine matching THIS User's Tier -->
          <div
            class="foil-sheen relative hidden w-10 shrink-0 flex-col items-center justify-between overflow-hidden rounded-r-[22px] border-l-2 border-[#240A07] py-6 select-none sm:flex"
            :class="`foil-spine-${tierKey}`"
            aria-hidden="true"
          >
            <div class="flex flex-col items-center gap-3">
              <span class="font-display text-xs font-extrabold leading-none">K</span>
              <span class="writing-vertical font-mono text-[10px] font-bold uppercase tracking-[0.24em]">
                {{ rankMeta.label }} // REVIEW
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
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, onUnmounted, watch } from 'vue';
import { X } from 'lucide-vue-next';
import { CRITERIA_CONFIG, formatScore, getRankMeta } from '@/utils/ranking';
import { TIER_THEMES } from '@/store/colorStore';
import { renderMarkdown } from '@/utils/markdown';

const props = defineProps({
  open: {
    type: Boolean,
    default: false,
  },
  rating: {
    type: Object,
    default: null,
  },
  itemTitle: {
    type: String,
    default: '',
  },
  fallbackAuthor: {
    type: String,
    default: 'Anonymous',
  },
});

const emit = defineEmits(['close']);

const rankMeta = computed(() =>
  getRankMeta(props.rating?.icon || props.rating?.result)
);
const tierKey = computed(() => rankMeta.value.key);
const isDarkCard = computed(() => Boolean(rankMeta.value.isDarkCard));
const tierTheme = computed(() => TIER_THEMES[tierKey.value] || TIER_THEMES.unrated);

const authorName = computed(
  () => props.rating?.user?.username || props.fallbackAuthor || 'Anonymous'
);

const formattedDate = computed(() => {
  const iso = props.rating?.created_at;
  if (!iso) return 'Just now';
  try {
    return new Date(iso).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  } catch {
    return '';
  }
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
      document.body.style.overflow = 'hidden';
      window.addEventListener('keydown', onKeydown);
    } else {
      document.body.style.overflow = '';
      window.removeEventListener('keydown', onKeydown);
    }
  }
);

onUnmounted(() => {
  if (typeof window !== 'undefined') {
    document.body.style.overflow = '';
    window.removeEventListener('keydown', onKeydown);
  }
});
</script>
