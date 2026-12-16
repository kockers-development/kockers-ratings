<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="space-y-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[#FACC15] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest text-[#0B1536]">
          <Trophy class="h-3.5 w-3.5 shrink-0" />
          <span>08 // HALL OF FAME</span>
        </span>
        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)]">
          Клик по карточке — твой вердикт
        </span>
      </div>
      <h2 class="font-display text-3xl font-extrabold leading-tight text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl">
        Личный Зал славы
      </h2>
    </div>

    <!-- Podium TOP-5 with Interactive 3D Flip -->
    <div v-if="data.topItems.length" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
      <div
        v-for="(item, idx) in data.topItems"
        :key="item.id || idx"
        class="h-[320px] min-w-0 cursor-pointer select-none"
        style="perspective: 1200px"
        role="button"
        tabindex="0"
        :aria-pressed="Boolean(flipped[cardKey(item, idx)])"
        :aria-label="`Перевернуть карточку ${item.title}`"
        @click="toggleFlip(cardKey(item, idx))"
        @keydown.enter.prevent="toggleFlip(cardKey(item, idx))"
        @keydown.space.prevent="toggleFlip(cardKey(item, idx))"
      >
        <div
          class="relative h-full w-full transition-transform duration-500 ease-out"
          :style="{
            transformStyle: 'preserve-3d',
            transform: flipped[cardKey(item, idx)] ? 'rotateY(180deg)' : 'rotateY(0deg)',
          }"
        >
          <!-- Front Face -->
          <div
            class="card-tier absolute inset-0 flex flex-col overflow-hidden rounded-[26px] p-4"
            :class="`card-tier-${item.rankMeta.key}`"
            style="backface-visibility: hidden; -webkit-backface-visibility: hidden"
          >
            <div class="flex items-center justify-between gap-2">
              <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[#32E05B] px-2.5 py-0.5 font-mono text-xs font-extrabold text-[#0B1536]">
                #{{ idx + 1 }}
              </span>
              <span class="rounded-full border border-current/30 bg-black/15 px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase">
                <RotateCw class="mr-1 inline h-3 w-3" />Вердикт
              </span>
            </div>

            <div class="mt-3 flex flex-1 flex-col items-center justify-center gap-3 overflow-hidden text-center">
              <WrappedItemThumb
                :src="item.coverUrl"
                :title="item.title"
                class="h-36 w-24 shadow-[3px_3px_0px_var(--kr-shadow)]"
              />
              <h3 class="line-clamp-2 w-full font-display text-base font-extrabold leading-snug [overflow-wrap:anywhere]">
                {{ item.title }}
              </h3>
            </div>

            <div class="mt-2 flex items-center justify-between gap-2 pt-2">
              <span class="truncate font-mono text-[10px] font-bold uppercase opacity-80">
                {{ item.categoryName }}
              </span>
              <span
                class="shrink-0 rounded-full border-2 border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-xs font-extrabold tabular-nums"
                :style="{ backgroundColor: item.rankMeta.bg, color: item.rankMeta.text }"
              >
                {{ formatScore2(item.score) }}
              </span>
            </div>
          </div>

          <!-- Back Face (Personal Mini-Verdict) -->
          <div
            class="card-poster absolute inset-0 flex flex-col justify-between rounded-[26px] bg-[var(--kr-surface)] p-4 text-[var(--tier-ink)]"
            style="backface-visibility: hidden; -webkit-backface-visibility: hidden; transform: rotateY(180deg)"
          >
            <div class="min-h-0 flex-1 space-y-2.5 overflow-y-auto pr-1">
              <div class="flex items-center justify-between gap-2">
                <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase">
                  Твой вердикт · #{{ idx + 1 }}
                </span>
                <span class="font-mono text-xs font-extrabold tabular-nums">
                  {{ formatScore2(item.score) }}
                </span>
              </div>

              <h4 class="font-display text-base font-extrabold leading-snug [overflow-wrap:anywhere]">
                {{ item.title }}
              </h4>

              <p class="rounded-[20px] border border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] p-3 text-xs font-medium leading-relaxed text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                {{ verdictPreview(item) }}
              </p>
            </div>

            <div class="mt-3 flex items-center justify-between gap-2 border-t-2 border-dashed border-[var(--kr-outline)]/25 pt-2.5">
              <span class="font-mono text-[10px] font-bold text-[var(--tier-muted)]">
                {{ item.ratedAt ? formatDateRu(item.ratedAt, false) : 'Обложка' }}
              </span>
              <router-link
                :to="item.route"
                class="btn-street bg-[var(--tier-accent)] px-3 py-1 font-mono text-[10px] text-[var(--tier-contrast-ink)]"
                @click.stop
              >
                <span>Открыть</span>
                <ArrowUpRight class="h-3 w-3 shrink-0" />
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div
      v-else
      class="card-poster bg-halftone rounded-[26px] p-8 text-center text-sm font-medium text-[var(--tier-muted)]"
    >
      ТОП-5 лучших объектов года соберётся после первых оценок.
    </div>

    <!-- Best Object in Top-3 Categories -->
    <div v-if="data.topCategories.length" class="space-y-3">
      <div class="flex items-center gap-2">
        <Crown class="h-4 w-4 text-[#FACC15]" />
        <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
          Лучшие в топ-3 категориях
        </h3>
      </div>

      <div class="grid gap-4 md:grid-cols-3">
        <div
          v-for="(entry, cIdx) in data.topCategories"
          :key="entry.categoryName + cIdx"
          class="h-[168px] min-w-0 cursor-pointer select-none"
          style="perspective: 1000px"
          role="button"
          tabindex="0"
          @click="toggleFlip(`cat-${cIdx}`)"
          @keydown.enter.prevent="toggleFlip(`cat-${cIdx}`)"
          @keydown.space.prevent="toggleFlip(`cat-${cIdx}`)"
        >
          <div
            class="relative h-full w-full transition-transform duration-500 ease-out"
            :style="{
              transformStyle: 'preserve-3d',
              transform: flipped[`cat-${cIdx}`] ? 'rotateY(180deg)' : 'rotateY(0deg)',
            }"
          >
            <!-- Front -->
            <div
              class="card-poster absolute inset-0 flex items-center gap-3.5 rounded-[24px] p-4"
              style="backface-visibility: hidden; -webkit-backface-visibility: hidden"
            >
              <WrappedItemThumb
                :src="entry.item.coverUrl"
                :title="entry.item.title"
                class="h-24 w-16"
              />
              <div class="min-w-0 flex-1 space-y-1.5">
                <span class="inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)]">
                  {{ entry.categoryName }}
                </span>
                <p class="line-clamp-2 font-display text-base font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ entry.item.title }}
                </p>
                <span class="inline-block font-mono text-xs font-extrabold tabular-nums text-[var(--tier-muted)]">
                  {{ formatScore2(entry.item.score) }} · Клик — отзыв
                </span>
              </div>
            </div>

            <!-- Back -->
            <div
              class="card-poster absolute inset-0 flex flex-col justify-between rounded-[24px] bg-[var(--kr-surface-soft)] p-4"
              style="backface-visibility: hidden; -webkit-backface-visibility: hidden; transform: rotateY(180deg)"
            >
              <p class="line-clamp-3 text-xs font-medium leading-relaxed text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                {{ verdictPreview(entry.item) }}
              </p>
              <div class="flex items-center justify-between gap-2">
                <span class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                  {{ entry.categoryName }}
                </span>
                <router-link
                  :to="entry.item.route"
                  class="btn-street bg-[var(--tier-accent)] px-3 py-1 font-mono text-[10px] text-[var(--tier-contrast-ink)]"
                  @click.stop
                >
                  <span>К объекту</span>
                  <ArrowUpRight class="h-3 w-3 shrink-0" />
                </router-link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div
      v-else-if="data.mostLikedReview"
      class="card-poster rounded-[26px] p-5 sm:p-6"
    >
      <div class="flex flex-wrap items-center justify-between gap-2">
        <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[#FF4D8D] px-3 py-0.5 font-mono text-[10px] font-extrabold uppercase text-[#0B1536]">
          Самый залайканный отзыв
        </span>
        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-0.5 font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]">
          {{ data.mostLikedReview.likes_count }} ❤️ · {{ formatScore2(data.mostLikedReview.score) }}
        </span>
      </div>
      <h4 class="mt-3 font-display text-xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
        {{ data.mostLikedReview.item_title }}
      </h4>
      <p
        v-if="data.mostLikedReview.excerpt"
        class="mt-2 rounded-[20px] border border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)] p-3.5 text-sm font-medium leading-relaxed text-[var(--tier-muted)] [overflow-wrap:anywhere]"
      >
        {{ data.mostLikedReview.excerpt }}
      </p>
    </div>
  </div>
</template>

<script setup>
import { computed, reactive } from 'vue';
import { ArrowUpRight, Crown, RotateCw, Trophy } from 'lucide-vue-next';
import { markdownToPreviewText } from '@/utils/markdown';
import {
  formatDateRu,
  formatScore2,
  normalizeHallOfFameScreen,
} from '../wrappedHelpers';
import WrappedItemThumb from '../WrappedItemThumb.vue';

const props = defineProps({
  raw: { type: Object, default: () => ({}) },
});

const data = computed(() => normalizeHallOfFameScreen(props.raw));
const flipped = reactive({});

function cardKey(item, idx) {
  return `top-${item.id || idx}`;
}

function toggleFlip(key) {
  flipped[key] = !flipped[key];
}

function verdictPreview(item) {
  const clean = markdownToPreviewText(item.verdict || '');
  if (clean) return clean;
  return `Оценка ${formatScore2(item.score)} без текстового отзыва — короткий вердикт цифрами.`;
}
</script>
