<template>
  <div>
    <!-- Pre-release gate: before Dec 1, 2027 show concise notice only -->
    <WrappedWaitHub
      v-if="!wrappedOpen"
      :target-year="activeYear"
      :unlock-date="resolvedUnlockDate"
    />

    <!-- Initial Loading Skeleton -->
    <section
      v-else-if="loading"
      class="mx-auto max-w-7xl space-y-8 px-5 py-10 sm:px-8 sm:py-14 lg:px-10"
    >
      <div class="h-80 animate-pulse rounded-[28px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)]" />
      <div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-5">
        <div
          v-for="n in 5"
          :key="n"
          class="h-44 animate-pulse rounded-[24px] border-2 border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)]"
        />
      </div>
    </section>

    <!-- Error State -->
    <section
      v-else-if="errorMsg"
      class="mx-auto max-w-3xl px-5 py-14 sm:px-8"
    >
      <div class="card-poster bg-[var(--kr-danger-bg)] p-8 text-center sm:p-10">
        <AlertTriangle class="mx-auto h-10 w-10 text-[var(--kr-crimson)]" />
        <h1 class="mt-3 font-display text-2xl font-extrabold text-[var(--tier-ink)]">
          Не удалось загрузить Wrapped
        </h1>
        <p class="mt-2 text-sm font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
          {{ errorMsg }}
        </p>
        <button
          type="button"
          class="btn-street mt-5 bg-[var(--kr-surface)] px-6 py-2.5 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
          @click="loadWrapped"
        >
          <RotateCcw class="h-4 w-4 shrink-0" />
          <span>Повторить</span>
        </button>
      </div>
    </section>

    <!-- Unlocked Landing Card (when user closed an unlocked non-locked show) -->
    <section
      v-else-if="isUnlocked && !showOpen"
      class="mx-auto max-w-4xl px-5 py-12 sm:px-8"
    >
      <div class="card-zine-deck poster-hero-bg relative overflow-hidden rounded-[28px] p-8 text-center text-white sm:p-12">
        <div class="poster-distress" aria-hidden="true" />
        <div class="relative z-10 flex flex-col items-center gap-4">
          <span class="rounded-full border-2 border-[#08112B] bg-[#32E05B] px-4 py-1 font-mono text-xs font-extrabold uppercase tracking-widest text-[#0B1536]">
            KOCKERS YEARLY WRAPPED '{{ String(activeYear).slice(-2) }}
          </span>
          <h1 class="font-display text-4xl font-extrabold tracking-tight sm:text-5xl">
            Твой год за {{ activeYear }} готов
          </h1>
          <p class="max-w-lg text-sm font-medium text-white/90 sm:text-base">
            12 интерактивных экранов с твоей статистикой оценок, радаром вкусов и финальным паспортом для шаринга.
          </p>
          <div class="mt-2 flex flex-wrap justify-center gap-3">
            <button
              type="button"
              class="btn-street border-[#08112B] bg-[#32E05B] px-6 py-3.5 text-sm text-[#0B1536] hover:bg-[#22CC4B]"
              @click="openShow(0)"
            >
              <Play class="h-4 w-4 shrink-0 fill-current" />
              <span>Открыть шоу {{ activeYear }}</span>
            </button>
            <router-link
              to="/categories"
              class="btn-street border-[#08112B] bg-white px-5 py-3.5 text-sm text-[#0B1536] hover:bg-[#E6EEFF]"
            >
              В каталог
            </router-link>
          </div>
        </div>
      </div>
    </section>

    <!-- Wait Hub (Locked State) -->
    <WrappedWaitHub
      v-else
      :target-year="activeYear"
      :unlock-date="resolvedUnlockDate"
    />

    <!-- Fullscreen 12-Screen Presentation (active from Dec 1, 2027) -->
    <WrappedShowShell
      v-if="wrappedOpen && showOpen && wrappedData?.screens"
      :screens="wrappedData.screens"
      :year="wrappedData.year || activeYear"
      :is-preview="Boolean(wrappedData.is_preview)"
      :initial-index="startScreenIndex"
      @close="showOpen = false"
    />
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { AlertTriangle, Play, RotateCcw } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { isWrappedAvailable } from '@/utils/wrappedAvailability';
import WrappedShowShell from '@/components/wrapped/WrappedShowShell.vue';
import WrappedWaitHub from '@/components/wrapped/WrappedWaitHub.vue';

const route = useRoute();
const wrappedOpen = isWrappedAvailable();

const loading = ref(wrappedOpen);
const errorMsg = ref('');
const authRequired = ref(false);

const statusData = ref(null);
const wrappedData = ref(null);
const showOpen = ref(false);
const startScreenIndex = ref(0);

const requestedYear = computed(() => {
  const raw = route.params?.year ?? route.query?.year ?? 2027;
  const num = Number(raw);
  return Number.isFinite(num) && num >= 2020 ? Math.trunc(num) : 2027;
});

const activeYear = computed(
  () => Number(wrappedData.value?.year || statusData.value?.next_unlock_year || requestedYear.value || 2027)
);

const resolvedUnlockDate = computed(
  () =>
    wrappedData.value?.unlock_date ||
    statusData.value?.unlock_date ||
    `${activeYear.value}-12-01T00:00:00`
);

const isUnlocked = computed(() =>
  Boolean(wrappedData.value && wrappedData.value.locked === false && !wrappedData.value.is_preview)
);

function openShow(index = 0) {
  startScreenIndex.value = index;
  showOpen.value = true;
}

async function loadWrapped() {
  if (!wrappedOpen) {
    loading.value = false;
    showOpen.value = false;
    return;
  }

  loading.value = true;
  errorMsg.value = '';
  authRequired.value = false;

  const year = requestedYear.value;

  const [statusRes, wrappedRes] = await Promise.allSettled([
    api.get('/wrapped/status'),
    api.get(`/wrapped/${year}`),
  ]);

  if (statusRes.status === 'fulfilled') {
    statusData.value = statusRes.value.data;
  }

  if (wrappedRes.status === 'fulfilled') {
    const payload = wrappedRes.value.data;
    wrappedData.value = payload;
    if (payload && payload.locked === false && payload.screens) {
      openShow(0);
    } else {
      showOpen.value = false;
    }
    loading.value = false;
    return;
  }

  const err = wrappedRes.reason;
  const httpStatus = err?.response?.status;

  if (httpStatus === 401 || httpStatus === 403) {
    authRequired.value = true;
    showOpen.value = false;
    loading.value = false;
    return;
  }

  // If status succeeded, still show Wait Hub cleanly instead of breaking the whole screen
  if (statusRes.status === 'fulfilled') {
    wrappedData.value = { locked: true, year };
    showOpen.value = false;
    loading.value = false;
    return;
  }

  errorMsg.value = extractApiError(err, 'Сервер не ответил. Попробуй обновить страницу.');
  loading.value = false;
}

watch(
  () => [route.params?.year, route.query?.year],
  () => {
    if (wrappedOpen) loadWrapped();
  }
);

onMounted(() => {
  if (wrappedOpen) loadWrapped();
});
</script>
