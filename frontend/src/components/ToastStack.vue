<template>
  <Teleport to="body">
    <div
      class="pointer-events-none fixed inset-x-4 bottom-5 z-50 ml-auto flex max-w-sm flex-col gap-3 sm:inset-x-auto sm:right-5 sm:w-full"
      aria-live="polite"
    >
      <TransitionGroup name="toast-pop">
        <div
          v-for="item in toastStore.items"
          :key="item.id"
          class="pointer-events-auto flex items-start gap-3 rounded-[24px] border-2 border-[var(--kr-outline)] p-3.5 shadow-[4px_4px_0px_var(--kr-shadow)] transition-transform"
          :class="toastSurface(item.type)"
        >
          <div
            class="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)]"
            :class="toastBadge(item.type)"
          >
            <CheckCircle2 v-if="item.type === 'success'" class="h-4 w-4 text-[var(--kr-ink)]" />
            <AlertTriangle v-else-if="item.type === 'error'" class="h-4 w-4 text-[var(--kr-bg)]" />
            <Sparkles v-else class="h-4 w-4 text-[var(--tier-contrast-ink)]" />
          </div>

          <div class="min-w-0 flex-1">
            <p class="font-mono text-[11px] font-bold uppercase tracking-wider text-current [overflow-wrap:anywhere]">
              {{ item.title }}
            </p>
            <p class="mt-0.5 text-sm font-medium leading-snug text-current [overflow-wrap:anywhere]">
              {{ item.message }}
            </p>
          </div>

          <button
            type="button"
            class="shrink-0 rounded-full border border-transparent p-1 text-current transition-colors hover:border-current hover:bg-[var(--kr-surface)]/50"
            :aria-label="t('toast.dismiss')"
            @click="dismissToast(item.id)"
          >
            <X class="h-4 w-4" />
          </button>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<script setup>
import { AlertTriangle, CheckCircle2, Sparkles, X } from 'lucide-vue-next';
import { dismissToast, toastStore } from '@/store/toastStore';
import { t } from '@/i18n';

function toastSurface(type) {
  if (type === 'success') {
    return 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] -rotate-1';
  }
  if (type === 'error') {
    return 'bg-[var(--kr-danger-bg)] text-[var(--kr-ink)] rotate-1';
  }
  return 'bg-[var(--kr-surface-soft)] text-[var(--kr-ink)] -rotate-1';
}

function toastBadge(type) {
  if (type === 'success') return 'bg-[var(--kr-surface)]';
  if (type === 'error') return 'bg-[var(--kr-crimson)]';
  return 'bg-[var(--tier-accent)]';
}
</script>
