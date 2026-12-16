<template>
  <div
    class="relative shrink-0 overflow-hidden border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)]"
    :class="roundedClass"
  >
    <img
      v-if="src && !failed"
      :src="src"
      :alt="title"
      loading="lazy"
      class="h-full w-full object-cover"
      @error="failed = true"
    />
    <div
      v-else
      class="bg-halftone flex h-full w-full flex-col items-center justify-center p-1.5 text-center"
    >
      <span class="font-display text-[10px] font-extrabold tracking-tight text-[var(--tier-ink)]/55">
        KOCKERS
      </span>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue';

const props = defineProps({
  src: { type: String, default: '' },
  title: { type: String, default: '' },
  roundedClass: { type: String, default: 'rounded-[20px]' },
});

const failed = ref(false);

watch(
  () => props.src,
  () => {
    failed.value = false;
  }
);
</script>
