<template>
  <section class="relative mx-auto flex min-h-[70vh] max-w-2xl items-center px-5 py-16 sm:px-8">
    <div
      class="relative w-full rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-7 shadow-[6px_6px_0px_var(--kr-shadow)] sm:p-10"
      role="alert"
    >
      <div class="flex items-start gap-4">
        <div
          class="flex h-12 w-12 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)]"
          :class="
            crashStore.isChunkUpdate
              ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
              : 'bg-[var(--kr-crimson)] text-[var(--kr-bg)]'
          "
        >
          <Sparkles v-if="crashStore.isChunkUpdate" class="h-5 w-5" />
          <AlertTriangle v-else class="h-5 w-5" />
        </div>

        <div class="min-w-0 flex-1">
          <span
            class="inline-flex items-center rounded-full border-2 border-[var(--kr-outline)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-wider"
            :class="
              crashStore.isChunkUpdate
                ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                : 'bg-[var(--kr-danger-bg)] text-[var(--tier-ink)]'
            "
          >
            {{ badgeText }}
          </span>

          <h1 class="mt-3 font-display text-2xl font-extrabold leading-tight text-[var(--tier-ink)] sm:text-3xl [overflow-wrap:anywhere]">
            {{ titleText }}
          </h1>

          <p class="mt-2.5 text-sm font-medium leading-relaxed text-[var(--tier-muted)] sm:text-base [overflow-wrap:anywhere]">
            {{ subtitleText }}
          </p>
        </div>
      </div>

      <div
        v-if="!crashStore.isChunkUpdate && crashStore.incidentId"
        class="mt-6 flex flex-wrap items-center justify-between gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-3"
      >
        <div class="min-w-0">
          <p class="font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
            {{ safeT('crash.codeLabel', 'Код инцидента') }}
          </p>
          <p class="mt-0.5 font-mono text-base font-bold text-[var(--tier-ink)]">
            #{{ crashStore.incidentId }}
          </p>
        </div>

        <button
          type="button"
          class="btn-street bg-[var(--kr-surface)] px-4 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
          @click="copyIncidentCode"
        >
          <Check v-if="copied" class="h-3.5 w-3.5 shrink-0" />
          <Copy v-else class="h-3.5 w-3.5 shrink-0" />
          <span>{{ copied ? safeT('crash.copied', 'Скопировано') : safeT('crash.copyCode', 'Скопировать код') }}</span>
        </button>
      </div>

      <div class="mt-7 flex flex-wrap items-center gap-3">
        <button
          v-if="crashStore.isChunkUpdate"
          type="button"
          class="btn-street bg-[var(--tier-accent)] px-6 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
          @click="reloadPage"
        >
          <RefreshCw class="h-4 w-4 shrink-0" />
          <span>{{ safeT('crash.reloadBtn', 'Обновить страницу') }}</span>
        </button>

        <button
          v-else
          type="button"
          class="btn-street bg-[var(--tier-accent)] px-6 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
          @click="$emit('retry')"
        >
          <RefreshCw class="h-4 w-4 shrink-0" />
          <span>{{ safeT('crash.retryBtn', 'Попробовать снова') }}</span>
        </button>

        <button
          type="button"
          class="btn-street bg-[var(--kr-surface)] px-6 py-3 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
          @click="$emit('go-home')"
        >
          <Home class="h-4 w-4 shrink-0" />
          <span>{{ safeT('crash.homeBtn', 'На главную') }}</span>
        </button>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, ref } from 'vue';
import { AlertTriangle, Check, Copy, Home, RefreshCw, Sparkles } from 'lucide-vue-next';
import { t } from '@/i18n';
import { crashStore } from '@/store/crashStore';

defineEmits(['retry', 'go-home']);

const copied = ref(false);

function safeT(key, fallback) {
  try {
    const value = t(key);
    return value && value !== key ? value : fallback;
  } catch {
    return fallback;
  }
}

const badgeText = computed(() =>
  crashStore.isChunkUpdate
    ? safeT('crash.updateBadge', 'Обновление сайта')
    : safeT('crash.badge', 'Сбой экрана')
);

const titleText = computed(() =>
  crashStore.isChunkUpdate
    ? safeT('crash.updateTitle', 'Вышла свежая версия сайта')
    : safeT('crash.title', 'Страница не загрузилась')
);

const subtitleText = computed(() => {
  if (crashStore.isChunkUpdate) {
    return safeT(
      'crash.updateSubtitle',
      'Во вкладке осталась старая версия сайта. Обнови страницу, чтобы продолжить.'
    );
  }
  if (crashStore.notified) {
    return safeT(
      'crash.subtitleNotified',
      'Команда уже получила отчёт и скоро разберётся. Твои данные и оценки в порядке.'
    );
  }
  return safeT(
    'crash.subtitleGeneric',
    'Не удалось открыть страницу. Твои данные и оценки в порядке — попробуй снова или вернись на главную.'
  );
});

async function copyIncidentCode() {
  if (!crashStore.incidentId || !navigator.clipboard?.writeText) return;
  try {
    await navigator.clipboard.writeText(`#${crashStore.incidentId}`);
    copied.value = true;
    setTimeout(() => {
      copied.value = false;
    }, 2000);
  } catch {
    copied.value = false;
  }
}

function reloadPage() {
  if (typeof window !== 'undefined') {
    window.location.reload();
  }
}
</script>
