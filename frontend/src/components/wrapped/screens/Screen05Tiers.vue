<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="space-y-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[#1646CE] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest text-white">
          <Crown class="h-3.5 w-3.5 shrink-0" />
          <span>05 // YOUR TIER PYRAMID</span>
        </span>
        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)]">
          {{ totalRatingsLabel }}
        </span>
      </div>
      <h2 class="font-display text-3xl font-extrabold leading-tight text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl">
        Распределение по лигам и Архетип
      </h2>
    </div>

    <div class="grid gap-6 lg:grid-cols-12 lg:items-stretch">
      <!-- Left: 6-Tier Pyramid -->
      <div class="card-poster flex min-w-0 flex-col justify-between rounded-[28px] p-5 sm:p-7 lg:col-span-7">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
              Пирамида 6 рангов
            </span>
            <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
              Как распределились твои оценки
            </h3>
          </div>
        </div>

        <div class="mt-5 flex flex-col items-center gap-2.5">
          <div
            v-for="tier in data.pyramid"
            :key="tier.key"
            class="flex w-full justify-center"
          >
            <div
              class="flex min-w-0 items-center justify-between gap-3 rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-2 shadow-[3px_3px_0px_var(--kr-shadow)] transition-transform duration-200 hover:-translate-y-0.5"
              :style="{
                width: `${tier.pyramidWidthPct}%`,
                minWidth: 'min(100%, 230px)',
                backgroundColor: tier.bg,
                color: tier.text,
              }"
            >
              <div class="flex min-w-0 items-center gap-2">
                <img
                  :src="tier.gif"
                  :alt="tier.label"
                  class="h-7 w-7 shrink-0 object-contain"
                />
                <span class="truncate font-mono text-xs font-extrabold uppercase tracking-wider">
                  {{ tier.label }}
                </span>
              </div>

              <div class="flex shrink-0 items-center gap-1.5 font-mono text-xs font-extrabold tabular-nums">
                <span>{{ tier.count }}</span>
                <span class="rounded-full bg-black/15 px-2 py-0.5 text-[10px]">
                  {{ tier.percent }}%
                </span>
              </div>
            </div>
          </div>
        </div>

        <p class="mt-5 text-center font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
          От редкого Diamond (22.01+) до беспощадного Dirt (≤ 5.00)
        </p>
      </div>

      <!-- Right: Collectible Archetype Die-Cut Sticker -->
      <div class="flex min-w-0 flex-col lg:col-span-5">
        <TiltHoloCard :max-tilt="5" :scale="1.015" tier="diamond" class="h-full">
          <div
            class="card-zine-deck relative flex h-full flex-col justify-between overflow-visible rounded-[28px] p-6 sm:p-7"
            :style="{
              backgroundColor: data.archetype.bg,
              color: data.archetype.text,
            }"
          >
            <ChromeStar3D
              variant="diamond"
              size="md"
              class="absolute -right-3 -top-4 z-20"
            />
            <div
              class="street-tape pointer-events-none absolute -top-3 left-8 z-20 h-5 w-24 -rotate-3"
              aria-hidden="true"
            />

            <div class="space-y-4">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <span
                  class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[#0B1536] px-3 py-1 font-mono text-[10px] font-extrabold uppercase tracking-widest text-[#0B1536]"
                  :style="{ backgroundColor: data.archetype.accent }"
                >
                  <Award class="h-3.5 w-3.5 shrink-0" />
                  <span>Архетип года</span>
                </span>

                <span class="rounded-full border border-current/30 bg-black/15 px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider">
                  {{ data.archetype.badge }}
                </span>
              </div>

              <div class="pt-2">
                <h3 class="font-display text-3xl font-extrabold leading-[1.05] [overflow-wrap:anywhere] sm:text-4xl">
                  {{ data.archetype.title }}
                </h3>
                <GraffitiArt
                  kind="underline"
                  :color="data.archetype.accent"
                  class="mt-2 h-3 w-full max-w-[200px]"
                />
              </div>

              <p class="rounded-[22px] border-2 border-[#08112B]/40 bg-black/20 p-4 text-sm font-medium leading-relaxed [overflow-wrap:anywhere]">
                {{ data.archetype.desc }}
              </p>
            </div>

            <div class="mt-6 flex items-center justify-between gap-3 border-t-2 border-dashed border-current/25 pt-4 font-mono text-[11px] font-bold uppercase tracking-wider opacity-85">
              <span>COLLECTOR EDITION</span>
              <span>#{{ data.archetype.key.toUpperCase() }}</span>
            </div>
          </div>
        </TiltHoloCard>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { Award, Crown } from 'lucide-vue-next';
import { normalizeTiersScreen, pluralRu } from '../wrappedHelpers';
import ChromeStar3D from '@/components/fx/ChromeStar3D.vue';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import TiltHoloCard from '@/components/fx/TiltHoloCard.vue';

const props = defineProps({
  raw: { type: Object, default: () => ({}) },
  screens: { type: Object, default: () => ({}) },
});

const data = computed(() => normalizeTiersScreen(props.raw, props.screens));
const totalRatingsLabel = computed(() =>
  pluralRu(data.value.total, 'оценка в пирамиде', 'оценки в пирамиде', 'оценок в пирамиде')
);
</script>
