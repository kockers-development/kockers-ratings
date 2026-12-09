<template>
  <div
    class="marquee-wrapper relative overflow-hidden border-y-2 border-[#240A07] bg-[#A3D842] py-2.5 text-[#240A07]"
    aria-label="Rating system highlights"
  >
    <div class="marquee-track items-center">
      <div
        v-for="copy in 2"
        :key="copy"
        class="flex shrink-0 items-center gap-6 pr-6 font-mono text-xs font-bold uppercase tracking-widest sm:text-sm"
      >
        <span class="flex items-center gap-2">
          <span class="inline-block h-2 w-2 rounded-full bg-[#240A07]" />
          WEIGHTED 25-PT SCALE
        </span>
        <span class="text-[#A8362C]">///</span>
        <span>6 RANKS: DIRT TO DIAMOND</span>
        <span class="text-[#A8362C]">///</span>
        <span>NO ALGORITHMS — HONEST COMMUNITY RATINGS</span>
        <span class="text-[#A8362C]">///</span>
        <span>7 RATING CRITERIA</span>
        <span class="text-[#A8362C]">///</span>
        <span>RATE ANYTHING IN THE WORLD</span>
        <span class="text-[#A8362C]">///</span>
      </div>
    </div>
  </div>
</template>
