<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="space-y-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[#FF4D8D] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest text-[#0B1536]">
          <Flame class="h-3.5 w-3.5 shrink-0" />
          <span>06 // MAINSTREAM VS REBEL</span>
        </span>
        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)]">
          {{ data.label }}
        </span>
      </div>
      <h2 class="font-display text-3xl font-extrabold leading-tight text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl">
        Бунтарь против толпы
      </h2>
    </div>

    <!-- Mainstream Sync Meter -->
    <div class="card-poster rounded-[28px] p-6 sm:p-7">
      <div class="flex flex-wrap items-end justify-between gap-4">
        <div class="min-w-0">
          <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
            Индекс совпадения с комьюнити
          </span>
          <div class="mt-1 flex items-baseline gap-3">
            <span class="font-display text-5xl font-extrabold tabular-nums text-[var(--tier-ink)] sm:text-6xl">
              {{ data.matchPercent }}%
            </span>
            <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-extrabold uppercase text-[var(--tier-contrast-ink)]">
              {{ data.label }}
            </span>
          </div>
        </div>

        <div class="text-right font-mono text-xs font-bold uppercase text-[var(--tier-muted)]">
          Бунтарство: {{ data.rebelPercent }}%
        </div>
      </div>

      <div class="mt-5 space-y-2">
        <div class="relative h-5 w-full overflow-hidden rounded-full border-2 border-[var(--kr-outline)] bg-[#FFE2EC]">
          <div
            class="h-full rounded-full bg-[#32E05B] transition-all duration-700"
            :style="{ width: `${Math.max(4, data.matchPercent)}%` }"
          />
        </div>
        <div class="flex justify-between font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
          <span>0% — Чистый бунтарь</span>
          <span>100% — Голос зала</span>
        </div>
      </div>
    </div>

    <!-- 2 Contrast Cards -->
    <div class="grid gap-6 md:grid-cols-2">
      <!-- Card 1: Misunderstood Masterpiece -->
      <div class="card-poster flex min-w-0 flex-col justify-between rounded-[28px] bg-[#D9FCE2] p-6 text-[#0B1536]">
        <div class="space-y-4">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <span class="inline-flex items-center gap-1.5 rounded-full border-2 border-[#0B1536] bg-[#32E05B] px-3 py-1 font-mono text-[10px] font-extrabold uppercase tracking-wider text-[#0B1536]">
              <Gem class="h-3.5 w-3.5 shrink-0" />
              <span>Непонятый шедевр</span>
            </span>
            <span class="font-mono text-[11px] font-bold uppercase text-[#1E3A5F]">
              Ты выше толпы
            </span>
          </div>

          <template v-if="data.masterpiece">
            <router-link
              :to="data.masterpiece.route"
              class="group flex min-w-0 items-center gap-4 rounded-[22px] border-2 border-[#0B1536] bg-white p-3.5 shadow-[4px_4px_0px_#0B1536] transition-transform hover:-translate-y-0.5"
            >
              <WrappedItemThumb
                :src="data.masterpiece.coverUrl"
                :title="data.masterpiece.title"
                class="h-24 w-16"
              />
              <div class="min-w-0 flex-1 space-y-2">
                <h3 class="line-clamp-2 font-display text-lg font-extrabold leading-snug text-[#0B1536] [overflow-wrap:anywhere] group-hover:underline">
                  {{ data.masterpiece.title }}
                </h3>
                <div class="flex flex-wrap items-center gap-2 font-mono text-xs font-extrabold">
                  <span class="rounded-full border border-[#0B1536] bg-[#32E05B] px-2.5 py-0.5">
                    Ты: {{ formatScore2(data.masterpiece.score) }}
                  </span>
                  <span class="rounded-full border border-[#0B1536] bg-[#E6EEFF] px-2.5 py-0.5 text-[#33457A]">
                    Толпа: {{ formatScore2(data.masterpiece.communityScore) }}
                  </span>
                </div>
              </div>
              <ArrowUpRight class="h-5 w-5 shrink-0 text-[#0B1536]" />
            </router-link>
          </template>
          <p
            v-else
            class="rounded-[22px] border-2 border-dashed border-[#0B1536]/30 bg-white/70 p-5 text-sm font-medium text-[#33457A]"
          >
            В этом году у тебя не нашлось объекта, который ты оценил сильно выше комьюнити.
          </p>
        </div>
      </div>

      <!-- Card 2: Hype Missed You -->
      <div class="card-poster flex min-w-0 flex-col justify-between rounded-[28px] bg-[#FFE2EC] p-6 text-[#0B1536]">
        <div class="space-y-4">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <span class="inline-flex items-center gap-1.5 rounded-full border-2 border-[#0B1536] bg-[#FF4D8D] px-3 py-1 font-mono text-[10px] font-extrabold uppercase tracking-wider text-[#0B1536]">
              <ThumbsDown class="h-3.5 w-3.5 shrink-0" />
              <span>Хайп мимо тебя</span>
            </span>
            <span class="font-mono text-[11px] font-bold uppercase text-[#5C1933]">
              Толпа в восторге, ты — нет
            </span>
          </div>

          <template v-if="data.hypeMissed">
            <router-link
              :to="data.hypeMissed.route"
              class="group flex min-w-0 items-center gap-4 rounded-[22px] border-2 border-[#0B1536] bg-white p-3.5 shadow-[4px_4px_0px_#0B1536] transition-transform hover:-translate-y-0.5"
            >
              <WrappedItemThumb
                :src="data.hypeMissed.coverUrl"
                :title="data.hypeMissed.title"
                class="h-24 w-16"
              />
              <div class="min-w-0 flex-1 space-y-2">
                <h3 class="line-clamp-2 font-display text-lg font-extrabold leading-snug text-[#0B1536] [overflow-wrap:anywhere] group-hover:underline">
                  {{ data.hypeMissed.title }}
                </h3>
                <div class="flex flex-wrap items-center gap-2 font-mono text-xs font-extrabold">
                  <span class="rounded-full border border-[#0B1536] bg-[#FF4D8D] px-2.5 py-0.5">
                    Ты: {{ formatScore2(data.hypeMissed.score) }}
                  </span>
                  <span class="rounded-full border border-[#0B1536] bg-[#E6EEFF] px-2.5 py-0.5 text-[#33457A]">
                    Толпа: {{ formatScore2(data.hypeMissed.communityScore) }}
                  </span>
                </div>
              </div>
              <ArrowUpRight class="h-5 w-5 shrink-0 text-[#0B1536]" />
            </router-link>
          </template>
          <p
            v-else
            class="rounded-[22px] border-2 border-dashed border-[#0B1536]/30 bg-white/70 p-5 text-sm font-medium text-[#5C1933]"
          >
            Громкие хиты комьюнити пока не попадали под твой жёсткий разбор.
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { ArrowUpRight, Flame, Gem, ThumbsDown } from 'lucide-vue-next';
import { formatScore2, normalizeRebelScreen } from '../wrappedHelpers';
import WrappedItemThumb from '../WrappedItemThumb.vue';

const props = defineProps({
  raw: { type: Object, default: () => ({}) },
});

const data = computed(() => normalizeRebelScreen(props.raw));
</script>
