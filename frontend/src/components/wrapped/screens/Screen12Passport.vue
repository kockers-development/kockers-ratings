<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="space-y-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[#FF4D8D] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest text-[#0B1536]">
          <Sparkles class="h-3.5 w-3.5 shrink-0" />
          <span>12 // KOCKERS PASSPORT '{{ yearShort }}</span>
        </span>
        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)]">
          Готово к публикации
        </span>
      </div>
      <h2 class="font-display text-3xl font-extrabold leading-tight text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl">
        Финальная карточка для шаринга
      </h2>
    </div>

    <div class="grid gap-6 lg:grid-cols-12 lg:items-start">
      <!-- Left: Controls & Export Actions -->
      <div class="card-poster space-y-5 rounded-[28px] p-5 sm:p-7 lg:col-span-5">
        <!-- Format Switcher (9:16 vs 4:5) -->
        <div class="space-y-2">
          <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
            Формат постера
          </span>
          <div class="grid grid-cols-2 gap-2.5">
            <button
              type="button"
              class="btn-street px-4 py-2.5 text-xs"
              :class="
                format === '9:16'
                  ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                  : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)]'
              "
              @click="format = '9:16'"
            >
              <Smartphone class="h-3.5 w-3.5 shrink-0" />
              <span>9:16 · Stories</span>
            </button>
            <button
              type="button"
              class="btn-street px-4 py-2.5 text-xs"
              :class="
                format === '4:5'
                  ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                  : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)]'
              "
              @click="format = '4:5'"
            >
              <Image class="h-3.5 w-3.5 shrink-0" />
              <span>4:5 · Пост</span>
            </button>
          </div>
        </div>

        <!-- 3 Color Themes -->
        <div class="space-y-2">
          <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
            Цветовая тема
          </span>
          <div class="grid gap-2 sm:grid-cols-3 lg:grid-cols-1">
            <button
              v-for="th in themeList"
              :key="th.key"
              type="button"
              class="flex cursor-pointer items-center justify-between gap-3 rounded-full border-2 border-[var(--kr-outline)] px-4 py-2.5 text-left font-mono text-xs font-bold transition-all"
              :class="
                themeKey === th.key
                  ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[3px_3px_0px_var(--kr-shadow)]'
                  : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
              "
              @click="themeKey = th.key"
            >
              <span class="flex items-center gap-2.5">
                <span
                  class="h-4 w-4 shrink-0 rounded-full border-2 border-[var(--kr-outline)]"
                  :style="{ backgroundColor: th.bgTop }"
                />
                <span>{{ th.label }}</span>
              </span>
              <Check v-if="themeKey === th.key" class="h-4 w-4 shrink-0" />
            </button>
          </div>
        </div>

        <!-- Toggle: Show Main Letdown -->
        <label class="flex cursor-pointer items-center justify-between gap-3 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-3">
          <span class="min-w-0 text-xs font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
            Показывать Главный облом года
          </span>
          <input
            v-model="showLetdown"
            type="checkbox"
            class="checkbox-street shrink-0"
          />
        </label>

        <!-- Action Buttons: Download PNG & Copy Text -->
        <div class="space-y-3 pt-1">
          <button
            type="button"
            :disabled="exporting"
            class="btn-street w-full bg-[#32E05B] px-5 py-3.5 text-sm text-[#0B1536] hover:bg-[#22CC4B]"
            @click="handleDownloadPng"
          >
            <Download class="h-4 w-4 shrink-0" />
            <span>
              {{
                exporting
                  ? 'Рендерим PNG…'
                  : `Скачать PNG (${format === '9:16' ? '1080×1920' : '1080×1350'})`
              }}
            </span>
          </button>

          <button
            type="button"
            class="btn-street w-full bg-[var(--kr-surface)] px-5 py-3 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
            @click="handleCopyText"
          >
            <Copy class="h-4 w-4 shrink-0" />
            <span>{{ copied ? 'Текст скопирован' : 'Копировать текст итогов' }}</span>
          </button>
        </div>
      </div>

      <!-- Right: Live Poster Preview (9:16 or 4:5) -->
      <div class="flex min-w-0 justify-center lg:col-span-7">
        <div
          class="relative w-full overflow-hidden rounded-[28px] border-2 p-5 transition-all duration-300 sm:p-6"
          :class="format === '9:16' ? 'max-w-[380px] aspect-[9/16]' : 'max-w-[440px] aspect-[4/5]'"
          :style="{
            background: `linear-gradient(165deg, ${activeTheme.bgTop} 0%, ${activeTheme.bgBottom} 100%)`,
            borderColor: activeTheme.border,
            boxShadow: `8px 8px 0px ${activeTheme.shadow}`,
            color: activeTheme.ink,
          }"
        >
          <!-- Subtle Halftone Pattern -->
          <div
            class="pointer-events-none absolute inset-0 opacity-15"
            style="background-image: radial-gradient(currentColor 1.2px, transparent 1.2px); background-size: 12px 12px"
            aria-hidden="true"
          />

          <div class="relative z-10 flex h-full flex-col justify-between gap-3">
            <!-- Poster Top Bar -->
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span
                class="rounded-full border-2 px-3 py-0.5 font-mono text-[10px] font-extrabold uppercase tracking-wider"
                :style="{
                  backgroundColor: activeTheme.accent,
                  color: activeTheme.accentInk,
                  borderColor: activeTheme.border,
                }"
              >
                KOCKERS PASSPORT '{{ yearShort }}
              </span>
              <span
                class="font-mono text-[9px] font-bold uppercase tracking-widest"
                :style="{ color: activeTheme.muted }"
              >
                NO ALGO
              </span>
            </div>

            <!-- User & Archetype Card -->
            <div
              class="flex items-center gap-3 rounded-[22px] border-2 p-3"
              :style="{
                backgroundColor: activeTheme.cardBg,
                borderColor: activeTheme.border,
                boxShadow: `4px 4px 0px ${activeTheme.shadow}`,
              }"
            >
              <img
                :src="passport.avatarUrl"
                :alt="passport.username"
                class="h-12 w-12 shrink-0 rounded-full border-2 object-cover"
                :style="{ borderColor: activeTheme.border }"
              />
              <div class="min-w-0 flex-1">
                <p class="truncate font-display text-lg font-extrabold leading-tight">
                  @{{ passport.username }}
                </p>
                <span
                  class="mt-1 inline-block max-w-full truncate rounded-full border px-2.5 py-0.5 font-mono text-[9px] font-extrabold uppercase text-[#0B1536]"
                  :style="{
                    backgroundColor: activeTheme.secondary,
                    borderColor: activeTheme.border,
                  }"
                >
                  {{ passport.archetype.title }}
                </span>
              </div>
            </div>

            <!-- 4 Mini Stats -->
            <div class="grid grid-cols-4 gap-2">
              <div
                v-for="st in miniStats"
                :key="st.label"
                class="min-w-0 rounded-[20px] border-2 px-2 py-2 text-center"
                :style="{
                  backgroundColor: activeTheme.cardSoft,
                  borderColor: activeTheme.border,
                }"
              >
                <p
                  class="truncate font-mono text-[8px] font-bold uppercase"
                  :style="{ color: activeTheme.muted }"
                >
                  {{ st.label }}
                </p>
                <p class="mt-0.5 truncate font-display text-sm font-extrabold sm:text-base">
                  {{ st.val }}
                </p>
              </div>
            </div>

            <!-- Best Item Hero -->
            <div
              class="flex min-w-0 items-center gap-3 rounded-[22px] border-2 p-3"
              :style="{
                backgroundColor: activeTheme.cardBg,
                borderColor: activeTheme.border,
                boxShadow: `4px 4px 0px ${activeTheme.shadow}`,
              }"
            >
              <WrappedItemThumb
                :src="passport.bestItem?.coverUrl || ''"
                :title="passport.bestItem?.title || 'Лучший объект'"
                class="h-20 w-14"
              />
              <div class="min-w-0 flex-1 space-y-1">
                <p
                  class="font-mono text-[9px] font-extrabold uppercase"
                  :style="{ color: activeTheme.accent }"
                >
                  Топ-объект года
                </p>
                <p class="line-clamp-2 font-display text-base font-extrabold leading-snug [overflow-wrap:anywhere]">
                  {{ passport.bestItem?.title || 'Пока без лидера' }}
                </p>
                <span
                  v-if="passport.bestItem?.score !== null && passport.bestItem?.score !== undefined"
                  class="inline-block rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-extrabold"
                  :style="{
                    backgroundColor: activeTheme.accent,
                    color: activeTheme.accentInk,
                    borderColor: activeTheme.border,
                  }"
                >
                  {{ formatScore2(passport.bestItem.score) }} · {{ passport.bestItem.rankMeta.label }}
                </span>
              </div>
            </div>

            <!-- Optional Letdown Block -->
            <div
              v-if="showLetdown && passport.letdownItem"
              class="flex min-w-0 items-center justify-between gap-3 rounded-[20px] border-2 px-3.5 py-2.5"
              :style="{
                backgroundColor: activeTheme.cardSoft,
                borderColor: activeTheme.border,
              }"
            >
              <div class="min-w-0">
                <p
                  class="font-mono text-[8px] font-extrabold uppercase"
                  :style="{ color: activeTheme.secondary }"
                >
                  Главный облом года
                </p>
                <p class="truncate font-display text-sm font-extrabold">
                  {{ passport.letdownItem.title }}
                </p>
              </div>
              <span class="shrink-0 font-mono text-xs font-extrabold tabular-nums">
                {{ formatScore2(passport.letdownItem.score) }}
              </span>
            </div>

            <!-- Compact 7-Axes DNA (only visible nicely in 9:16 or when compact) -->
            <div
              v-if="format === '9:16' || !showLetdown"
              class="space-y-1 rounded-[20px] border-2 p-3"
              :style="{
                backgroundColor: activeTheme.cardBg,
                borderColor: activeTheme.border,
              }"
            >
              <p
                class="font-mono text-[8px] font-bold uppercase tracking-wider"
                :style="{ color: activeTheme.muted }"
              >
                ДНК 7 критериев
              </p>
              <div
                v-for="(ax, idx) in radarAxes.slice(0, format === '9:16' ? 7 : 4)"
                :key="ax.key"
                class="flex items-center gap-2"
              >
                <span class="w-20 truncate font-mono text-[8px] font-bold uppercase">
                  {{ ax.label }}
                </span>
                <div
                  class="h-2 flex-1 overflow-hidden rounded-full border"
                  :style="{
                    backgroundColor: activeTheme.cardSoft,
                    borderColor: activeTheme.border,
                  }"
                >
                  <div
                    class="h-full rounded-full"
                    :style="{
                      width: `${Math.max(8, ax.userPct)}%`,
                      backgroundColor: idx % 2 === 0 ? activeTheme.accent : activeTheme.secondary,
                    }"
                  />
                </div>
                <span class="w-7 text-right font-mono text-[8px] font-bold tabular-nums">
                  {{ ax.userPct }}%
                </span>
              </div>
            </div>

            <!-- Footer Colophon -->
            <div
              class="flex items-center justify-between pt-1 font-mono text-[9px] font-bold uppercase tracking-wider"
              :style="{ color: activeTheme.muted }"
            >
              <span>KOCKERS.RATINGS // {{ passport.year }}</span>
              <span>{{ passport.topCategory }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import { Check, Copy, Download, Image, Smartphone, Sparkles } from 'lucide-vue-next';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import {
  exportPassportToPng,
  formatScore2,
  normalizeHallOfFameScreen,
  normalizeHallOfShameScreen,
  normalizePassportScreen,
  normalizeRadarScreen,
  normalizeScaleScreen,
  normalizeTiersScreen,
  normalizeVibeScreen,
  PASSPORT_THEMES,
  pluralRu,
} from '../wrappedHelpers';
import WrappedItemThumb from '../WrappedItemThumb.vue';

const props = defineProps({
  raw: { type: Object, default: () => ({}) },
  screens: { type: Object, default: () => ({}) },
  year: { type: Number, default: 2027 },
});

const format = ref('9:16');
const themeKey = ref('blue_neon');
const showLetdown = ref(true);
const exporting = ref(false);
const copied = ref(false);

const themeList = Object.values(PASSPORT_THEMES);
const activeTheme = computed(() => PASSPORT_THEMES[themeKey.value] || PASSPORT_THEMES.blue_neon);
const yearShort = computed(() => String(props.year || 2027).slice(-2));

const radarData = computed(() => normalizeRadarScreen(props.screens?.screen_4_radar || {}));
const radarAxes = computed(() => radarData.value.axes);

const passport = computed(() =>
  normalizePassportScreen(props.raw, {
    year: props.year,
    user: authStore.user.value,
    scale: normalizeScaleScreen(props.screens?.screen_1_scale || {}),
    vibe: normalizeVibeScreen(props.screens?.screen_2_vibe || {}),
    tiers: normalizeTiersScreen(props.screens?.screen_5_tiers || {}),
    hof: normalizeHallOfFameScreen(props.screens?.screen_8_hall_of_fame || {}),
    hos: normalizeHallOfShameScreen(props.screens?.screen_9_hall_of_shame || {}),
  })
);

const miniStats = computed(() => [
  { label: 'Оценок', val: String(passport.value.totalRatings || 0) },
  { label: 'Средн.', val: formatScore2(passport.value.avgScore) },
  { label: 'Топ-%', val: `${Math.round(passport.value.percentile || 0)}%` },
  { label: 'Стрик', val: `${passport.value.longestStreak || 0}д` },
]);

async function handleDownloadPng() {
  if (exporting.value) return;
  exporting.value = true;
  try {
    const ok = await exportPassportToPng({
      passport: passport.value,
      format: format.value,
      themeKey: themeKey.value,
      showLetdown: showLetdown.value,
      radarAxes: radarAxes.value,
    });
    if (ok) {
      toast.success(`Постер сохранён в PNG (${format.value})`);
    } else {
      toast.error('Не удалось сохранить картинку — попробуй ещё раз');
    }
  } finally {
    exporting.value = false;
  }
}

async function handleCopyText() {
  const p = passport.value;
  const lines = [
    `Kockers Yearly Wrapped '${yearShort.value} — @${p.username}`,
    `Архетип: ${p.archetype.title}`,
    `Итоги: ${pluralRu(p.totalRatings, 'оценка', 'оценки', 'оценок')}, средний балл ${formatScore2(p.avgScore)}, топ-категория — ${p.topCategory}`,
    p.bestItem ? `Лучший объект года: ${p.bestItem.title} (${formatScore2(p.bestItem.score)})` : '',
    showLetdown.value && p.letdownItem
      ? `Главный облом года: ${p.letdownItem.title} (${formatScore2(p.letdownItem.score)})`
      : '',
  ].filter(Boolean);

  const summary = p.shareText || lines.join('\n');
  try {
    await navigator.clipboard.writeText(summary);
    copied.value = true;
    toast.success('Текст итогов скопирован в буфер');
    setTimeout(() => {
      copied.value = false;
    }, 2400);
  } catch {
    toast.error('Не удалось скопировать текст — проверь доступ к буферу');
  }
}
</script>
