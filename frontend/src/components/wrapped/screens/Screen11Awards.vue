<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="space-y-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[#32E05B] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest text-[#0B1536]">
          <Award class="h-3.5 w-3.5 shrink-0" />
          <span>11 // KOCKERS AWARDS '{{ yearShort }}</span>
        </span>
        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)]">
          Чемпионы года
        </span>
      </div>
      <h2 class="font-display text-3xl font-extrabold leading-tight text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl">
        Абсолютные чемпионы года
      </h2>
    </div>

    <!-- Hero: Object of the Year -->
    <div
      v-if="data.objectOfTheYear"
      class="card-tier card-tier-diamond relative overflow-visible rounded-[28px] p-6 sm:p-8"
    >
      <ChromeStar3D
        variant="diamond"
        size="lg"
        class="absolute -right-3 -top-5 z-20"
      />
      <div class="flex flex-col gap-6 sm:flex-row sm:items-center">
        <router-link :to="data.objectOfTheYear.route" class="shrink-0 self-start">
          <WrappedItemThumb
            :src="data.objectOfTheYear.coverUrl"
            :title="data.objectOfTheYear.title"
            class="h-44 w-32 shadow-[5px_5px_0px_var(--kr-shadow)]"
          />
        </router-link>

        <div class="min-w-0 flex-1 space-y-3">
          <div class="flex flex-wrap items-center gap-2">
            <span class="rounded-full border-2 border-[#0B1536] bg-[#32E05B] px-3.5 py-0.5 font-mono text-xs font-extrabold uppercase text-[#0B1536]">
              Объект года · #1
            </span>
            <span class="rounded-full border border-white/30 bg-white/10 px-3 py-0.5 font-mono text-xs font-bold uppercase text-white">
              {{ data.objectOfTheYear.categoryName }}
            </span>
          </div>

          <h3 class="font-display text-3xl font-extrabold leading-tight text-white [overflow-wrap:anywhere] sm:text-4xl">
            {{ data.objectOfTheYear.title }}
          </h3>

          <div class="flex flex-wrap items-center gap-3 pt-1">
            <div class="inline-flex items-center gap-2 rounded-full border-2 border-[#08112B] bg-white px-4 py-1.5 text-[#0B1536]">
              <img
                :src="data.objectOfTheYear.rankMeta.gif"
                :alt="data.objectOfTheYear.rankMeta.label"
                class="h-6 w-6 object-contain"
              />
              <span class="font-mono text-base font-extrabold tabular-nums">
                {{ formatScore2(data.objectOfTheYear.communityScore ?? data.objectOfTheYear.score) }}
              </span>
            </div>

            <span class="font-mono text-xs font-bold uppercase text-white/80">
              {{ pluralRu(data.objectOfTheYear.ratingsCount, 'оценка', 'оценки', 'оценок') }}
            </span>

            <router-link
              :to="data.objectOfTheYear.route"
              class="btn-street border-[#08112B] bg-[#FF4D8D] px-4 py-2 text-xs text-[#0B1536] hover:bg-[#FF337C]"
            >
              <span>Открыть карточку</span>
              <ArrowUpRight class="h-3.5 w-3.5 shrink-0" />
            </router-link>
          </div>
        </div>
      </div>
    </div>

    <!-- Horizontal Carousel: Category Champions -->
    <div class="space-y-3">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
          Чемпионы по категориям
        </h3>
        <div v-if="data.categoryChampions.length > 1" class="flex items-center gap-2">
          <button
            type="button"
            class="btn-street h-9 w-9 bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)]"
            aria-label="Прокрутить карусель влево"
            @click="scrollCarousel(-1)"
          >
            <ChevronLeft class="h-4 w-4" />
          </button>
          <button
            type="button"
            class="btn-street h-9 w-9 bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)]"
            aria-label="Прокрутить карусель вправо"
            @click="scrollCarousel(1)"
          >
            <ChevronRight class="h-4 w-4" />
          </button>
        </div>
      </div>

      <div
        v-if="data.categoryChampions.length"
        ref="carouselRef"
        data-no-slide-swipe="true"
        class="flex snap-x snap-mandatory gap-4 overflow-x-auto pb-3"
      >
        <router-link
          v-for="champ in data.categoryChampions"
          :key="champ.categoryName + champ.item.id"
          :to="champ.item.route"
          class="card-poster group flex w-[270px] shrink-0 snap-start items-center gap-3.5 rounded-[24px] p-4 sm:w-[300px]"
        >
          <WrappedItemThumb
            :src="champ.item.coverUrl"
            :title="champ.item.title"
            class="h-24 w-16"
          />
          <div class="min-w-0 flex-1 space-y-1.5">
            <span class="inline-block max-w-full truncate rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)]">
              {{ champ.categoryName }}
            </span>
            <p class="line-clamp-2 font-display text-base font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere] group-hover:underline">
              {{ champ.item.title }}
            </p>
            <div class="flex items-center gap-1.5 font-mono text-xs font-extrabold tabular-nums">
              <span
                class="rounded-full border border-[var(--kr-outline)] px-2 py-0.5"
                :style="{ backgroundColor: champ.item.rankMeta.bg, color: champ.item.rankMeta.text }"
              >
                {{ formatScore2(champ.item.communityScore ?? champ.item.score) }}
              </span>
            </div>
          </div>
        </router-link>
      </div>
      <div
        v-else-if="data.recentAchievements.length"
        data-no-slide-swipe="true"
        class="flex snap-x snap-mandatory gap-4 overflow-x-auto pb-3"
      >
        <div
          v-for="ach in data.recentAchievements"
          :key="ach.key || ach.title"
          class="card-poster flex w-[260px] shrink-0 snap-start flex-col justify-between gap-2 rounded-[24px] bg-[var(--tier-accent-soft)] p-4"
        >
          <span class="self-start rounded-full border border-[var(--kr-outline)] bg-[#32E05B] px-2.5 py-0.5 font-mono text-[10px] font-extrabold uppercase text-[#0B1536]">
            Достижение
          </span>
          <p class="font-display text-base font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
            {{ ach.title_ru || ach.title }}
          </p>
          <p
            v-if="ach.description_ru || ach.description"
            class="line-clamp-2 text-xs font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]"
          >
            {{ ach.description_ru || ach.description }}
          </p>
        </div>
      </div>

      <p
        v-else
        class="card-poster rounded-[24px] p-6 text-center text-sm font-medium text-[var(--tier-muted)]"
      >
        Чемпионы по категориям появятся после голосования сообщества.
      </p>
    </div>

    <!-- Legends of the Year Podium (TOP-3 by KXP) -->
    <div class="card-poster rounded-[28px] p-5 sm:p-6">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div>
          <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
            Рейтинг опыта KXP
          </span>
          <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
            Подиум «Легенды года»
          </h3>
        </div>
        <Crown class="h-5 w-5 text-[#FACC15]" />
      </div>

      <div v-if="data.legends.length" class="mt-5 grid gap-4 md:grid-cols-3 md:items-end">
        <router-link
          v-for="legend in podiumOrdered"
          :key="legend.id"
          :to="`/u/${encodeURIComponent(legend.username)}`"
          class="group flex min-w-0 flex-col items-center justify-between rounded-[24px] border-2 border-[var(--kr-outline)] p-5 text-center shadow-[4px_4px_0px_var(--kr-shadow)] transition-transform hover:-translate-y-1"
          :class="podiumStyle(legend.place)"
        >
          <span
            class="rounded-full border-2 border-[var(--kr-outline)] px-3 py-0.5 font-mono text-xs font-extrabold uppercase"
            :class="legend.place === 1 ? 'bg-[#32E05B] text-[#0B1536]' : 'bg-[var(--kr-surface)] text-[var(--tier-ink)]'"
          >
            #{{ legend.place }}
          </span>

          <img
            :src="legend.avatarUrl"
            :alt="legend.username"
            class="mt-3 h-16 w-16 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] object-cover shadow-[2px_2px_0px_var(--kr-shadow)]"
          />

          <p class="mt-3 max-w-full truncate font-display text-lg font-extrabold group-hover:underline">
            @{{ legend.username }}
          </p>

          <p class="mt-1 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-1 font-mono text-xs font-extrabold tabular-nums text-[var(--tier-ink)]">
            {{ legend.kxp }} KXP
          </p>
        </router-link>
      </div>
      <p
        v-else
        class="mt-4 rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] p-5 text-center text-sm font-medium text-[var(--tier-muted)]"
      >
        Топ-3 авторов по KXP за год ещё формируется.
      </p>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import {
  ArrowUpRight,
  Award,
  ChevronLeft,
  ChevronRight,
  Crown,
} from 'lucide-vue-next';
import { formatScore2, normalizeAwardsScreen, pluralRu } from '../wrappedHelpers';
import WrappedItemThumb from '../WrappedItemThumb.vue';
import ChromeStar3D from '@/components/fx/ChromeStar3D.vue';

const props = defineProps({
  raw: { type: Object, default: () => ({}) },
  screens: { type: Object, default: () => ({}) },
  year: { type: Number, default: 2027 },
});

const yearShort = computed(() => String(props.year || 2027).slice(-2));
const data = computed(() => normalizeAwardsScreen(props.raw, props.screens));
const carouselRef = ref(null);

const podiumOrdered = computed(() => {
  const list = data.value.legends;
  if (list.length < 3) return list;
  // Classic podium order on desktop: #2, #1, #3
  return [list[1], list[0], list[2]];
});

function podiumStyle(place) {
  if (place === 1) {
    return 'bg-[#FFFBE0] text-[#0B1536] md:order-2 md:min-h-[248px]';
  }
  if (place === 2) {
    return 'bg-[#DFE8F5] text-[#0B1536] md:order-1 md:min-h-[214px]';
  }
  return 'bg-[#F4DFCC] text-[#2A1508] md:order-3 md:min-h-[196px]';
}

function scrollCarousel(dir) {
  const el = carouselRef.value;
  if (!el) return;
  el.scrollBy({ left: dir * 310, behavior: 'smooth' });
}
</script>
