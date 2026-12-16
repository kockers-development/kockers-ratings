<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="space-y-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[#FF4D8D] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest text-[#0B1536]">
          <Sparkles class="h-3.5 w-3.5 shrink-0" />
          <span>02 // GUESS YOUR VIBE</span>
        </span>
        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)]">
          Интерактив
        </span>
      </div>
      <h2 class="font-display text-3xl font-extrabold leading-tight text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl">
        {{ data.question }}
      </h2>
    </div>

    <!-- Step 1: 3 Interactive Quiz Options -->
    <div class="card-poster rounded-[28px] p-5 sm:p-7">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <p class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-muted)]">
          {{ pickedOption ? 'Твой ответ записан' : 'Выбери один из трёх вариантов' }}
        </p>
        <button
          v-if="pickedOption"
          type="button"
          class="btn-street bg-[var(--kr-surface-soft)] px-3 py-1 text-[11px] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
          @click="resetQuiz"
        >
          <RotateCcw class="h-3 w-3 shrink-0" />
          <span>Сыграть ещё раз</span>
        </button>
      </div>

      <div class="mt-4 grid gap-3 sm:grid-cols-3">
        <button
          v-for="opt in data.options"
          :key="opt"
          type="button"
          class="btn-street min-h-[3.5rem] w-full justify-between px-5 py-3 text-left text-sm"
          :class="optionButtonClass(opt)"
          @click="pickOption(opt, $event)"
        >
          <span class="min-w-0 truncate [overflow-wrap:anywhere]">{{ opt }}</span>
          <CheckCircle2
            v-if="pickedOption && isWinner(opt)"
            class="h-4 w-4 shrink-0"
          />
          <XCircle
            v-else-if="pickedOption === opt && !isWinner(opt)"
            class="h-4 w-4 shrink-0"
          />
        </button>
      </div>

      <!-- Animated Verdict Banner -->
      <Transition name="dropdown-pop">
        <div
          v-if="pickedOption"
          class="mt-5 flex flex-wrap items-center justify-between gap-3 rounded-[22px] border-2 border-[var(--kr-outline)] p-4 shadow-[3px_3px_0px_var(--kr-shadow)]"
          :class="
            isCorrect
              ? 'bg-[#D9FCE2] text-[#0B1536]'
              : 'bg-[#FFE2EC] text-[#0B1536]'
          "
        >
          <div class="min-w-0">
            <p class="font-display text-2xl font-extrabold">
              {{ isCorrect ? 'В точку!' : 'Не совсем!' }}
            </p>
            <p class="mt-0.5 text-sm font-semibold [overflow-wrap:anywhere]">
              <template v-if="data.topCategory">
                Твой главный вектор года — <strong>{{ data.topCategory }}</strong>. Нажимай на любой сектор диаграммы ниже, чтобы открыть оценки.
              </template>
              <template v-else>
                Разбивка по категориям появится сразу после первых оценок.
              </template>
            </p>
          </div>
          <span class="rounded-full border-2 border-[#0B1536] bg-white px-3.5 py-1 font-mono text-xs font-extrabold uppercase text-[#0B1536]">
            {{ data.topCategory || '—' }}
          </span>
        </div>
      </Transition>
    </div>

    <!-- Step 2: Interactive SVG Donut Chart + Sector Cards -->
    <Transition name="poster-reveal">
      <div
        v-if="pickedOption"
        class="grid gap-6 lg:grid-cols-12"
      >
        <!-- SVG Donut Chart -->
        <div class="card-poster flex flex-col items-center justify-between gap-5 rounded-[28px] p-6 lg:col-span-5">
          <div class="w-full">
            <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
              Распределение за год
            </span>
            <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
              Доля категорий
            </h3>
          </div>

          <div
            v-if="segments.length"
            class="relative flex w-full max-w-[270px] items-center justify-center"
          >
            <svg viewBox="0 0 220 220" class="h-full w-full overflow-visible">
              <circle
                cx="110"
                cy="110"
                r="76"
                fill="none"
                stroke="var(--kr-surface-soft)"
                stroke-width="34"
              />
              <circle
                v-for="seg in segments"
                :key="seg.id"
                cx="110"
                cy="110"
                r="76"
                fill="none"
                :stroke="seg.color"
                :stroke-width="activeCategoryId === seg.id ? 40 : 32"
                :stroke-dasharray="`${seg.dashLen} ${circumference}`"
                :stroke-dashoffset="seg.dashOffset"
                transform="rotate(-90 110 110)"
                class="cursor-pointer transition-all duration-300"
                :opacity="!activeCategoryId || activeCategoryId === seg.id ? 1 : 0.45"
                @click="selectSector(seg)"
              />
              <!-- Crisp Ink Rings -->
              <circle
                cx="110"
                cy="110"
                r="92"
                fill="none"
                stroke="var(--kr-outline)"
                stroke-width="2"
                class="pointer-events-none"
              />
              <circle
                cx="110"
                cy="110"
                r="60"
                fill="none"
                stroke="var(--kr-outline)"
                stroke-width="2"
                class="pointer-events-none"
              />
            </svg>

            <div class="pointer-events-none absolute inset-0 flex flex-col items-center justify-center px-8 text-center">
              <span class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                {{ activeSector ? 'Сектор' : 'Всего' }}
              </span>
              <span class="font-display text-2xl font-extrabold tabular-nums text-[var(--tier-ink)]">
                {{ activeSector ? `${Math.round(activeSector.percent)}%` : data.totalRatings }}
              </span>
              <span class="max-w-[96px] truncate font-mono text-[10px] font-bold text-[var(--tier-ink)]">
                {{ activeSector ? activeSector.label : 'оценок' }}
              </span>
            </div>
          </div>

          <div
            v-else
            class="flex h-48 w-full items-center justify-center rounded-[22px] border-2 border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] p-6 text-center text-sm font-medium text-[var(--tier-muted)]"
          >
            В этом году ещё нет оценок по категориям.
          </div>

          <!-- Clickable Sector Legend Pills -->
          <div v-if="segments.length" class="flex w-full flex-wrap justify-center gap-2">
            <button
              v-for="seg in segments"
              :key="`leg-${seg.id}`"
              type="button"
              class="inline-flex max-w-full cursor-pointer items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] px-3 py-1.5 font-mono text-xs font-bold transition-all"
              :class="
                activeCategoryId === seg.id
                  ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[3px_3px_0px_var(--kr-shadow)]'
                  : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
              "
              @click="selectSector(seg)"
            >
              <span
                class="h-3 w-3 shrink-0 rounded-full border border-[var(--kr-outline)]"
                :style="{ backgroundColor: seg.color }"
              />
              <span class="truncate">{{ seg.label }}</span>
              <span class="shrink-0 opacity-80">{{ seg.count }}</span>
            </button>
          </div>
        </div>

        <!-- Selected Sector Rated Items -->
        <div class="card-poster flex min-w-0 flex-col justify-between rounded-[28px] p-6 lg:col-span-7">
          <div>
            <div class="flex flex-wrap items-center justify-between gap-3 border-b-2 border-dashed border-[var(--kr-outline)]/30 pb-4">
              <div class="min-w-0">
                <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  Оценённое в категории
                </span>
                <h3 class="mt-0.5 font-display text-2xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ activeSector ? activeSector.label : 'Выбери сектор' }}
                </h3>
              </div>

              <div v-if="activeSector" class="flex flex-wrap items-center gap-2">
                <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-3 py-1 font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]">
                  {{ pluralRu(activeSector.count, 'оценка', 'оценки', 'оценок') }}
                </span>
                <span
                  v-if="activeSector.avgScore !== null"
                  class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-1 font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]"
                >
                  Средн. {{ formatScore2(activeSector.avgScore) }}
                </span>
              </div>
            </div>

            <div
              v-if="activeSector?.items?.length"
              class="mt-4 grid max-h-[340px] gap-3 overflow-y-auto pr-1 sm:grid-cols-2"
            >
              <router-link
                v-for="item in activeSector.items"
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
                  <p class="line-clamp-2 font-display text-sm font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere] group-hover:underline">
                    {{ item.title }}
                  </p>
                  <div class="mt-1 flex items-center gap-1.5">
                    <span
                      class="rounded-full border border-[var(--kr-outline)] px-2 py-0.5 font-mono text-[10px] font-bold tabular-nums"
                      :style="{ backgroundColor: item.rankMeta.bg, color: item.rankMeta.text }"
                    >
                      {{ formatScore2(item.score) }}
                    </span>
                    <span class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                      {{ item.rankMeta.label }}
                    </span>
                  </div>
                </div>
                <ArrowUpRight class="h-4 w-4 shrink-0 text-[var(--tier-muted)]" />
              </router-link>
            </div>

            <div
              v-else
              class="mt-5 space-y-3 rounded-[22px] border-2 border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] p-6 text-center"
            >
              <p class="text-sm font-semibold text-[var(--tier-ink)]">
                {{
                  activeSector
                    ? `${activeSector.label}: ${pluralRu(activeSector.count, 'оценка', 'оценки', 'оценок')}`
                    : 'Выбери сектор слева — откроется сводка по категории.'
                }}
              </p>
              <p
                v-if="data.topSubcategory"
                class="text-xs font-medium text-[var(--tier-muted)]"
              >
                Любимая подкатегория года — <strong>{{ data.topSubcategory.name }}</strong> ({{ pluralRu(data.topSubcategory.count, 'оценка', 'оценки', 'оценок') }}).
              </p>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue';
import {
  ArrowUpRight,
  CheckCircle2,
  RotateCcw,
  Sparkles,
  XCircle,
} from 'lucide-vue-next';
import { formatScore2, normalizeVibeScreen, pluralRu } from '../wrappedHelpers';
import WrappedItemThumb from '../WrappedItemThumb.vue';

const props = defineProps({
  raw: { type: Object, default: () => ({}) },
});

const data = computed(() => normalizeVibeScreen(props.raw));
const pickedOption = ref('');
const activeCategoryId = ref('');

const circumference = 2 * Math.PI * 76;

const segments = computed(() => {
  const list = data.value.categories;
  const total = list.reduce((s, c) => s + (c.count || 0), 0);
  if (total <= 0) return [];

  let offset = 0;
  return list.map((cat) => {
    const ratio = cat.count / total;
    const dashLen = ratio * circumference;
    const seg = {
      ...cat,
      dashLen,
      dashOffset: -offset,
    };
    offset += dashLen;
    return seg;
  });
});

watch(
  segments,
  (list) => {
    if (list.length && !activeCategoryId.value) {
      activeCategoryId.value = list[0].id;
    }
  },
  { immediate: true }
);

const activeSector = computed(
  () => segments.value.find((s) => s.id === activeCategoryId.value) || segments.value[0] || null
);

function isWinner(opt) {
  return opt.trim().toLowerCase() === data.value.topCategory.trim().toLowerCase();
}

const isCorrect = computed(() => Boolean(pickedOption.value && isWinner(pickedOption.value)));

function pickOption(opt, event) {
  pickedOption.value = opt;
  const matchingCat = segments.value.find(
    (s) => s.label.trim().toLowerCase() === opt.trim().toLowerCase()
  );
  if (matchingCat) {
    activeCategoryId.value = matchingCat.id;
  } else if (segments.value[0]) {
    activeCategoryId.value = segments.value[0].id;
  }
  if (typeof window !== 'undefined') {
    window.dispatchEvent(
      new CustomEvent('kockers:spark', {
        detail: {
          x: event?.clientX,
          y: event?.clientY,
          count: 14,
          color: isWinner(opt) ? '#32E05B' : '#FF4D8D',
          boost: true,
        },
      })
    );
  }
}

function resetQuiz() {
  pickedOption.value = '';
}

function selectSector(seg) {
  activeCategoryId.value = seg.id;
}

function optionButtonClass(opt) {
  if (!pickedOption.value) {
    return 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]';
  }
  if (isWinner(opt)) {
    return 'bg-[#32E05B] text-[#0B1536]';
  }
  if (pickedOption.value === opt) {
    return 'bg-[#FF4D8D] text-[#0B1536]';
  }
  return 'bg-[var(--kr-surface-soft)] text-[var(--tier-muted)] opacity-60';
}
</script>
