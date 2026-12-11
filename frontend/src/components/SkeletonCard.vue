<template>
  <div class="card-tier-arch-host h-full min-w-0">
    <div
      class="card-tier-arch flex h-full animate-pulse flex-col overflow-hidden border-2 border-[var(--kr-outline)]/50 bg-[var(--kr-surface)] shadow-[4px_4px_0px_var(--kr-shadow)]"
    >
      <!-- Full-bleed Arch Cover Skeleton -->
      <div class="vinyl-arch-cover aspect-[1/1.02] w-full shrink-0 border-b-2 border-[var(--kr-outline)]/40 bg-[var(--kr-surface-soft)]" />

      <!-- Seam Score Pill Skeleton -->
      <div class="-mt-4 flex items-center px-4">
        <div class="h-7 w-20 rounded-full border-2 border-[var(--kr-outline)]/40 bg-[var(--kr-skeleton)]" />
      </div>

      <!-- Lower Content Skeleton -->
      <div class="flex flex-1 flex-col justify-between gap-3 px-4 pb-4 pt-3">
        <div class="space-y-2.5">
          <div class="flex items-center gap-1.5">
            <div class="h-4 w-20 rounded-full bg-[var(--kr-skeleton)]" />
            <div class="h-4 w-14 rounded-full bg-[var(--kr-skeleton)]" />
          </div>
          <div class="h-5 w-4/5 rounded-full bg-[var(--kr-skeleton)]" />
        </div>

        <div class="pt-1">
          <div class="h-2 w-full rounded-full bg-[var(--kr-skeleton)] opacity-75" />
          <div class="mt-2.5 flex items-center justify-between gap-2">
            <div class="h-3 w-16 rounded-full bg-[var(--kr-skeleton)]" />
            <div class="h-8 w-8 rounded-full border-2 border-[var(--kr-outline)]/40 bg-[var(--kr-skeleton)]" />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
