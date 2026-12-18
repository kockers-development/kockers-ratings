<template>
  <section class="mx-auto max-w-7xl px-5 py-10 sm:px-8 sm:py-14 lg:px-10">
    <!-- Zine Editorial Header -->
    <div class="relative overflow-hidden rounded-[28px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[5px_5px_0px_var(--kr-shadow)] sm:p-8">
      <div class="bg-halftone pointer-events-none absolute inset-0 opacity-35" aria-hidden="true" />
      <span
        class="pointer-events-none absolute right-6 top-1/2 z-0 -translate-y-1/2 select-none font-display text-[6.5rem] font-extrabold leading-none tracking-tighter text-[var(--tier-ink)] opacity-[0.06] dark:opacity-[0.09] sm:right-10 sm:text-[9rem]"
        aria-hidden="true"
      >
        {{ t('compare.watermark') }}
      </span>
      <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
      <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />

      <div class="relative z-10 flex flex-wrap items-end justify-between gap-4">
        <div class="min-w-0">
          <div class="flex flex-wrap items-center gap-2">
            <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
              {{ t('compare.badge') }}
            </span>
            <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
              {{ t('compare.selectedCount', { count: selectedItems.length }) }}
            </span>
          </div>
          <div class="mt-3 inline-flex max-w-full flex-col items-start">
            <KineticText
              :text="t('compare.title')"
              tag="h1"
              mode="rise"
              class="font-display text-3xl font-extrabold text-[var(--tier-ink)] sm:text-5xl"
            />
            <GraffitiArt
              kind="underline"
              color="var(--tier-accent)"
              class="mt-1.5 h-3.5 w-full max-w-[240px]"
            />
          </div>
          <p class="mt-2.5 max-w-2xl text-sm font-medium leading-relaxed text-[var(--tier-muted)] sm:text-base">
            {{ t('compare.subtitle') }}
          </p>
        </div>
      </div>
    </div>

    <!-- Selected Contenders Deck + ItemPicker -->
    <div class="card-poster mt-8 space-y-5 rounded-[28px] p-5 sm:p-7">
      <!-- Selected Cards -->
      <div v-if="selectedItems.length" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <div
          v-for="(item, idx) in selectedItems"
          :key="item.id"
          class="group relative flex min-w-0 items-center gap-3.5 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3.5 shadow-[3px_3px_0px_var(--kr-shadow)] transition-transform hover:-translate-y-0.5"
        >
          <router-link
            :to="itemRoute(item)"
            class="h-24 w-16 shrink-0 overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)]"
          >
            <img
              v-if="itemPoster(item) && !brokenCovers[item.id]"
              :src="itemPoster(item)"
              :alt="item.title"
              class="h-full w-full object-cover"
              @error="brokenCovers[item.id] = true"
            />
            <div v-else class="bg-halftone flex h-full w-full items-center justify-center p-1 text-center">
              <span class="font-display text-[9px] font-extrabold text-[var(--tier-ink)]/55">KOCKERS</span>
            </div>
          </router-link>

          <div class="min-w-0 flex-1 space-y-1.5">
            <div class="flex items-center justify-between gap-2">
              <span
                class="inline-flex items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)]"
              >
                <span
                  class="h-2.5 w-2.5 shrink-0 rounded-full border border-[var(--kr-outline)]"
                  :style="{ backgroundColor: PALETTE[idx % PALETTE.length] }"
                />
                <span>#{{ idx + 1 }}</span>
              </span>

              <button
                type="button"
                class="flex h-7 w-7 shrink-0 cursor-pointer items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] text-[var(--kr-crimson)] transition-colors hover:bg-[var(--kr-danger-bg)]"
                :aria-label="t('compare.removeItem')"
                @click="removeSelected(item.id)"
              >
                <X class="h-3.5 w-3.5" />
              </button>
            </div>

            <router-link
              :to="itemRoute(item)"
              class="block line-clamp-2 font-display text-base font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere] hover:text-[var(--kr-crimson)]"
            >
              {{ item.title }}
            </router-link>

            <div class="flex flex-wrap items-center gap-1.5">
              <template v-if="Number(item.ratings_count || 0) > 0">
                <img
                  :src="rankMetaFor(item).gif"
                  :alt="rankMetaFor(item).label"
                  class="medal-gif h-7 w-7 shrink-0 object-contain"
                />
                <span
                  class="rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-[10px] font-bold tabular-nums"
                  :style="{ backgroundColor: rankMetaFor(item).bg, color: rankMetaFor(item).text }"
                >
                  {{ formatScore(item.avg_result) }}
                </span>
              </template>
              <span
                v-else
                class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]"
              >
                {{ t('common.openVote') }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <p
        v-else
        class="rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] px-4 py-3 text-center font-mono text-xs font-bold text-[var(--tier-muted)]"
      >
        {{ t('compare.emptySelected') }}
      </p>

      <!-- Reusable Visual ItemPicker (shown when < 3 selected) -->
      <ItemPicker
        v-if="selectedItems.length < 3"
        :exclude-ids="selectedIds"
        @select="addSelected"
      />
      <div
        v-else
        class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-4 py-2 text-center font-mono text-xs font-bold text-[var(--tier-ink)]"
      >
        {{ t('compare.maxReached') }}
      </div>
    </div>

    <!-- Single-item prompt -->
    <div
      v-if="selectedItems.length === 1"
      class="card-poster bg-halftone mt-8 flex flex-col items-center gap-2 p-10 text-center"
    >
      <GitCompareArrows class="h-9 w-9 text-[var(--kr-crimson)]" />
      <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
        {{ t('compare.needMoreTitle') }}
      </h2>
      <p class="max-w-md text-sm font-medium text-[var(--tier-muted)]">
        {{ t('compare.needMoreDesc') }}
      </p>
    </div>

    <!-- Comparison View -->
    <ScrollReveal
      v-if="comparison && comparison.items.length >= 2"
      :y="20"
      class="mt-8 grid gap-6 lg:grid-cols-12"
    >
      <!-- Left: Radar Chart -->
      <div class="card-poster flex min-w-0 flex-col items-center justify-between rounded-[26px] p-6 lg:col-span-5">
        <div class="w-full text-center">
          <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
            {{ t('compare.radarTitle') }}
          </h2>
        </div>

        <div class="my-4 w-full">
          <RadarCompareChart :items="comparison.items" />
        </div>

        <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-1.5 font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
          {{ t('compare.spreadLabel', { spread: comparison.overall_spread.toFixed(2) }) }}
        </span>
      </div>

      <!-- Right: Breakdown Table with Posters & High-Contrast Winner Badges -->
      <div class="card-poster min-w-0 overflow-x-auto rounded-[26px] p-6 lg:col-span-7">
        <h2 class="mb-4 font-display text-xl font-extrabold text-[var(--tier-ink)]">
          {{ t('compare.tableTitle') }}
        </h2>

        <table class="w-full min-w-[520px] text-left text-sm">
          <thead>
            <tr class="border-b-2 border-[var(--kr-outline)]">
              <th class="pb-3 pr-3 align-bottom font-mono text-xs uppercase text-[var(--tier-muted)]">
                {{ t('compare.colCriterion') }}
              </th>
              <th
                v-for="(it, idx) in comparison.items"
                :key="it.id"
                class="pb-3 pr-3 align-bottom"
              >
                <router-link :to="itemRoute(it)" class="group flex min-w-0 items-center gap-2.5">
                  <div class="h-12 w-9 shrink-0 overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)]">
                    <img
                      v-if="itemPoster(it) && !brokenCovers[`tbl-${it.id}`]"
                      :src="itemPoster(it)"
                      :alt="it.title"
                      class="h-full w-full object-cover"
                      @error="brokenCovers[`tbl-${it.id}`] = true"
                    />
                    <div v-else class="bg-halftone flex h-full w-full items-center justify-center">
                      <span class="font-display text-[8px] font-extrabold text-[var(--tier-ink)]/55">K</span>
                    </div>
                  </div>
                  <div class="min-w-0">
                    <span class="inline-flex items-center gap-1 font-mono text-[10px] font-bold text-[var(--tier-muted)]">
                      <span
                        class="h-2.5 w-2.5 rounded-full border border-[var(--kr-outline)]"
                        :style="{ backgroundColor: PALETTE[idx % PALETTE.length] }"
                      />
                      <span>#{{ idx + 1 }}</span>
                    </span>
                    <span class="block max-w-[140px] truncate font-display text-xs font-extrabold text-[var(--tier-ink)] group-hover:underline">
                      {{ it.title }}
                    </span>
                  </div>
                </router-link>
              </th>
              <th class="pb-3 align-bottom font-mono text-xs uppercase text-[var(--tier-muted)]">
                {{ t('compare.colSpread') }}
              </th>
            </tr>
          </thead>

          <tbody>
            <!-- Overall Result Row -->
            <tr class="border-b-2 border-dashed border-[var(--kr-outline)]/35 bg-[var(--tier-accent-soft)]/55">
              <td class="py-3.5 pr-3 font-mono text-xs font-extrabold uppercase text-[var(--tier-ink)]">
                {{ t('compare.totalScoreRow') }}
              </td>
              <td
                v-for="it in comparison.items"
                :key="`tot-${it.id}`"
                class="py-3.5 pr-3"
              >
                <div class="inline-flex items-center gap-1.5">
                  <img
                    v-if="Number(it.ratings_count || 0) > 0"
                    :src="rankMetaFor(it).gif"
                    :alt="rankMetaFor(it).label"
                    class="medal-gif h-7 w-7 shrink-0 object-contain"
                  />
                  <span
                    class="inline-flex items-center gap-1 rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-xs font-extrabold tabular-nums"
                    :class="
                      (comparison.overall_winner_ids || []).includes(it.id)
                        ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                        : 'bg-[var(--kr-surface)] text-[var(--tier-ink)]'
                    "
                  >
                    {{ formatScore(it.avg_result) }}
                  </span>
                </div>
              </td>
              <td class="py-3.5 font-mono text-xs font-bold text-[var(--tier-ink)]">
                Δ {{ comparison.overall_spread.toFixed(2) }}
              </td>
            </tr>

            <!-- 7 Criteria Rows -->
            <tr
              v-for="row in comparison.criteria_comparison"
              :key="row.criterion"
              class="border-b border-dashed border-[var(--kr-outline)]/25"
            >
              <td class="py-3 pr-3 font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                {{ t(`criteria.${row.criterion}.label`) }}
              </td>
              <td
                v-for="it in comparison.items"
                :key="`${row.criterion}-${it.id}`"
                class="py-3 pr-3 font-mono text-xs"
              >
                <span
                  v-if="row.winner_ids.includes(it.id) && Number(row.values[it.id] || 0) > 0"
                  class="inline-flex items-center gap-1 rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-2.5 py-0.5 font-extrabold tabular-nums text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]"
                >
                  <Crown class="h-3 w-3 shrink-0" />
                  <span>{{ Number(row.values[it.id]).toFixed(2) }} / {{ row.max_scale }}</span>
                </span>
                <span
                  v-else
                  class="inline-block px-1.5 font-bold tabular-nums text-[var(--tier-ink)]"
                >
                  {{ Number(row.values[it.id] || 0) > 0 ? `${Number(row.values[it.id]).toFixed(2)} / ${row.max_scale}` : '—' }}
                </span>
              </td>
              <td class="py-3 font-mono text-xs font-bold text-[var(--tier-muted)]">
                Δ {{ row.spread.toFixed(2) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </ScrollReveal>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { Crown, GitCompareArrows, X } from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { toast } from '@/store/toastStore';
import { t } from '@/i18n';
import { formatScore, getRankMeta } from '@/utils/ranking';
import { isValidEntityId, safePathSegment } from '@/utils/urlSafety';
import ItemPicker from '@/components/ItemPicker.vue';
import RadarCompareChart from '@/components/RadarCompareChart.vue';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import KineticText from '@/components/fx/KineticText.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';

const PALETTE = ['#1646CE', '#FF4D8D', '#32E05B'];

const route = useRoute();
const router = useRouter();

const selectedItems = ref([]);
const comparison = ref(null);
const brokenCovers = reactive({});

const selectedIds = computed(() => selectedItems.value.map((i) => i.id));

function itemPoster(item) {
  return resolveMediaUrl(item?.photo?.thumbnail_url || item?.photo?.url || '');
}

function rankMetaFor(item) {
  return getRankMeta(item?.icon || item?.avg_result);
}

function itemRoute(item) {
  const catId = item?.category_id || item?.subcategory?.category_id || 'archive';
  const subId = item?.subcategory_id || item?.subcategory?.id || 'general';
  return `/categories/${safePathSegment(catId)}/${safePathSegment(subId)}/${safePathSegment(item?.id)}/rate`;
}

async function runCompare() {
  const ids = selectedItems.value.map((i) => i.id).join(',');
  router.replace({ query: ids ? { ids } : {} });
  if (selectedItems.value.length < 2) {
    comparison.value = null;
    return;
  }
  try {
    const { data } = await api.get('/items/compare', { params: { ids } });
    comparison.value = data;
  } catch (err) {
    toast.error(extractApiError(err, t('compare.compareFailed')));
  }
}

function addSelected(item) {
  if (selectedItems.value.length >= 3) return;
  if (selectedItems.value.some((i) => i.id === item.id)) return;
  selectedItems.value.push(item);
  runCompare();
}

function removeSelected(id) {
  selectedItems.value = selectedItems.value.filter((i) => i.id !== id);
  runCompare();
}

onMounted(async () => {
  const rawIds = typeof route.query.ids === 'string' ? route.query.ids : '';
  const ids = [
    ...new Set(
      rawIds
        .split(',')
        .map((s) => s.trim())
        .filter((s) => isValidEntityId(s))
    ),
  ].slice(0, 3);
  if (!ids.length) return;
  try {
    if (ids.length >= 2) {
      const { data } = await api.get('/items/compare', { params: { ids: ids.join(',') } });
      selectedItems.value = data.items || [];
      comparison.value = data;
    } else {
      const { data } = await api.get(`/items/${safePathSegment(ids[0])}`);
      selectedItems.value = [data];
    }
  } catch {
    // Ignore invalid query IDs
  }
});
</script>
