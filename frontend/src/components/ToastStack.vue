<template>
  <Teleport to="body">
    <div
      class="pointer-events-none fixed bottom-5 inset-x-4 z-50 ml-auto flex max-w-sm flex-col gap-3 sm:inset-x-auto sm:right-5 sm:w-full"
      aria-live="polite"
    >
      <TransitionGroup name="toast-pop">
        <div
          v-for="item in toastStore.items"
          :key="item.id"
          class="pointer-events-auto flex items-start gap-3 rounded-[24px] border-2 border-[#240A07] p-3.5 shadow-[4px_4px_0px_#240A07] transition-transform"
          :class="toastSurface(item.type)"
        >
          <div
            class="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full border-2 border-[#240A07]"
            :class="toastBadge(item.type)"
          >
            <CheckCircle2 v-if="item.type === 'success'" class="h-4 w-4 text-[#240A07]" />
            <AlertTriangle v-else-if="item.type === 'error'" class="h-4 w-4 text-[#FFFBFB]" />
            <Sparkles v-else class="h-4 w-4 text-[#240A07]" />
          </div>

          <div class="min-w-0 flex-1">
            <p class="font-mono text-[11px] font-bold uppercase tracking-wider text-[#240A07] [overflow-wrap:anywhere]">
              {{ item.title }}
            </p>
            <p class="mt-0.5 text-sm font-medium leading-snug text-[#240A07] [overflow-wrap:anywhere]">
              {{ item.message }}
            </p>
          </div>

          <button
            type="button"
            class="shrink-0 rounded-full border border-transparent p-1 text-[#240A07] transition-colors hover:border-[#240A07] hover:bg-[#FFFBFB]/60"
            aria-label="Dismiss notification"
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

function toastSurface(type) {
  if (type === 'success') return 'bg-[#A3D842] -rotate-1';
  if (type === 'error') return 'bg-[#FBE2DF] rotate-1';
  return 'bg-[#FAF3EE] -rotate-1';
}

function toastBadge(type) {
  if (type === 'success') return 'bg-[#FFFBFB]';
  if (type === 'error') return 'bg-[#A8362C]';
  return 'bg-[#A3D842]';
}
</script>
