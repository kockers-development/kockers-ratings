<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="space-y-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[#32E05B] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest text-[#0B1536]">
          <Activity class="h-3.5 w-3.5 shrink-0" />
          <span>01 // THE SCALE</span>
        </span>
        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)]">
          Итоги {{ year }}
        </span>
      </div>
      <h2 class="font-display text-3xl font-extrabold leading-tight text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl">
        Твой год в цифрах
      </h2>
    </div>

    <!-- Hero Percentile Banner + Total Ratings -->
    <div class="grid gap-5 lg:grid-cols-12">
      <div class="card-zine-deck poster-hero-bg relative overflow-hidden rounded-[28px] p-6 text-white lg:col-span-7 sm:p-8">
        <div class="poster-distress" aria-hidden="true" />
        <div class="relative z-10 flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
          <div class="min-w-0">
            <span class="font-mono text-xs font-bold uppercase tracking-widest text-[#32E05B]">
              Всего оценок за год
            </span>
            <div class="mt-2 font-display text-6xl font-extrabold leading-none tracking-tight text-white drop-shadow-[4px_4px_0px_#08112B] sm:text-7xl">
              <CountUpScore :value="data.totalRatings" :decimals="0" :duration="620" />
            </div>
            <p class="mt-2 font-mono text-xs font-bold uppercase tracking-wider text-white/85">
              {{ ratingsWord }} в каталоге Kockers
            </p>
          </div>

          <div class="rounded-[22px] border-2 border-[#08112B] bg-[#32E05B] px-4 py-3 text-[#0B1536] shadow-[4px_4px_0px_#08112B]">
            <p class="font-mono text-[10px] font-bold uppercase tracking-wider">
              Процентиль комьюнити
            </p>
            <p class="mt-1 font-display text-2xl font-extrabold leading-tight sm:text-3xl">
              Активнее {{ data.percentile }}%
            </p>
            <p class="mt-0.5 text-[11px] font-bold">
              участников Kockers
            </p>
          </div>
        </div>
      </div>

      <!-- Streak & Activity Stats -->
      <div class="grid gap-4 sm:grid-cols-3 lg:col-span-5 lg:grid-cols-1">
        <div class="card-poster flex min-w-0 items-center justify-between gap-4 rounded-[24px] p-5">
          <div class="min-w-0">
            <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
              Движений ползунков
            </span>
            <p class="mt-1 font-display text-3xl font-extrabold text-[var(--tier-ink)]">
              <CountUpScore :value="data.sliderMoves" :decimals="0" :duration="560" />
            </p>
          </div>
          <span class="flex h-12 w-12 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[#1646CE] text-white shadow-[3px_3px_0px_var(--kr-shadow)]">
            <SlidersHorizontal class="h-5 w-5" />
          </span>
        </div>

        <div class="card-poster flex min-w-0 items-center justify-between gap-4 rounded-[24px] p-5">
          <div class="min-w-0">
            <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
              {{ data.isWordMetric ? 'Слов в отзывах' : 'Символов в отзывах' }}
            </span>
            <p class="mt-1 font-display text-3xl font-extrabold text-[var(--tier-ink)]">
              <CountUpScore :value="data.reviewChars" :decimals="0" :duration="580" />
            </p>
          </div>
          <span class="flex h-12 w-12 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[#FF4D8D] text-[#0B1536] shadow-[3px_3px_0px_var(--kr-shadow)]">
            <Feather class="h-5 w-5" />
          </span>
        </div>

        <div class="card-poster flex min-w-0 items-center justify-between gap-4 rounded-[24px] p-5">
          <div class="min-w-0">
            <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
              Самый длинный стрик
            </span>
            <p class="mt-1 font-display text-3xl font-extrabold text-[var(--tier-ink)]">
              {{ streakLabel }}
            </p>
            <p
              v-if="data.streakRange"
              class="mt-0.5 font-mono text-[10px] font-bold text-[var(--tier-muted)]"
            >
              {{ data.streakRange }}
            </p>
          </div>
          <span class="flex h-12 w-12 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[#32E05B] text-[#0B1536] shadow-[3px_3px_0px_var(--kr-shadow)]">
            <Flame class="h-5 w-5" />
          </span>
        </div>
      </div>
    </div>

    <!-- Most Productive Day (Interactive Clickable Reveal) -->
    <div class="card-poster rounded-[26px] p-5 sm:p-6">
      <div class="flex flex-wrap items-center justify-between gap-4">
        <div class="min-w-0 space-y-1">
          <span class="inline-flex items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-ink)]">
            <Calendar class="h-3 w-3 shrink-0" />
            <span>Самый продуктивный день года</span>
          </span>
          <h3 class="font-display text-2xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
            {{ productiveDayTitle }}
          </h3>
          <p class="text-xs font-medium text-[var(--tier-muted)]">
            {{
              data.productiveDay.count > 0
                ? `В этот день ты выставил ${pluralRu(data.productiveDay.count, 'оценку', 'оценки', 'оценок')}.`
                : data.peakMonth
                  ? `Пик активности — ${data.peakMonth.label_ru} (${pluralRu(data.peakMonth.ratings_count, 'оценка', 'оценки', 'оценок')}).`
                  : 'Поставь первую оценку — и твой рекордный день появится здесь.'
            }}
          </p>
        </div>

        <button
          v-if="data.productiveDay.count > 0"
          type="button"
          class="btn-street bg-[var(--tier-accent)] px-4 py-2 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
          :aria-expanded="dayOpen"
          @click="dayOpen = !dayOpen"
        >
          <span>{{ dayOpen ? 'Скрыть список' : `Показать оценённое (${data.productiveDay.items.length || data.productiveDay.count})` }}</span>
          <ChevronDown
            class="h-4 w-4 shrink-0 transition-transform duration-200"
            :class="dayOpen ? 'rotate-180' : ''"
          />
        </button>
      </div>

      <Transition name="dropdown-pop">
        <div v-if="dayOpen" class="mt-5 border-t-2 border-dashed border-[var(--kr-outline)]/30 pt-4">
          <div
            v-if="data.productiveDay.items.length"
            class="grid gap-3 sm:grid-cols-2 lg:grid-cols-3"
          >
            <router-link
              v-for="item in data.productiveDay.items"
              :key="item.id || item.title"
              :to="item.route"
              class="group flex min-w-0 items-center gap-3 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3 transition-transform hover:-translate-y-0.5 hover:bg-[var(--tier-accent-soft)]"
            >
              <WrappedItemThumb
                :src="item.coverUrl"
                :title="item.title"
                class="h-16 w-12"
              />
              <div class="min-w-0 flex-1">
                <p class="truncate font-display text-sm font-extrabold text-[var(--tier-ink)] group-hover:underline">
                  {{ item.title }}
                </p>
                <div class="mt-1 flex flex-wrap items-center gap-1.5">
                  <span
                    class="rounded-full border border-[var(--kr-outline)] px-2 py-0.5 font-mono text-[10px] font-bold tabular-nums"
                    :style="{ backgroundColor: item.rankMeta.bg, color: item.rankMeta.text }"
                  >
                    {{ formatScore2(item.score) }}
                  </span>
                  <span class="truncate font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                    {{ item.categoryName }}
                  </span>
                </div>
              </div>
              <ArrowUpRight class="h-4 w-4 shrink-0 text-[var(--tier-muted)] group-hover:text-[var(--tier-ink)]" />
            </router-link>
          </div>
          <p
            v-else
            class="rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] px-4 py-3 text-center font-mono text-xs font-bold text-[var(--tier-muted)]"
          >
            Список объектов за этот день пока пуст.
          </p>
        </div>
      </Transition>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import {
  Activity,
  ArrowUpRight,
  Calendar,
  ChevronDown,
  Feather,
  Flame,
  SlidersHorizontal,
} from 'lucide-vue-next';
import {
  formatDateRu,
  formatScore2,
  normalizeScaleScreen,
  pluralRu,
} from '../wrappedHelpers';
import WrappedItemThumb from '../WrappedItemThumb.vue';
import CountUpScore from '@/components/fx/CountUpScore.vue';

const props = defineProps({
  raw: { type: Object, default: () => ({}) },
  screens: { type: Object, default: () => ({}) },
  year: { type: Number, default: 2027 },
});

const data = computed(() => normalizeScaleScreen(props.raw, props.screens));
const dayOpen = ref(false);

const ratingsWord = computed(() =>
  pluralRu(data.value.totalRatings, 'выставленная оценка', 'выставленные оценки', 'выставленных оценок')
);

const streakLabel = computed(() =>
  pluralRu(data.value.longestStreak, 'день', 'дня', 'дней')
);

const productiveDayTitle = computed(() => {
  if (data.value.productiveDay.date) {
    return formatDateRu(data.value.productiveDay.date, true);
  }
  if (data.value.peakMonth?.label_ru) {
    return `${data.value.peakMonth.label_ru} ${props.year}`;
  }
  return 'Ещё впереди';
});
</script>
