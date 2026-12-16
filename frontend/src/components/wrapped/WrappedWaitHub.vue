<template>
  <section class="mx-auto max-w-3xl px-5 py-14 sm:px-8 sm:py-20">
    <div class="card-zine-deck poster-hero-bg relative overflow-hidden rounded-[28px] p-8 text-center text-white sm:p-12">
      <div class="poster-distress" aria-hidden="true" />
      <div class="poster-crop-mark left-4 top-4" aria-hidden="true" />
      <div class="poster-crop-mark right-4 top-4" aria-hidden="true" />
      <div class="poster-crop-mark bottom-4 left-4" aria-hidden="true" />
      <div class="poster-crop-mark bottom-4 right-4" aria-hidden="true" />

      <div class="relative z-10 mx-auto flex max-w-xl flex-col items-center gap-5">
        <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border-2 border-[#08112B] bg-[#32E05B] px-4 py-1 font-mono text-[11px] font-bold uppercase tracking-widest text-[#0B1536]">
          <CalendarClock class="h-3.5 w-3.5 shrink-0" />
          <span>{{ isRu ? 'ДЕКАБРЬ 2027' : 'DECEMBER 2027' }}</span>
        </span>

        <h1 class="font-display text-3xl font-extrabold leading-[1.06] tracking-tight text-white drop-shadow-[4px_4px_0px_#08112B] [overflow-wrap:anywhere] sm:text-5xl">
          {{ isRu ? 'Итоги года появятся в декабре 2027 года' : 'Yearly Recap arrives in December 2027' }}
        </h1>

        <p class="max-w-md text-sm font-medium leading-relaxed text-white/90 [overflow-wrap:anywhere] sm:text-base">
          {{
            isRu
              ? 'Продолжай оценивать объекты в каталоге — персональный отчёт с твоей статистикой откроется 1 декабря 2027 года.'
              : 'Keep rating items in the catalog — your personal annual report will unlock on December 1, 2027.'
          }}
        </p>

        <div class="pt-2">
          <router-link
            to="/"
            class="btn-street border-[#08112B] bg-[#32E05B] px-6 py-3.5 text-sm text-[#0B1536] shadow-[4px_4px_0px_#08112B] hover:bg-[#22CC4B]"
          >
            <ArrowLeft class="h-4 w-4 shrink-0" />
            <span>{{ isRu ? 'Вернуться на главную' : 'Back to Home' }}</span>
          </router-link>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue';
import { ArrowLeft, CalendarClock } from 'lucide-vue-next';
import { localeStore } from '@/i18n';

defineProps({
  targetYear: { type: Number, default: 2027 },
  unlockDate: { type: String, default: '2027-12-01T00:00:00' },
});

const isRu = computed(() => localeStore.locale.value === 'ru');
</script>
