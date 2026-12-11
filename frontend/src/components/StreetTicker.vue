<template>
  <div
    class="marquee-wrapper relative overflow-hidden border-y-2 border-[var(--kr-outline)] py-2.5 transition-colors duration-300"
    :class="
      themeStore.isDark.value
        ? 'bg-[var(--kr-surface-elevated)] text-[var(--kr-ink)]'
        : 'bg-[#240A07] text-[#FFFBFB]'
    "
    :aria-label="t('ticker.ariaLabel')"
  >
    <!-- Animated dual-track street poster ribbon -->
    <div
      v-if="canAnimate"
      class="marquee-track items-center hover:[animation-play-state:paused]"
    >
      <div
        v-for="copy in 2"
        :key="copy"
        class="flex shrink-0 items-center gap-5 pr-5 font-mono text-xs font-bold uppercase tracking-[0.2em] sm:gap-6 sm:pr-6 sm:text-sm"
        :aria-hidden="copy === 2 ? 'true' : undefined"
      >
        <template v-for="(entry, idx) in normalizedItems" :key="`t-${copy}-${idx}`">
          <span
            v-if="entry.accent"
            class="inline-flex items-center gap-1.5 rounded-full border px-3 py-0.5 text-[var(--tier-contrast-ink)]"
            :class="
              themeStore.isDark.value
                ? 'border-[var(--kr-outline)] bg-[var(--tier-accent)]'
                : 'border-[#FFFBFB]/85 bg-[var(--tier-accent)]'
            "
          >
            <span class="inline-block h-1.5 w-1.5 rounded-full bg-[var(--tier-contrast-ink)]" />
            <span>{{ entry.text }}</span>
          </span>
          <span v-else class="inline-flex items-center gap-2 whitespace-nowrap">
            {{ entry.text }}
          </span>

          <!-- 3D Chromatic Elongated Star Separator -->
          <ChromeStar3D variant="street" size="xs" :animated="false" />
        </template>
      </div>
    </div>

    <!-- Static accessible wrap fallback under prefers-reduced-motion -->
    <div
      v-else
      class="mx-auto flex max-w-7xl flex-wrap items-center justify-center gap-x-4 gap-y-2 px-5 font-mono text-xs font-bold uppercase tracking-[0.18em] sm:text-sm"
    >
      <template v-for="(entry, idx) in normalizedItems" :key="`static-${idx}`">
        <span
          v-if="entry.accent"
          class="inline-flex items-center gap-1.5 rounded-full border px-3 py-0.5 text-[var(--tier-contrast-ink)]"
          :class="
            themeStore.isDark.value
              ? 'border-[var(--kr-outline)] bg-[var(--tier-accent)]'
              : 'border-[#FFFBFB]/85 bg-[var(--tier-accent)]'
          "
        >
          <span class="inline-block h-1.5 w-1.5 rounded-full bg-[var(--tier-contrast-ink)]" />
          <span>{{ entry.text }}</span>
        </span>
        <span v-else class="inline-flex items-center whitespace-nowrap">
          {{ entry.text }}
        </span>

        <ChromeStar3D
          v-if="idx < normalizedItems.length - 1"
          variant="street"
          size="xs"
          :animated="false"
        />
      </template>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { themeStore } from '@/store/themeStore';
import { t } from '@/i18n';
import { usePerformanceTier } from '@/composables/usePerformanceTier';
import ChromeStar3D from '@/components/fx/ChromeStar3D.vue';

const props = defineProps({
  items: {
    type: Array,
    default: () => [],
  },
});

const { canAnimate } = usePerformanceTier();

const manifesto = computed(() => [
  { text: 'RATINGS', accent: true },
  t('ticker.truth'),
  t('ticker.approved'),
  { text: t('ticker.rate'), accent: true },
  t('ticker.review'),
  t('ticker.rank'),
]);

const normalizedItems = computed(() => {
  const extra = Array.isArray(props.items) ? props.items : [];
  const source = extra.length > 0 ? [...manifesto.value, ...extra] : manifesto.value;
  return source
    .map((entry) => {
      if (typeof entry === 'string') {
        return { text: entry.trim(), accent: false };
      }
      if (entry && typeof entry === 'object' && entry.text) {
        return { text: String(entry.text).trim(), accent: Boolean(entry.accent) };
      }
      return null;
    })
    .filter((entry) => entry && entry.text.length > 0);
});
</script>
