<template>
  <Teleport to="body">
    <div
      ref="shellRef"
      class="fixed inset-0 z-[45] flex flex-col overflow-hidden bg-[var(--kr-bg)] text-[var(--tier-ink)] transition-colors duration-300"
      role="dialog"
      aria-modal="true"
      :aria-label="`Kockers Yearly Wrapped ${year}`"
      @touchstart.passive="onTouchStart"
      @touchend.passive="onTouchEnd"
    >
      <!-- Ambient Backdrop -->
      <div class="pointer-events-none absolute inset-0 overflow-hidden" aria-hidden="true">
        <div
          class="absolute -left-24 -top-24 h-96 w-96 rounded-full opacity-25 blur-[90px] transition-colors duration-700"
          :style="{ backgroundColor: slideAccent.primary }"
        />
        <div
          class="absolute -bottom-24 -right-24 h-96 w-96 rounded-full opacity-25 blur-[90px] transition-colors duration-700"
          :style="{ backgroundColor: slideAccent.secondary }"
        />
        <div class="bg-halftone absolute inset-0 opacity-35" />
      </div>

      <!-- Top Header & 12-Segment Clickable Progress Bar -->
      <header class="relative z-20 shrink-0 border-b-2 border-[var(--kr-outline)] bg-[var(--kr-surface)]/92 px-4 py-3 backdrop-blur-md sm:px-8">
        <div class="mx-auto max-w-6xl space-y-3">
          <!-- 12 Clickable Progress Segments -->
          <div
            class="grid grid-cols-12 gap-1.5 sm:gap-2"
            role="tablist"
            aria-label="Навигация по 12 экранам"
          >
            <button
              v-for="(meta, idx) in SCREEN_META"
              :key="meta.key"
              type="button"
              role="tab"
              :aria-selected="currentIndex === idx"
              :aria-label="`Экран ${idx + 1}: ${meta.title}`"
              :title="`${idx + 1}. ${meta.title}`"
              class="group relative h-3 w-full cursor-pointer overflow-hidden rounded-full border-2 border-[var(--kr-outline)] transition-all duration-200 focus:outline-none focus-visible:ring-2 focus-visible:ring-[#32E05B]"
              :class="
                idx === currentIndex
                  ? 'scale-y-110 bg-[#32E05B] shadow-[0_2px_0_var(--kr-shadow)]'
                  : idx < currentIndex
                    ? 'bg-[#1646CE] hover:bg-[#32E05B]/75'
                    : 'bg-[var(--kr-surface-soft)] hover:bg-[var(--tier-accent-soft)]'
              "
              @click="goTo(idx)"
            />
          </div>

          <!-- Top Status Row -->
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div class="flex min-w-0 flex-wrap items-center gap-2">
              <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-1 font-mono text-xs font-extrabold tabular-nums text-[var(--tier-ink)]">
                {{ String(currentIndex + 1).padStart(2, '0') }} / 12
              </span>

              <span
                v-if="isPreview"
                class="inline-flex items-center gap-1.5 rounded-full border-2 border-[#0B1536] bg-[#FF4D8D] px-3 py-1 font-mono text-[11px] font-extrabold uppercase tracking-wider text-[#0B1536] shadow-[2px_2px_0px_#0B1536]"
              >
                <Sparkles class="h-3.5 w-3.5 shrink-0" />
                <span>Превью-режим {{ year }}</span>
              </span>

              <span class="hidden truncate font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-muted)] sm:inline">
                {{ activeMeta.code }} · {{ activeMeta.title }}
              </span>
            </div>

            <div class="flex items-center gap-2">
              <button
                type="button"
                class="btn-street hidden h-9 w-9 bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] sm:inline-flex"
                :aria-label="themeStore.isDark.value ? 'Светлая тема' : 'Тёмная тема'"
                @click="themeStore.toggleTheme()"
              >
                <Sun v-if="themeStore.isDark.value" class="h-4 w-4" />
                <Moon v-else class="h-4 w-4" />
              </button>

              <button
                type="button"
                class="btn-street bg-[var(--kr-surface)] px-3.5 py-1.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--kr-danger-bg)]"
                aria-label="Выйти из презентации"
                @click="emit('close')"
              >
                <X class="h-4 w-4 shrink-0" />
                <span class="hidden sm:inline">Закрыть</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      <!-- Scrollable Slide Stage -->
      <div
        ref="stageScrollRef"
        class="relative z-10 flex-1 overflow-y-auto px-4 py-6 sm:px-8 sm:py-8"
      >
        <div class="mx-auto max-w-6xl">
          <Transition :name="slideTransition" mode="out-in" @enter="onSlideEnter">
            <component
              :is="activeComponent"
              :key="activeMeta.key"
              :raw="activePayload"
              :screens="screens"
              :year="year"
            />
          </Transition>
        </div>
      </div>

      <!-- Bottom Navigation Controls -->
      <footer class="relative z-20 shrink-0 border-t-2 border-[var(--kr-outline)] bg-[var(--kr-surface)]/92 px-4 py-3 backdrop-blur-md sm:px-8">
        <div class="mx-auto flex max-w-6xl items-center justify-between gap-3">
          <button
            type="button"
            :disabled="currentIndex === 0"
            class="btn-street bg-[var(--kr-surface-soft)] px-4 py-2.5 text-xs text-[var(--tier-ink)] sm:px-5 sm:text-sm"
            @click="prevSlide"
          >
            <ArrowLeft class="h-4 w-4 shrink-0" />
            <span>Назад</span>
          </button>

          <div class="hidden min-w-0 flex-col items-center text-center sm:flex">
            <span class="font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-muted)]">
              ← → клавиши или свайп
            </span>
            <span class="truncate font-display text-sm font-extrabold text-[var(--tier-ink)]">
              {{ activeMeta.title }}
            </span>
          </div>

          <button
            v-if="currentIndex < SCREEN_META.length - 1"
            type="button"
            class="btn-street bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)] sm:px-6 sm:text-sm"
            @click="nextSlide"
          >
            <span>Далее</span>
            <ArrowRight class="h-4 w-4 shrink-0" />
          </button>

          <button
            v-else
            type="button"
            class="btn-street bg-[#FF4D8D] px-5 py-2.5 text-xs text-[#0B1536] hover:bg-[#FF337C] sm:px-6 sm:text-sm"
            @click="emit('close')"
          >
            <Check class="h-4 w-4 shrink-0" />
            <span>Завершить</span>
          </button>
        </div>
      </footer>
    </div>
  </Teleport>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import gsap from 'gsap';
import {
  ArrowLeft,
  ArrowRight,
  Check,
  Moon,
  Sparkles,
  Sun,
  X,
} from 'lucide-vue-next';
import { themeStore } from '@/store/themeStore';
import { usePerformanceTier } from '@/composables/usePerformanceTier';
import Screen01Scale from './screens/Screen01Scale.vue';
import Screen02Vibe from './screens/Screen02Vibe.vue';
import Screen03SeasonalPulse from './screens/Screen03SeasonalPulse.vue';
import Screen04Radar from './screens/Screen04Radar.vue';
import Screen05Tiers from './screens/Screen05Tiers.vue';
import Screen06Rebel from './screens/Screen06Rebel.vue';
import Screen07Soulmate from './screens/Screen07Soulmate.vue';
import Screen08HallOfFame from './screens/Screen08HallOfFame.vue';
import Screen09HallOfShame from './screens/Screen09HallOfShame.vue';
import Screen10CommunityPulse from './screens/Screen10CommunityPulse.vue';
import Screen11Awards from './screens/Screen11Awards.vue';
import Screen12Passport from './screens/Screen12Passport.vue';

const SCREEN_META = [
  {
    key: 'screen_1_scale',
    code: 'THE SCALE',
    title: 'Твой год в цифрах',
    component: Screen01Scale,
    accent: { primary: '#32E05B', secondary: '#1646CE' },
  },
  {
    key: 'screen_2_vibe',
    code: 'GUESS YOUR VIBE',
    title: 'Интерактив-угадайка',
    component: Screen02Vibe,
    accent: { primary: '#FF4D8D', secondary: '#1646CE' },
  },
  {
    key: 'screen_3_seasonal_pulse',
    code: 'SEASONAL PULSE',
    title: 'Календарь по 4 сезонам',
    component: Screen03SeasonalPulse,
    accent: { primary: '#1646CE', secondary: '#32E05B' },
  },
  {
    key: 'screen_4_radar',
    code: '7-AXIS RADAR',
    title: 'ДНК твоих оценок',
    component: Screen04Radar,
    accent: { primary: '#32E05B', secondary: '#FF4D8D' },
  },
  {
    key: 'screen_5_tiers',
    code: 'YOUR TIER PYRAMID',
    title: 'Лиги и Архетип',
    component: Screen05Tiers,
    accent: { primary: '#1646CE', secondary: '#FACC15' },
  },
  {
    key: 'screen_6_rebel',
    code: 'MAINSTREAM VS REBEL',
    title: 'Бунтарь против толпы',
    component: Screen06Rebel,
    accent: { primary: '#FF4D8D', secondary: '#32E05B' },
  },
  {
    key: 'screen_7_soulmate',
    code: 'SOULMATE MATCH',
    title: 'Твой вкус-близнец',
    component: Screen07Soulmate,
    accent: { primary: '#32E05B', secondary: '#FF4D8D' },
  },
  {
    key: 'screen_8_hall_of_fame',
    code: 'HALL OF FAME',
    title: 'Личный Зал славы',
    component: Screen08HallOfFame,
    accent: { primary: '#FACC15', secondary: '#1646CE' },
  },
  {
    key: 'screen_9_hall_of_shame',
    code: 'HALL OF SHAME',
    title: 'Кладбище разочарований',
    component: Screen09HallOfShame,
    accent: { primary: '#FF4D8D', secondary: '#8D5E38' },
  },
  {
    key: 'screen_10_community_pulse',
    code: 'COMMUNITY PULSE',
    title: 'Чем жило комьюнити',
    component: Screen10CommunityPulse,
    accent: { primary: '#1646CE', secondary: '#FF4D8D' },
  },
  {
    key: 'screen_11_awards',
    code: 'KOCKERS AWARDS',
    title: 'Абсолютные чемпионы',
    component: Screen11Awards,
    accent: { primary: '#32E05B', secondary: '#FACC15' },
  },
  {
    key: 'screen_12_passport',
    code: 'KOCKERS PASSPORT',
    title: 'Паспорт для шаринга',
    component: Screen12Passport,
    accent: { primary: '#FF4D8D', secondary: '#1646CE' },
  },
];

const props = defineProps({
  screens: { type: Object, default: () => ({}) },
  year: { type: Number, default: 2027 },
  isPreview: { type: Boolean, default: false },
  initialIndex: { type: Number, default: 0 },
});

const emit = defineEmits(['close']);

const { canAnimate } = usePerformanceTier();
const currentIndex = ref(Math.max(0, Math.min(SCREEN_META.length - 1, props.initialIndex || 0)));
const direction = ref(1);
const stageScrollRef = ref(null);

watch(
  () => props.initialIndex,
  (val) => {
    const safeIdx = Math.max(0, Math.min(SCREEN_META.length - 1, Number(val) || 0));
    currentIndex.value = safeIdx;
  }
);

const activeMeta = computed(() => SCREEN_META[currentIndex.value] || SCREEN_META[0]);
const activeComponent = computed(() => activeMeta.value.component);
const activePayload = computed(() => props.screens?.[activeMeta.value.key] || {});
const slideAccent = computed(() => activeMeta.value.accent);
const slideTransition = computed(() => (direction.value >= 0 ? 'wrapped-next' : 'wrapped-prev'));

function scrollToTop() {
  if (stageScrollRef.value) {
    stageScrollRef.value.scrollTo({ top: 0, behavior: 'instant' });
  }
}

function goTo(idx) {
  const target = Math.max(0, Math.min(SCREEN_META.length - 1, idx));
  if (target === currentIndex.value) return;
  direction.value = target > currentIndex.value ? 1 : -1;
  currentIndex.value = target;
  scrollToTop();
}

function nextSlide() {
  if (currentIndex.value < SCREEN_META.length - 1) {
    goTo(currentIndex.value + 1);
  }
}

function prevSlide() {
  if (currentIndex.value > 0) {
    goTo(currentIndex.value - 1);
  }
}

function onSlideEnter(el) {
  if (!canAnimate.value || !el) return;
  gsap.fromTo(
    el,
    { opacity: 0, x: direction.value >= 0 ? 28 : -28 },
    { opacity: 1, x: 0, duration: 0.34, ease: 'power3.out', clearProps: 'transform,opacity' }
  );
}

// Keyboard navigation
function onKeydown(e) {
  const tag = String(e.target?.tagName || '').toLowerCase();
  if (tag === 'input' || tag === 'textarea' || e.target?.isContentEditable) return;

  if (e.key === 'ArrowRight') {
    e.preventDefault();
    nextSlide();
  } else if (e.key === 'ArrowLeft') {
    e.preventDefault();
    prevSlide();
  } else if (e.key === 'Escape') {
    e.preventDefault();
    emit('close');
  }
}

// Touch swipe navigation (respects horizontal inner carousels marked with data-no-slide-swipe)
let touchStartX = 0;
let touchStartY = 0;
let skipSwipe = false;

function onTouchStart(e) {
  const touch = e.changedTouches?.[0];
  if (!touch) return;
  const target = e.target;
  skipSwipe = Boolean(target?.closest?.('[data-no-slide-swipe]'));
  touchStartX = touch.clientX;
  touchStartY = touch.clientY;
}

function onTouchEnd(e) {
  if (skipSwipe) return;
  const touch = e.changedTouches?.[0];
  if (!touch) return;
  const dx = touch.clientX - touchStartX;
  const dy = touch.clientY - touchStartY;
  if (Math.abs(dx) < 56) return;
  if (Math.abs(dx) < Math.abs(dy) * 1.35) return;

  if (dx < 0) {
    nextSlide();
  } else {
    prevSlide();
  }
}

let prevBodyOverflow = '';

onMounted(() => {
  if (typeof document !== 'undefined') {
    prevBodyOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
  }
  if (typeof window !== 'undefined') {
    window.addEventListener('keydown', onKeydown);
  }
});

onUnmounted(() => {
  if (typeof document !== 'undefined') {
    document.body.style.overflow = prevBodyOverflow || '';
  }
  if (typeof window !== 'undefined') {
    window.removeEventListener('keydown', onKeydown);
  }
});
</script>

<style scoped>
.wrapped-next-enter-active,
.wrapped-next-leave-active,
.wrapped-prev-enter-active,
.wrapped-prev-leave-active {
  transition: opacity 200ms ease, transform 220ms cubic-bezier(0.22, 1, 0.36, 1);
}

.wrapped-next-enter-from {
  opacity: 0;
  transform: translateX(20px);
}
.wrapped-next-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}

.wrapped-prev-enter-from {
  opacity: 0;
  transform: translateX(-20px);
}
.wrapped-prev-leave-to {
  opacity: 0;
  transform: translateX(20px);
}
</style>
