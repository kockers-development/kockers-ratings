<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="space-y-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[#1646CE] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest text-white">
          <Radio class="h-3.5 w-3.5 shrink-0" />
          <span>10 // COMMUNITY PULSE</span>
        </span>
        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)]">
          Голос всей площадки
        </span>
      </div>
      <h2 class="font-display text-3xl font-extrabold leading-tight text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl">
        Чем жило комьюнити
      </h2>
    </div>

    <div class="grid gap-6 lg:grid-cols-12">
      <!-- Category Battle TOP-5 -->
      <div class="card-poster rounded-[28px] p-5 sm:p-7 lg:col-span-7">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
              Топ-5 категорий года
            </span>
            <h3 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
              Битва категорий
            </h3>
          </div>
          <Swords class="h-5 w-5 text-[#FF4D8D]" />
        </div>

        <div v-if="data.categoryBattle.length" class="mt-5 space-y-3.5">
          <div
            v-for="(cat, idx) in data.categoryBattle"
            :key="cat.id"
            class="rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3.5"
          >
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="flex min-w-0 items-center gap-2">
                <span
                  class="flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-[var(--kr-outline)] font-mono text-xs font-extrabold text-[#0B1536]"
                  :style="{ backgroundColor: cat.color }"
                >
                  {{ idx + 1 }}
                </span>
                <span class="truncate font-display text-base font-extrabold text-[var(--tier-ink)]">
                  {{ cat.name }}
                </span>
              </div>

              <div class="flex shrink-0 items-center gap-2 font-mono text-xs font-bold tabular-nums">
                <span class="text-[var(--tier-muted)]">
                  {{ Math.round(cat.percent) }}% ({{ cat.count }})
                </span>
                <span
                  v-if="cat.avgScore !== null"
                  class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-0.5 text-[var(--tier-ink)]"
                >
                  Средн. {{ formatScore2(cat.avgScore) }}
                </span>
              </div>
            </div>

            <div class="mt-2.5 h-3 w-full overflow-hidden rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)]">
              <div
                class="h-full rounded-full transition-all duration-700"
                :style="{
                  width: `${Math.max(5, Math.min(100, cat.percent))}%`,
                  backgroundColor: cat.color,
                }"
              />
            </div>
          </div>
        </div>

        <div
          v-else-if="data.platformStats.totalRatings > 0 || data.topCommunityItem"
          class="mt-5 space-y-4"
        >
          <div class="grid grid-cols-2 gap-3">
            <div class="rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-4">
              <p class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                Оценок на площадке
              </p>
              <p class="mt-1 font-display text-3xl font-extrabold tabular-nums text-[var(--tier-ink)]">
                {{ data.platformStats.totalRatings }}
              </p>
            </div>
            <div class="rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-4">
              <p class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                Активных критиков
              </p>
              <p class="mt-1 font-display text-3xl font-extrabold tabular-nums text-[var(--tier-ink)]">
                {{ data.platformStats.activeCritics }}
              </p>
            </div>
            <div class="rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-4">
              <p class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                Объектов в каталоге
              </p>
              <p class="mt-1 font-display text-3xl font-extrabold tabular-nums text-[var(--tier-ink)]">
                {{ data.platformStats.totalItems }}
              </p>
            </div>
            <div class="rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] p-4">
              <p class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                Средний балл за год
              </p>
              <p class="mt-1 font-display text-3xl font-extrabold tabular-nums text-[var(--tier-ink)]">
                {{ formatScore2(data.platformStats.avgScore) }}
              </p>
            </div>
          </div>

          <router-link
            v-if="data.topCommunityItem"
            :to="data.topCommunityItem.route"
            class="group flex min-w-0 items-center gap-4 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] p-3.5 transition-transform hover:-translate-y-0.5"
          >
            <WrappedItemThumb
              :src="data.topCommunityItem.coverUrl"
              :title="data.topCommunityItem.title"
              class="h-20 w-14"
            />
            <div class="min-w-0 flex-1">
              <span class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                Лидер комьюнити
              </span>
              <p class="line-clamp-2 font-display text-lg font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere] group-hover:underline">
                {{ data.topCommunityItem.title }}
              </p>
              <span class="font-mono text-xs font-extrabold tabular-nums text-[var(--tier-ink)]">
                {{ formatScore2(data.topCommunityItem.communityScore ?? data.topCommunityItem.score) }}
              </span>
            </div>
            <ArrowUpRight class="h-5 w-5 shrink-0 text-[var(--tier-ink)]" />
          </router-link>
        </div>

        <p
          v-else
          class="mt-5 rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] p-6 text-center text-sm font-medium text-[var(--tier-muted)]"
        >
          Статистика категорий комьюнити появится после накопления оценок.
        </p>
      </div>

      <!-- Right Column: Most Controversial + Dirt King '27 -->
      <div class="flex min-w-0 flex-col gap-5 lg:col-span-5">
        <!-- Most Controversial -->
        <div class="card-poster flex-1 rounded-[28px] bg-[#FFE2EC] p-5 text-[#0B1536] sm:p-6">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <span class="inline-flex items-center gap-1.5 rounded-full border-2 border-[#0B1536] bg-[#FF4D8D] px-3 py-0.5 font-mono text-[10px] font-extrabold uppercase text-[#0B1536]">
              <Zap class="h-3.5 w-3.5 shrink-0" />
              <span>Главный спор года</span>
            </span>
            <span
              v-if="data.controversial"
              class="rounded-full border border-[#0B1536] bg-white px-2.5 py-0.5 font-mono text-[11px] font-extrabold tabular-nums"
            >
              Разброс Δ {{ data.controversial.spread.toFixed(2) }}
            </span>
          </div>

          <template v-if="data.controversial">
            <router-link
              :to="data.controversial.route"
              class="group mt-4 flex min-w-0 items-center gap-4 rounded-[22px] border-2 border-[#0B1536] bg-white p-3.5 shadow-[4px_4px_0px_#0B1536] transition-transform hover:-translate-y-0.5"
            >
              <WrappedItemThumb
                :src="data.controversial.coverUrl"
                :title="data.controversial.title"
                class="h-24 w-16"
              />
              <div class="min-w-0 flex-1 space-y-1.5">
                <h4 class="line-clamp-2 font-display text-lg font-extrabold leading-snug text-[#0B1536] [overflow-wrap:anywhere] group-hover:underline">
                  {{ data.controversial.title }}
                </h4>
                <p class="font-mono text-xs font-bold text-[#33457A]">
                  Средн. {{ formatScore2(data.controversial.communityScore ?? data.controversial.score) }}
                  <span v-if="data.controversial.minScore !== null && data.controversial.maxScore !== null">
                    · от {{ formatScore2(data.controversial.minScore) }} до {{ formatScore2(data.controversial.maxScore) }}
                  </span>
                </p>
              </div>
              <ArrowUpRight class="h-5 w-5 shrink-0 text-[#0B1536]" />
            </router-link>
          </template>
          <p
            v-else
            class="mt-4 rounded-[20px] border-2 border-dashed border-[#0B1536]/30 bg-white/70 p-4 text-xs font-medium text-[#5C1933]"
          >
            Для главного спора нужно больше противоречивых оценок на одном объекте.
          </p>
        </div>

        <!-- Dirt King '27 -->
        <div class="card-tier card-tier-dirt flex-1 rounded-[28px] p-5 sm:p-6">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <span class="inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[#36281B] px-3 py-0.5 font-mono text-[10px] font-extrabold uppercase text-[#F2D8BE]">
              <Skull class="h-3.5 w-3.5 shrink-0" />
              <span>Народный антирейтинг · Dirt King '27</span>
            </span>
          </div>

          <template v-if="data.dirtKing">
            <router-link
              :to="data.dirtKing.route"
              class="group mt-4 flex min-w-0 items-center gap-4 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-3.5 text-[var(--tier-ink)] shadow-[4px_4px_0px_var(--kr-shadow)] transition-transform hover:-translate-y-0.5"
            >
              <WrappedItemThumb
                :src="data.dirtKing.coverUrl"
                :title="data.dirtKing.title"
                class="h-24 w-16"
              />
              <div class="min-w-0 flex-1 space-y-1.5">
                <h4 class="line-clamp-2 font-display text-lg font-extrabold leading-snug [overflow-wrap:anywhere] group-hover:underline">
                  {{ data.dirtKing.title }}
                </h4>
                <div class="flex flex-wrap items-center gap-2">
                  <span class="rounded-full border border-[var(--kr-outline)] bg-[#36281B] px-2.5 py-0.5 font-mono text-xs font-extrabold tabular-nums text-[#F2D8BE]">
                    {{ formatScore2(data.dirtKing.communityScore ?? data.dirtKing.score) }}
                  </span>
                  <span class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                    {{ pluralRu(data.dirtKing.ratingsCount, 'голос', 'голоса', 'голосов') }}
                  </span>
                </div>
              </div>
              <ArrowUpRight class="h-5 w-5 shrink-0 text-[var(--tier-ink)]" />
            </router-link>
          </template>
          <p
            v-else
            class="mt-4 rounded-[20px] border-2 border-dashed border-current/30 bg-black/10 p-4 text-xs font-medium opacity-80"
          >
            Антилидер комьюнити появится, когда появятся оценки в нижней лиге.
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { ArrowUpRight, Radio, Skull, Swords, Zap } from 'lucide-vue-next';
import { formatScore2, normalizeCommunityScreen, pluralRu } from '../wrappedHelpers';
import WrappedItemThumb from '../WrappedItemThumb.vue';

const props = defineProps({
  raw: { type: Object, default: () => ({}) },
});

const data = computed(() => normalizeCommunityScreen(props.raw));
</script>
