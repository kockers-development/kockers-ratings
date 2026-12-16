<template>
  <section class="mx-auto max-w-7xl px-5 py-10 sm:px-8 sm:py-14 lg:px-10">
    <!-- Loading Skeletons -->
    <div v-if="loading" class="space-y-8">
      <div class="h-56 animate-pulse rounded-[28px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)]" />
      <div class="space-y-4">
        <div
          v-for="n in 3"
          :key="n"
          class="h-36 animate-pulse rounded-[24px] border-2 border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)]"
        />
      </div>
    </div>

    <!-- Error State -->
    <div v-else-if="errorMsg" class="card-poster bg-[var(--kr-danger-bg)] p-10 text-center">
      <p class="font-display text-2xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
        {{ errorMsg }}
      </p>
      <router-link
        to="/collections"
        class="btn-street mt-5 inline-flex bg-[var(--tier-accent)] px-6 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
      >
        <ArrowLeft class="h-4 w-4" />
        <span>{{ t('collectionDetail.backToAll') }}</span>
      </router-link>
    </div>

    <!-- Main Collection View -->
    <div v-else-if="collection" class="space-y-8">
      <!-- Top Back Pill -->
      <div>
        <router-link
          to="/collections"
          class="inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-4 py-1.5 font-mono text-xs font-bold uppercase text-[var(--tier-ink)] shadow-[2px_2px_0px_var(--kr-shadow)] transition-all hover:-translate-y-0.5 hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
        >
          <ArrowLeft class="h-3.5 w-3.5" />
          <span>{{ t('collectionDetail.backToAll') }}</span>
        </router-link>
      </div>

      <!-- Zine Editorial Header -->
      <div class="relative overflow-hidden rounded-[28px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[5px_5px_0px_var(--kr-shadow)] sm:p-8">
        <div class="bg-halftone pointer-events-none absolute inset-0 opacity-35" aria-hidden="true" />
        <span
          class="pointer-events-none absolute right-6 top-1/2 z-0 -translate-y-1/2 select-none font-display text-[5.5rem] font-extrabold leading-none tracking-tighter text-[var(--tier-ink)] opacity-[0.06] dark:opacity-[0.09] sm:right-10 sm:text-[8.5rem]"
          aria-hidden="true"
        >
          {{ collection.kind === 'tierlist' ? 'TIER' : 'LIST' }}
        </span>
        <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
        <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />

        <div class="relative z-10 flex flex-wrap items-start justify-between gap-5">
          <div class="min-w-0 flex-1">
            <div class="flex flex-wrap items-center gap-2">
              <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
                {{ collection.kind === 'tierlist' ? t('collections.kindTierlist') : t('collections.kindList') }}
              </span>
              <span class="inline-flex items-center gap-1 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-0.5 font-mono text-xs font-bold text-[var(--tier-ink)]">
                <Globe v-if="collection.is_public" class="h-3 w-3 shrink-0" />
                <Lock v-else class="h-3 w-3 shrink-0" />
                <span>{{ collection.is_public ? t('collections.publicBadge') : t('collections.privateBadge') }}</span>
              </span>
              <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-0.5 font-mono text-xs font-bold text-[var(--tier-ink)]">
                {{ tp('common.items', collection.entries?.length || 0) }}
              </span>
              <router-link
                :to="`/u/${safePathSegment(collection.user.username)}`"
                class="rounded-full border border-[var(--kr-outline)]/40 bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-xs font-bold text-[var(--tier-muted)] transition-colors hover:border-[var(--kr-outline)] hover:bg-[var(--tier-accent-soft)] hover:text-[var(--tier-ink)]"
              >
                @{{ collection.user.username }}
              </router-link>
            </div>

            <div class="mt-3 inline-flex max-w-full flex-col items-start">
              <KineticText
                :text="collection.title"
                tag="h1"
                mode="rise"
                class="max-w-full font-display text-3xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-5xl"
              />
              <GraffitiArt
                kind="underline"
                color="var(--tier-accent)"
                class="mt-1.5 h-3.5 w-full max-w-[240px]"
              />
            </div>

            <p
              v-if="collection.description"
              class="mt-2.5 max-w-2xl text-sm font-medium leading-relaxed text-[var(--tier-muted)] [overflow-wrap:anywhere] sm:text-base"
            >
              {{ collection.description }}
            </p>
          </div>

          <div v-if="isOwner" class="flex flex-wrap items-center gap-2.5">
            <button
              type="button"
              class="btn-street bg-[var(--kr-surface)] px-4 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
              @click="toggleVisibility"
            >
              <Globe v-if="!collection.is_public" class="h-3.5 w-3.5 shrink-0" />
              <Lock v-else class="h-3.5 w-3.5 shrink-0" />
              <span>{{ collection.is_public ? t('collectionDetail.makePrivate') : t('collectionDetail.makePublic') }}</span>
            </button>
            <button
              type="button"
              class="btn-street bg-[var(--kr-crimson)] px-4 py-2.5 text-xs text-white hover:opacity-90"
              @click="deleteCollection"
            >
              <Trash2 class="h-3.5 w-3.5 shrink-0" />
              <span>{{ t('collectionDetail.deleteCollection') }}</span>
            </button>
          </div>
        </div>
      </div>

      <!-- Owner ItemPicker Panel -->
      <ScrollReveal v-if="isOwner" :y="16">
        <div class="card-poster rounded-[28px] p-5 sm:p-7">
          <div class="mb-4 flex flex-wrap items-center justify-between gap-3">
            <div class="flex items-center gap-2">
              <Plus class="h-4 w-4 text-[var(--kr-crimson)]" />
              <h2 class="font-display text-lg font-extrabold text-[var(--tier-ink)]">
                {{ t('collectionDetail.addTitle') }}
              </h2>
            </div>

            <!-- Target Tier Selector (for Tier Lists) -->
            <div
              v-if="collection.kind === 'tierlist'"
              class="flex flex-wrap items-center gap-2"
            >
              <span class="font-mono text-xs font-bold uppercase text-[var(--tier-muted)]">
                {{ t('collectionDetail.targetTierLabel') }}
              </span>
              <div class="flex items-center gap-1.5">
                <button
                  v-for="tier in TIERS"
                  :key="`target-${tier}`"
                  type="button"
                  class="flex h-8 w-8 cursor-pointer items-center justify-center rounded-full border-2 border-[var(--kr-outline)] font-display text-xs font-extrabold transition-all"
                  :style="
                    targetTier === tier
                      ? { backgroundColor: TIER_STYLES[tier].bg, color: TIER_STYLES[tier].text }
                      : undefined
                  "
                  :class="
                    targetTier === tier
                      ? '-translate-y-0.5 shadow-[2px_2px_0px_var(--kr-shadow)]'
                      : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--kr-surface)]'
                  "
                  @click="targetTier = tier"
                >
                  {{ tier }}
                </button>
              </div>
            </div>
          </div>

          <ItemPicker
            :exclude-ids="existingItemIds"
            @select="onPickItem"
          />
        </div>
      </ScrollReveal>

      <!-- Tierlist Mode (Drag & Drop) -->
      <div v-if="collection.kind === 'tierlist'" class="space-y-5">
        <div
          v-if="isOwner && collection.entries?.length"
          class="flex flex-wrap items-center gap-2"
        >
          <span class="inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3.5 py-1 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]">
            <GripVertical class="h-3.5 w-3.5 text-[var(--kr-crimson)]" />
            <span>{{ t('collectionDetail.dragHint') }}</span>
          </span>
        </div>

        <ScrollReveal
          v-for="(tier, idx) in TIERS"
          :key="tier"
          :y="18"
          :delay="Math.min(idx * 0.04, 0.2)"
        >
          <div
            class="card-poster relative overflow-hidden rounded-[26px] p-5 transition-all duration-150"
            :class="
              isOwner && dragOverTier === tier && draggingFromTier !== tier
                ? '-translate-y-0.5 ring-4 ring-[var(--tier-accent)] shadow-[7px_7px_0px_var(--kr-shadow)]'
                : ''
            "
            :style="{ backgroundColor: TIER_STYLES[tier].tint }"
            @dragover.prevent="onTierDragOver(tier, $event)"
            @dragenter.prevent="onTierDragOver(tier, $event)"
            @dragleave="onTierDragLeave(tier, $event)"
            @drop.prevent="onTierDrop(tier)"
          >
            <div class="mb-4 flex flex-wrap items-center justify-between gap-3">
              <div class="flex items-center gap-3">
                <span
                  class="sticker-diecut-sm flex h-11 w-11 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] font-display text-lg font-extrabold"
                  :style="{ backgroundColor: TIER_STYLES[tier].bg, color: TIER_STYLES[tier].text }"
                >
                  {{ tier }}
                </span>
                <div>
                  <span class="font-display text-lg font-extrabold text-[var(--tier-ink)]">
                    {{ t('collectionDetail.tierTitle', { tier }) }}
                  </span>
                  <span class="ml-2 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[11px] font-bold text-[var(--tier-ink)]">
                    {{ entriesByTier(tier).length }}
                  </span>
                </div>
              </div>

              <span
                v-if="isOwner && dragOverTier === tier && draggingFromTier !== tier"
                class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-1 font-mono text-[11px] font-bold uppercase text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]"
              >
                {{ t('collectionDetail.dropHere', { tier }) }}
              </span>
            </div>

            <div v-if="entriesByTier(tier).length" class="grid gap-3.5 sm:grid-cols-2 lg:grid-cols-3">
              <SpotlightCard
                v-for="entry in entriesByTier(tier)"
                :key="entry.id"
                :draggable="isOwner"
                clip-class="rounded-[22px]"
                class="group flex min-w-0 items-center gap-3 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-3 shadow-[3px_3px_0px_var(--kr-shadow)] transition-all hover:-translate-y-0.5 hover:shadow-[5px_5px_0px_var(--kr-shadow)]"
                :class="[
                  isOwner ? 'cursor-grab active:cursor-grabbing select-none' : '',
                  draggingItemId === entry.item_id ? 'scale-[0.97] opacity-45' : '',
                ]"
                @dragstart="onCardDragStart(entry, tier, $event)"
                @dragend="onCardDragEnd"
              >
                <div
                  v-if="isOwner"
                  class="flex shrink-0 items-center text-[var(--tier-muted)] transition-colors group-hover:text-[var(--tier-ink)]"
                  aria-hidden="true"
                >
                  <GripVertical class="h-4 w-4" />
                </div>

                <router-link
                  :to="itemRoute(entry.item)"
                  draggable="false"
                  class="h-20 w-14 shrink-0 overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)]"
                >
                  <img
                    v-if="itemPoster(entry.item) && !brokenCovers[entry.item_id]"
                    :src="itemPoster(entry.item)"
                    :alt="entry.item.title"
                    draggable="false"
                    loading="lazy"
                    class="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
                    @error="brokenCovers[entry.item_id] = true"
                  />
                  <div v-else class="bg-halftone flex h-full w-full items-center justify-center p-1 text-center">
                    <span class="font-display text-[9px] font-extrabold text-[var(--tier-ink)]/55">KOCKERS</span>
                  </div>
                </router-link>

                <div class="min-w-0 flex-1 space-y-1.5">
                  <router-link
                    :to="itemRoute(entry.item)"
                    draggable="false"
                    class="block line-clamp-2 font-display text-sm font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere] hover:text-[var(--kr-crimson)]"
                  >
                    {{ entry.item.title }}
                  </router-link>

                  <div class="flex flex-wrap items-center gap-1.5">
                    <span
                      v-if="itemCategory(entry.item)"
                      class="max-w-full truncate rounded-full border border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] px-2 py-0.5 font-mono text-[9px] font-bold uppercase text-[var(--tier-muted)]"
                    >
                      {{ itemCategory(entry.item) }}
                    </span>
                  </div>

                  <div class="flex flex-wrap items-center justify-between gap-2">
                    <div class="flex items-center gap-1.5">
                      <template v-if="Number(entry.item.ratings_count || 0) > 0">
                        <img
                          :src="rankMetaFor(entry.item).gif"
                          :alt="rankMetaFor(entry.item).label"
                          draggable="false"
                          class="medal-gif h-7 w-7 shrink-0 object-contain"
                        />
                        <span
                          class="rounded-full border border-[var(--kr-outline)] px-2 py-0.5 font-mono text-[10px] font-bold tabular-nums"
                          :style="{ backgroundColor: rankMetaFor(entry.item).bg, color: rankMetaFor(entry.item).text }"
                        >
                          {{ formatScore(entry.item.avg_result) }}
                        </span>
                      </template>
                      <span
                        v-else
                        class="rounded-full border border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] px-2 py-0.5 font-mono text-[9px] font-bold uppercase text-[var(--tier-muted)]"
                      >
                        {{ t('common.openVote') }}
                      </span>
                    </div>

                    <button
                      v-if="isOwner"
                      type="button"
                      class="btn-street h-8 w-8 shrink-0 bg-[var(--kr-surface-soft)] p-0 text-[var(--kr-crimson)] hover:bg-[var(--kr-danger-bg)]"
                      :aria-label="t('collectionDetail.removeFromList')"
                      @click.stop="removeItem(entry.item_id)"
                    >
                      <Trash2 class="h-3.5 w-3.5" />
                    </button>
                  </div>
                </div>
              </SpotlightCard>
            </div>

            <p
              v-else
              class="rounded-[20px] border-2 border-dashed px-4 py-5 text-center font-mono text-xs font-bold transition-colors"
              :class="
                isOwner && dragOverTier === tier && draggingFromTier !== tier
                  ? 'border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] text-[var(--tier-ink)]'
                  : 'border-[var(--kr-outline)]/30 bg-[var(--kr-surface)]/75 text-[var(--tier-muted)]'
              "
            >
              {{
                isOwner && dragOverTier === tier && draggingFromTier !== tier
                  ? t('collectionDetail.dropHere', { tier })
                  : t('collectionDetail.tierEmpty')
              }}
            </p>
          </div>
        </ScrollReveal>
      </div>

      <!-- List Mode -->
      <template v-else>
        <div v-if="collection.entries?.length" class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          <ScrollReveal
            v-for="(entry, idx) in collection.entries"
            :key="entry.id"
            :y="18"
            :delay="Math.min(idx * 0.035, 0.2)"
            class="min-w-0"
          >
            <SpotlightCard
              clip-class="rounded-[24px]"
              class="card-poster group flex h-full min-w-0 flex-col justify-between gap-4 rounded-[24px] p-4"
            >
              <div class="flex min-w-0 items-start gap-3.5">
                <router-link
                  :to="itemRoute(entry.item)"
                  class="relative h-24 w-16 shrink-0 overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)]"
                >
                  <img
                    v-if="itemPoster(entry.item) && !brokenCovers[entry.item_id]"
                    :src="itemPoster(entry.item)"
                    :alt="entry.item.title"
                    loading="lazy"
                    class="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
                    @error="brokenCovers[entry.item_id] = true"
                  />
                  <div v-else class="bg-halftone flex h-full w-full items-center justify-center p-1 text-center">
                    <span class="font-display text-[9px] font-extrabold text-[var(--tier-ink)]/55">KOCKERS</span>
                  </div>
                </router-link>

                <div class="min-w-0 flex-1 space-y-1.5">
                  <div class="flex flex-wrap items-center justify-between gap-1.5">
                    <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-2.5 py-0.5 font-mono text-[10px] font-extrabold text-[var(--tier-contrast-ink)]">
                      #{{ idx + 1 }}
                    </span>
                    <span
                      v-if="itemCategory(entry.item)"
                      class="max-w-full truncate rounded-full border border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]"
                    >
                      {{ itemCategory(entry.item) }}
                    </span>
                  </div>

                  <router-link
                    :to="itemRoute(entry.item)"
                    class="block font-display text-lg font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere] hover:text-[var(--kr-crimson)]"
                  >
                    {{ entry.item.title }}
                  </router-link>
                </div>
              </div>

              <div class="flex flex-wrap items-center justify-between gap-2 border-t-2 border-dashed border-[var(--kr-outline)]/25 pt-3">
                <div class="flex items-center gap-2">
                  <template v-if="Number(entry.item.ratings_count || 0) > 0">
                    <img
                      :src="rankMetaFor(entry.item).gif"
                      :alt="rankMetaFor(entry.item).label"
                      class="medal-gif h-8 w-8 shrink-0 object-contain"
                    />
                    <span
                      class="rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-xs font-bold tabular-nums"
                      :style="{ backgroundColor: rankMetaFor(entry.item).bg, color: rankMetaFor(entry.item).text }"
                    >
                      {{ formatScore(entry.item.avg_result) }} {{ t('common.outOf25') }}
                    </span>
                  </template>
                  <span
                    v-else
                    class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]"
                  >
                    {{ t('common.openVote') }}
                  </span>
                </div>

                <button
                  v-if="isOwner"
                  type="button"
                  class="btn-street bg-[var(--kr-surface-soft)] px-3 py-1.5 text-xs text-[var(--kr-crimson)] hover:bg-[var(--kr-danger-bg)]"
                  @click="removeItem(entry.item_id)"
                >
                  <Trash2 class="h-3.5 w-3.5" />
                  <span>{{ t('collectionDetail.removeFromList') }}</span>
                </button>
              </div>
            </SpotlightCard>
          </ScrollReveal>
        </div>

        <div
          v-else
          class="card-poster bg-halftone flex flex-col items-center gap-2 p-10 text-center"
        >
          <Layers class="h-9 w-9 text-[var(--kr-crimson)]" />
          <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
            {{ t('collectionDetail.emptyListTitle') }}
          </h2>
          <p class="max-w-md text-sm font-medium text-[var(--tier-muted)]">
            {{ isOwner ? t('collectionDetail.emptyListOwner') : t('collectionDetail.emptyListGuest') }}
          </p>
        </div>
      </template>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ArrowLeft, Globe, GripVertical, Layers, Lock, Plus, Trash2 } from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { t, tp, translateSeededName } from '@/i18n';
import { formatScore, getRankMeta } from '@/utils/ranking';
import { safePathSegment } from '@/utils/urlSafety';
import ItemPicker from '@/components/ItemPicker.vue';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import KineticText from '@/components/fx/KineticText.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';

const TIERS = ['S', 'A', 'B', 'C', 'D'];
const TIER_STYLES = {
  S: { bg: '#FACC15', text: '#0B1536', tint: 'rgba(250, 204, 21, 0.14)' },
  A: { bg: '#32E05B', text: '#0B1536', tint: 'rgba(50, 224, 91, 0.13)' },
  B: { bg: '#38BDF8', text: '#0B1536', tint: 'rgba(56, 189, 248, 0.14)' },
  C: { bg: '#C084FC', text: '#0B1536', tint: 'rgba(192, 132, 252, 0.14)' },
  D: { bg: '#FF4D8D', text: '#0B1536', tint: 'rgba(255, 77, 141, 0.14)' },
};

const route = useRoute();
const router = useRouter();
const loading = ref(true);
const errorMsg = ref('');
const collection = ref(null);
const targetTier = ref('A');
const brokenCovers = reactive({});
const draggingItemId = ref(null);
const draggingFromTier = ref(null);
const dragOverTier = ref(null);

const isOwner = computed(
  () =>
    authStore.isAuth.value &&
    collection.value &&
    authStore.user.value?.id === collection.value.user_id
);

const existingItemIds = computed(() =>
  (collection.value?.entries || []).map((e) => e.item_id)
);

function entriesByTier(tier) {
  return (collection.value?.entries || []).filter(
    (e) => (e.tier_label || 'A').toUpperCase() === tier
  );
}

function itemPoster(item) {
  return resolveMediaUrl(item?.photo?.thumbnail_url || item?.photo?.url || '');
}

function itemCategory(item) {
  const cat = item?.category_name || item?.subcategory?.category?.name;
  const sub = item?.subcategory_name || item?.subcategory?.name;
  if (cat && sub && cat !== sub) return `${translateSeededName(cat)} · ${translateSeededName(sub)}`;
  if (cat) return translateSeededName(cat);
  if (sub) return translateSeededName(sub);
  return '';
}

function rankMetaFor(item) {
  return getRankMeta(item?.icon || item?.avg_result);
}

function itemRoute(item) {
  const catId = item?.category_id || item?.subcategory?.category_id || 'archive';
  const subId = item?.subcategory_id || item?.subcategory?.id || 'general';
  return `/categories/${safePathSegment(catId)}/${safePathSegment(subId)}/${safePathSegment(item.id)}/rate`;
}

async function loadCollection() {
  loading.value = true;
  errorMsg.value = '';
  try {
    const { data } = await api.get(`/collections/${safePathSegment(route.params.collection_id)}`);
    collection.value = data;
  } catch (err) {
    errorMsg.value = extractApiError(err, t('collectionDetail.notFound'));
  } finally {
    loading.value = false;
  }
}

async function onPickItem(item) {
  if (!item?.id) return;
  await addItem(item.id);
}

async function addItem(itemId) {
  try {
    const { data } = await api.post(`/collections/${safePathSegment(collection.value.id)}/items`, {
      item_id: itemId,
      tier_label: collection.value.kind === 'tierlist' ? targetTier.value : null,
      position: collection.value.entries.length,
    });
    collection.value = data;
    toast.success(t('toast.itemAdded'));
  } catch (err) {
    toast.error(extractApiError(err, t('collectionDetail.addError')));
  }
}

function onCardDragStart(entry, tier, event) {
  if (!isOwner.value) return;
  draggingItemId.value = entry.item_id;
  draggingFromTier.value = tier;
  if (event?.dataTransfer) {
    event.dataTransfer.effectAllowed = 'move';
    event.dataTransfer.setData('text/plain', String(entry.item_id));
  }
}

function onCardDragEnd() {
  draggingItemId.value = null;
  draggingFromTier.value = null;
  dragOverTier.value = null;
}

function onTierDragOver(tier, event) {
  if (!isOwner.value || !draggingItemId.value) return;
  if (event?.dataTransfer) {
    event.dataTransfer.dropEffect = 'move';
  }
  dragOverTier.value = tier;
}

function onTierDragLeave(tier, event) {
  if (dragOverTier.value !== tier) return;
  const related = event?.relatedTarget;
  if (related && event.currentTarget?.contains(related)) return;
  dragOverTier.value = null;
}

async function onTierDrop(tier) {
  const itemId = draggingItemId.value;
  const fromTier = draggingFromTier.value;
  onCardDragEnd();
  if (!isOwner.value || !itemId || fromTier === tier) return;
  await updateTier(itemId, tier);
}

async function updateTier(itemId, tier) {
  const entry = (collection.value?.entries || []).find((e) => e.item_id === itemId);
  const prevTier = entry?.tier_label || 'A';
  if (entry) entry.tier_label = tier;
  try {
    const { data } = await api.patch(
      `/collections/${safePathSegment(collection.value.id)}/items/${safePathSegment(itemId)}`,
      { tier_label: tier }
    );
    collection.value = data;
  } catch (err) {
    if (entry) entry.tier_label = prevTier;
    toast.error(extractApiError(err, t('collectionDetail.tierUpdateError')));
  }
}

async function removeItem(itemId) {
  try {
    await api.delete(`/collections/${safePathSegment(collection.value.id)}/items/${safePathSegment(itemId)}`);
    collection.value.entries = collection.value.entries.filter(
      (e) => e.item_id !== itemId
    );
  } catch (err) {
    toast.error(extractApiError(err, t('collectionDetail.removeError')));
  }
}

async function toggleVisibility() {
  try {
    const { data } = await api.patch(`/collections/${safePathSegment(collection.value.id)}`, {
      is_public: !collection.value.is_public,
    });
    collection.value = data;
    toast.success(data.is_public ? t('toast.collectionMadePublic') : t('toast.collectionMadePrivate'));
  } catch (err) {
    toast.error(extractApiError(err, t('collectionDetail.visibilityError')));
  }
}

async function deleteCollection() {
  try {
    await api.delete(`/collections/${safePathSegment(collection.value.id)}`);
    toast.success(t('toast.collectionDeleted'));
    router.push('/collections');
  } catch (err) {
    toast.error(extractApiError(err, t('collectionDetail.deleteError')));
  }
}

onMounted(loadCollection);
</script>
