<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="space-y-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[#1646CE] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest text-white">
          <Sun class="h-3.5 w-3.5 shrink-0" />
          <span>03 // SEASONAL PULSE</span>
        </span>
        <span
          v-if="data.peakSeason && data.maxCount > 0"
          class="rounded-full border-2 border-[var(--kr-outline)] bg-[#32E05B] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[#0B1536]"
        >
          Пик формы: {{ data.peakSeason.label }}
        </span>
      </div>
      <h2 class="font-display text-3xl font-extrabold leading-tight text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl">
        Календарь по 4 сезонам
      </h2>
    </div>

    <!-- 4 Seasonal Activity Columns -->
    <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <article
        v-for="season in data.seasons"
        :key="season.key"
        class="card-poster relative flex min-w-0 flex-col justify-between gap-4 rounded-[26px] p-5 transition-all"
        :class="
          season.isPeak && data.maxCount > 0
            ? 'bg-[var(--tier-accent-soft)]'
            : 'bg-[var(--kr-surface)]'
        "
      >
        <!-- Top Info -->
        <div class="space-y-2">
          <div class="flex items-center justify-between gap-2">
            <span
              class="rounded-full border-2 border-[var(--kr-outline)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase text-[#0B1536]"
              :style="{ backgroundColor: season.accent }"
            >
              {{ season.months }}
            </span>

            <span
              v-if="season.isPeak && data.maxCount > 0"
              class="inline-flex items-center gap-1 rounded-full border-2 border-[var(--kr-outline)] bg-[#32E05B] px-2.5 py-0.5 font-mono text-[10px] font-extrabold uppercase text-[#0B1536]"
            >
              <Flame class="h-3 w-3 shrink-0" />
              <span>Пик</span>
            </span>
          </div>

          <h3 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
            {{ season.label }}
          </h3>
        </div>

        <!-- Vertical Activity Column -->
        <div class="flex h-36 items-end justify-center rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3">
          <div class="flex h-full w-full max-w-[78px] flex-col items-center justify-end gap-1.5">
            <span class="font-mono text-xs font-extrabold tabular-nums text-[var(--tier-ink)]">
              {{ season.count }}
            </span>
            <div
              class="w-full rounded-full border-2 border-[var(--kr-outline)] transition-all duration-700"
              :style="{
                height: `${barHeight(season.count)}%`,
                backgroundColor: season.accent,
              }"
            />
          </div>
        </div>

        <!-- Footer Metrics -->
        <div class="flex items-center justify-between gap-2 border-t-2 border-dashed border-[var(--kr-outline)]/25 pt-3">
          <div class="min-w-0">
            <p class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
              Оценок
            </p>
            <p class="font-mono text-sm font-extrabold tabular-nums text-[var(--tier-ink)]">
              {{ pluralRu(season.count, 'оценка', 'оценки', 'оценок') }}
            </p>
          </div>
          <div class="text-right">
            <p class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
              Средний балл
            </p>
            <p class="font-mono text-sm font-extrabold tabular-nums text-[var(--tier-ink)]">
              {{ season.avgScore !== null && season.count > 0 ? formatScore2(season.avgScore) : '—' }}
            </p>
          </div>
        </div>
      </article>
    </div>

    <!-- Seasonal Trophies Shelf -->
    <div class="card-poster rounded-[26px] p-5 sm:p-6">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div>
          <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
            Коллекция сезона
          </span>
          <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
            Сезонные кубки
          </h3>
        </div>
        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-1 font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]">
          {{ pluralRu(unlockedTrophiesCount, 'кубок', 'кубка', 'кубков') }}
        </span>
      </div>

      <div
        v-if="data.trophies.length"
        class="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4"
      >
        <div
          v-for="cup in data.trophies"
          :key="cup.key"
          class="flex min-w-0 items-center gap-3 rounded-[22px] border-2 p-3.5"
          :class="
            cup.unlocked
              ? 'border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] shadow-[3px_3px_0px_var(--kr-shadow)]'
              : 'border-dashed border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] opacity-65'
          "
        >
          <span
            class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)]"
            :class="cup.unlocked ? 'bg-[#FACC15] text-[#0B1536]' : 'bg-[var(--kr-surface)] text-[var(--tier-muted)]'"
          >
            <Trophy class="h-4 w-4" />
          </span>
          <div class="min-w-0 flex-1">
            <p class="font-display text-sm font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere]">
              {{ cup.title }}
            </p>
            <p
              v-if="cup.desc"
              class="mt-0.5 text-xs font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]"
            >
              {{ cup.desc }}
            </p>
          </div>
        </div>
      </div>

      <p
        v-else
        class="mt-4 rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] px-4 py-4 text-center text-sm font-medium text-[var(--tier-muted)]"
      >
        Сезонные кубки открываются за активные оценки в каждом времени года.
      </p>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { Flame, Sun, Trophy } from 'lucide-vue-next';
import { formatScore2, normalizeSeasonalScreen, pluralRu } from '../wrappedHelpers';

const props = defineProps({
  raw: { type: Object, default: () => ({}) },
  screens: { type: Object, default: () => ({}) },
});

const data = computed(() => normalizeSeasonalScreen(props.raw, props.screens));

const unlockedTrophiesCount = computed(
  () => data.value.trophies.filter((t) => t.unlocked).length
);

function barHeight(count) {
  if (!data.value.maxCount || count <= 0) return 10;
  return Math.max(16, Math.round((count / data.value.maxCount) * 86));
}
</script>
