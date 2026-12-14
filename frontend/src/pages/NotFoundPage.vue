<template>
  <section class="mx-auto flex min-h-[70vh] max-w-3xl items-center justify-center px-4 py-14 sm:px-6">
    <div class="card-poster bg-halftone relative w-full overflow-visible p-8 text-center sm:p-12">
      <div
        class="street-tape pointer-events-none absolute -top-2.5 left-1/2 z-20 h-5 w-28 -translate-x-1/2 -rotate-2 rounded-full"
        aria-hidden="true"
      />

      <span class="mt-2 inline-block rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3.5 py-1 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
        {{ t('notFound.badge') }}
      </span>

      <h1 class="mt-4 font-display text-4xl font-extrabold text-[var(--tier-ink)] sm:text-6xl">
        {{ t('notFound.title') }}
      </h1>
      <p class="mx-auto mt-3 max-w-md text-sm font-medium text-[var(--tier-muted)] sm:text-base">
        {{ t('notFound.description') }}
      </p>

      <div class="mt-8 flex flex-wrap justify-center gap-3">
        <router-link
          to="/"
          class="btn-street bg-[var(--tier-accent)] px-6 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
        >
          <Home class="h-4 w-4" />
          <span>{{ t('notFound.backHome') }}</span>
        </router-link>
        <router-link
          to="/categories"
          class="btn-street bg-[var(--kr-surface)] px-6 py-3 text-sm text-[var(--tier-ink)] hover:bg-[var(--kr-surface-soft)]"
        >
          <span>{{ t('notFound.exploreCatalog') }}</span>
        </router-link>
      </div>
    </div>
  </section>
</template>

<script setup>
import { Home } from 'lucide-vue-next';
import { t } from '@/i18n';
</script>
