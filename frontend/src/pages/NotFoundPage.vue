<template>
  <section class="mx-auto flex min-h-[70vh] max-w-3xl items-center justify-center px-4 py-14 sm:px-6">
    <div class="card-poster bg-halftone relative w-full overflow-hidden p-8 text-center sm:p-12">
      <div
        class="street-tape pointer-events-none absolute -top-2 left-1/2 h-5 w-28 -translate-x-1/2 -rotate-2 rounded-full"
        aria-hidden="true"
      />

      <span class="mt-2 inline-block rounded-full border-2 border-[#240A07] bg-[#A3D842] px-3.5 py-1 font-mono text-xs font-bold uppercase tracking-widest text-[#240A07]">
        ERROR 404
      </span>

      <h1 class="mt-4 font-display text-4xl font-extrabold text-[#240A07] sm:text-6xl">
        PAGE NOT FOUND
      </h1>
      <p class="mx-auto mt-3 max-w-md text-sm font-medium text-[#4E140E] sm:text-base">
        This page doesn’t exist or may have been moved.
      </p>

      <div class="mt-8 flex flex-wrap justify-center gap-3">
        <router-link to="/" class="btn-street bg-[#A3D842] px-6 py-3 text-sm text-[#240A07]">
          <Home class="h-4 w-4" />
          <span>Back to Home</span>
        </router-link>
        <router-link to="/categories" class="btn-street bg-[#FFFBFB] px-6 py-3 text-sm text-[#240A07]">
          <span>Explore Catalog</span>
        </router-link>
      </div>
    </div>
  </section>
</template>

<script setup>
import { Home } from 'lucide-vue-next';
</script>
