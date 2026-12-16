<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="space-y-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[#36281B] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest text-[#F2D8BE]">
          <Skull class="h-3.5 w-3.5 shrink-0" />
          <span>09 // HALL OF SHAME</span>
        </span>
        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)]">
          Топ-3 разочарований
        </span>
      </div>
      <h2 class="font-display text-3xl font-extrabold leading-tight text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl">
        Кладбище разочарований
      </h2>
    </div>

    <!-- Penalty Counter + Main Letdown -->
    <div class="grid gap-6 lg:grid-cols-12">
      <!-- Total Penalty Counter -->
      <div class="card-tier card-tier-dirt flex min-w-0 flex-col justify-between rounded-[28px] p-6 lg:col-span-5">
        <div class="space-y-2">
          <span class="inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[#FF4D8D] px-3 py-0.5 font-mono text-[10px] font-extrabold uppercase text-[#0B1536]">
            <Flame class="h-3.5 w-3.5 shrink-0" />
            <span>Штрафной фонд года</span>
          </span>
          <p class="font-mono text-xs font-bold uppercase tracking-wider opacity-80">
            Суммарно списано штрафных баллов
          </p>
        </div>

        <div class="my-4 font-display text-6xl font-extrabold leading-none tracking-tight sm:text-7xl">
          −<CountUpScore :value="data.totalPenalty" :decimals="2" :duration="640" />
        </div>

        <p class="text-xs font-semibold leading-relaxed opacity-85">
          Столько баллов твои оценки не добрали до потолка 25.00 на самых слабых объектах года.
        </p>
      </div>

      <!-- Main Letdown of the Year -->
      <div class="card-poster flex min-w-0 flex-col justify-between rounded-[28px] bg-[#FFE2EC] p-6 text-[#0B1536] lg:col-span-7">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <span class="inline-flex items-center gap-1.5 rounded-full border-2 border-[#0B1536] bg-[#FF4D8D] px-3 py-1 font-mono text-[10px] font-extrabold uppercase tracking-wider text-[#0B1536]">
            <AlertTriangle class="h-3.5 w-3.5 shrink-0" />
            <span>Главный облом года</span>
          </span>
          <span class="font-mono text-[11px] font-bold uppercase text-[#5C1933]">
            Высокая «Задумка» × провал в «Качестве»
          </span>
        </div>

        <template v-if="data.letdown">
          <div class="mt-4 flex flex-col gap-4 sm:flex-row sm:items-center">
            <router-link :to="data.letdown.route" class="shrink-0 self-start">
              <WrappedItemThumb
                :src="data.letdown.coverUrl"
                :title="data.letdown.title"
                class="h-28 w-20 shadow-[3px_3px_0px_#0B1536]"
              />
            </router-link>

            <div class="min-w-0 flex-1 space-y-3">
              <div class="flex flex-wrap items-start justify-between gap-2">
                <router-link
                  :to="data.letdown.route"
                  class="font-display text-2xl font-extrabold leading-tight text-[#0B1536] [overflow-wrap:anywhere] hover:underline"
                >
                  {{ data.letdown.title }}
                </router-link>
                <span class="shrink-0 rounded-full border-2 border-[#0B1536] bg-white px-3 py-0.5 font-mono text-xs font-extrabold tabular-nums">
                  {{ formatScore2(data.letdown.score) }}
                </span>
              </div>

              <!-- Idea vs Quality Contrast Bars OR Penalty Breakdown -->
              <div v-if="data.letdown.ideaScore !== null" class="grid gap-2.5 sm:grid-cols-2">
                <div class="rounded-[20px] border-2 border-[#0B1536] bg-white p-3">
                  <div class="flex items-center justify-between font-mono text-[11px] font-bold uppercase">
                    <span>Идея</span>
                    <span>{{ data.letdown.ideaScore.toFixed(1) }} / 5</span>
                  </div>
                  <div class="mt-1.5 h-2.5 w-full overflow-hidden rounded-full border border-[#0B1536] bg-[#E6EEFF]">
                    <div
                      class="h-full rounded-full bg-[#32E05B]"
                      :style="{ width: `${Math.min(100, (data.letdown.ideaScore / 5) * 100)}%` }"
                    />
                  </div>
                </div>

                <div class="rounded-[20px] border-2 border-[#0B1536] bg-white p-3">
                  <div class="flex items-center justify-between font-mono text-[11px] font-bold uppercase">
                    <span>Качество</span>
                    <span>{{ (data.letdown.qualityScore || 0).toFixed(1) }} / 5</span>
                  </div>
                  <div class="mt-1.5 h-2.5 w-full overflow-hidden rounded-full border border-[#0B1536] bg-[#E6EEFF]">
                    <div
                      class="h-full rounded-full bg-[#FF4D8D]"
                      :style="{ width: `${Math.min(100, ((data.letdown.qualityScore || 0) / 5) * 100)}%` }"
                    />
                  </div>
                </div>
              </div>

              <div v-else class="grid gap-2.5 sm:grid-cols-2">
                <div class="rounded-[20px] border-2 border-[#0B1536] bg-white p-3">
                  <p class="font-mono text-[10px] font-bold uppercase text-[#33457A]">
                    База до штрафа
                  </p>
                  <p class="mt-0.5 font-mono text-lg font-extrabold tabular-nums text-[#0B1536]">
                    {{ formatScore2(data.letdown.rawScore ?? data.letdown.score) }}
                  </p>
                </div>
                <div class="rounded-[20px] border-2 border-[#0B1536] bg-white p-3">
                  <p class="font-mono text-[10px] font-bold uppercase text-[#5C1933]">
                    Списано штрафами
                  </p>
                  <p class="mt-0.5 font-mono text-lg font-extrabold tabular-nums text-[#D9266B]">
                    −{{ formatScore2(data.letdown.penalty) }}
                  </p>
                </div>
              </div>
            </div>
          </div>
        </template>

        <p
          v-else
          class="mt-4 rounded-[22px] border-2 border-dashed border-[#0B1536]/30 bg-white/70 p-6 text-sm font-medium text-[#5C1933]"
        >
          Пока не попалось ни одного проекта, где сильная идея разбилась бы о слабое исполнение.
        </p>
      </div>
    </div>

    <!-- TOP-3 Worst Items -->
    <div class="space-y-3">
      <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
        ТОП-3 худших объекта года
      </h3>

      <div v-if="data.worstItems.length" class="grid gap-4 md:grid-cols-3">
        <router-link
          v-for="(item, idx) in data.worstItems"
          :key="item.id || idx"
          :to="item.route"
          class="card-poster group flex min-w-0 items-center gap-4 rounded-[24px] p-4"
        >
          <WrappedItemThumb
            :src="item.coverUrl"
            :title="item.title"
            class="h-24 w-16"
          />

          <div class="min-w-0 flex-1 space-y-1.5">
            <div class="flex items-center justify-between gap-2">
              <span class="rounded-full border border-[var(--kr-outline)] bg-[#36281B] px-2.5 py-0.5 font-mono text-[10px] font-extrabold text-[#F2D8BE]">
                АНТИ-#{{ idx + 1 }}
              </span>
              <span
                class="rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-xs font-extrabold tabular-nums"
                :style="{ backgroundColor: item.rankMeta.bg, color: item.rankMeta.text }"
              >
                {{ formatScore2(item.score) }}
              </span>
            </div>

            <h4 class="line-clamp-2 font-display text-base font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere] group-hover:underline">
              {{ item.title }}
            </h4>

            <p
              v-if="cleanReview(item.verdict)"
              class="line-clamp-2 text-xs font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]"
            >
              {{ cleanReview(item.verdict) }}
            </p>
          </div>
          <ArrowUpRight class="h-4 w-4 shrink-0 text-[var(--tier-muted)]" />
        </router-link>
      </div>

      <div
        v-else
        class="card-poster bg-halftone rounded-[24px] p-8 text-center text-sm font-medium text-[var(--tier-muted)]"
      >
        В этом году у тебя нет провальных оценок — пока ни одного объекта в зоне разочарований.
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { AlertTriangle, ArrowUpRight, Flame, Skull } from 'lucide-vue-next';
import { markdownToPreviewText } from '@/utils/markdown';
import { formatScore2, normalizeHallOfShameScreen } from '../wrappedHelpers';
import WrappedItemThumb from '../WrappedItemThumb.vue';
import CountUpScore from '@/components/fx/CountUpScore.vue';

const props = defineProps({
  raw: { type: Object, default: () => ({}) },
  screens: { type: Object, default: () => ({}) },
});

const data = computed(() => normalizeHallOfShameScreen(props.raw, props.screens));

function cleanReview(text) {
  return markdownToPreviewText(text || '');
}
</script>
