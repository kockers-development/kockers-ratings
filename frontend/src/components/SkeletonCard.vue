<template>
  <div
    class="flex h-full min-w-0 animate-pulse flex-col overflow-hidden rounded-full border-2 border-[var(--kr-outline)]/50 bg-[var(--kr-surface)] shadow-[4px_4px_0px_var(--kr-shadow)]"
  >
    <!-- Top Half of Capsule Cover Skeleton -->
    <div class="aspect-[1/0.96] w-full shrink-0 rounded-t-[9999px] border-b-2 border-[var(--kr-outline)]/40 bg-[var(--kr-surface-soft)]" />

    <!-- Capsule Center Seam Skeleton -->
    <div class="relative z-10 -mt-10 flex items-center justify-center px-5">
      <div class="h-20 w-20 rounded-full border-2 border-[var(--kr-outline)]/40 bg-[var(--kr-skeleton)]" />
    </div>

    <!-- Bottom Half of Capsule Skeleton -->
    <div class="flex flex-1 flex-col items-center justify-between gap-3 px-6 pb-6 pt-2.5">
      <div class="flex w-full flex-col items-center space-y-2.5">
        <div class="flex items-center justify-center gap-1.5">
          <div class="h-4 w-20 rounded-full bg-[var(--kr-skeleton)]" />
          <div class="h-4 w-14 rounded-full bg-[var(--kr-skeleton)]" />
        </div>
        <div class="h-5 w-3/4 rounded-full bg-[var(--kr-skeleton)]" />
      </div>

      <div class="h-9 w-28 rounded-full border-2 border-[var(--kr-outline)]/40 bg-[var(--kr-skeleton)]" />
    </div>
  </div>
</template>
