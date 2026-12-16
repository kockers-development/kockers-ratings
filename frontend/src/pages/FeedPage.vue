<template>
  <section class="mx-auto max-w-7xl px-5 py-10 sm:px-8 sm:py-14 lg:px-10">
    <!-- Zine Editorial Header -->
    <div class="relative overflow-hidden rounded-[28px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[5px_5px_0px_var(--kr-shadow)] sm:p-8">
      <div class="bg-halftone pointer-events-none absolute inset-0 opacity-35" aria-hidden="true" />
      <span
        class="pointer-events-none absolute right-6 top-1/2 z-0 -translate-y-1/2 select-none font-display text-[5.5rem] font-extrabold leading-none tracking-tighter text-[var(--tier-ink)] opacity-[0.06] dark:opacity-[0.09] sm:right-10 sm:text-[8.5rem]"
        aria-hidden="true"
      >
        {{ t('feed.watermark') }}
      </span>
      <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
      <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />

      <div class="relative z-10 flex flex-wrap items-end justify-between gap-5">
        <div class="min-w-0">
          <div class="flex flex-wrap items-center gap-2">
            <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
              {{ t('feed.badge') }}
            </span>
          </div>
          <div class="mt-3 inline-flex max-w-full flex-col items-start">
            <KineticText
              :text="t('feed.title')"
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
          <p class="mt-2.5 max-w-xl text-sm font-medium leading-relaxed text-[var(--tier-muted)] sm:text-base">
            {{ t('feed.subtitle') }}
          </p>
        </div>

        <router-link
          to="/collections"
          class="btn-street bg-[var(--kr-surface)] px-5 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
        >
          <span>{{ t('feed.toCollections') }}</span>
          <ArrowRight class="h-4 w-4" />
        </router-link>
      </div>
    </div>

    <!-- Guest Gate -->
    <div
      v-if="!authStore.isAuth.value"
      class="card-poster bg-halftone mx-auto mt-10 max-w-xl p-8 text-center sm:p-12"
    >
      <Rss class="mx-auto h-10 w-10 text-[var(--kr-crimson)]" />
      <h2 class="mt-3 font-display text-2xl font-extrabold text-[var(--tier-ink)]">
        {{ t('feed.guestTitle') }}
      </h2>
      <p class="mt-2 text-sm font-medium text-[var(--tier-muted)]">
        {{ t('feed.guestDesc') }}
      </p>
      <div class="mt-6 flex flex-wrap justify-center gap-3">
        <router-link
          to="/login"
          class="btn-street bg-[var(--tier-accent)] px-6 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
        >
          {{ t('nav.signIn') }}
        </router-link>
        <router-link
          to="/registration"
          class="btn-street bg-[var(--kr-surface)] px-6 py-3 text-sm text-[var(--tier-ink)] hover:bg-[var(--kr-surface-soft)]"
        >
          {{ t('nav.signUp') }}
        </router-link>
      </div>
    </div>

    <!-- Loading Skeletons -->
    <div v-else-if="loading" class="mt-10 space-y-4">
      <div
        v-for="n in 4"
        :key="n"
        class="flex h-40 animate-pulse items-center gap-5 rounded-[26px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] p-5"
      >
        <div class="h-full w-24 shrink-0 rounded-[20px] bg-[var(--kr-skeleton)]" />
        <div class="min-w-0 flex-1 space-y-3">
          <div class="h-4 w-40 rounded-full bg-[var(--kr-skeleton)]" />
          <div class="h-6 w-2/3 rounded-full bg-[var(--kr-skeleton)]" />
          <div class="h-4 w-1/2 rounded-full bg-[var(--kr-skeleton)]" />
        </div>
      </div>
    </div>

    <!-- Empty Feed -->
    <div
      v-else-if="!feed.length"
      class="card-poster bg-halftone relative mt-10 flex flex-col items-center gap-3 p-12 text-center"
    >
      <Rss class="h-10 w-10 text-[var(--kr-crimson)]" />
      <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
        {{ t('feed.emptyTitle') }}
      </h2>
      <p class="max-w-md text-sm font-medium text-[var(--tier-muted)]">
        {{ t('feed.emptyDesc') }}
      </p>
      <router-link
        to="/search"
        class="btn-street mt-2 bg-[var(--tier-accent)] px-5 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
      >
        {{ t('feed.findObjects') }}
      </router-link>
      <div
        class="pointer-events-none mt-4 max-w-full text-[var(--tier-ink)] opacity-50 sm:absolute sm:bottom-4 sm:right-5 sm:mt-0"
        aria-hidden="true"
      >
        <GraffitiArt kind="stencil-stamp" />
      </div>
    </div>

    <!-- Feed Items -->
    <div v-else class="mt-10 space-y-5">
      <ScrollReveal
        v-for="(r, idx) in feed"
        :key="r.id"
        :y="18"
        :delay="Math.min(idx * 0.04, 0.24)"
      >
        <SpotlightCard
          as="article"
          clip-class="rounded-[26px]"
          class="card-poster group flex flex-col gap-5 rounded-[26px] p-5 sm:flex-row sm:items-start"
        >
          <!-- Item Poster -->
          <router-link
            v-if="r.item"
            :to="itemRoute(r.item)"
            class="h-36 w-24 shrink-0 self-start overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] shadow-[3px_3px_0px_var(--kr-shadow)]"
          >
            <img
              v-if="itemPoster(r.item) && !brokenImages[r.id]"
              :src="itemPoster(r.item)"
              :alt="r.item.title"
              loading="lazy"
              class="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
              @error="brokenImages[r.id] = true"
            />
            <div v-else class="bg-halftone flex h-full w-full flex-col items-center justify-center p-2 text-center">
              <span class="font-display text-xs font-extrabold tracking-tight text-[var(--tier-ink)]/55">
                KOCKERS
              </span>
            </div>
          </router-link>

          <div class="min-w-0 flex-1 space-y-2.5">
            <div class="flex flex-wrap items-center justify-between gap-2.5">
              <div class="flex flex-wrap items-center gap-2">
                <router-link
                  :to="`/u/${safePathSegment(r.user.username)}`"
                  class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3.5 py-0.5 font-mono text-xs font-bold text-[var(--tier-ink)] transition-colors hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                >
                  @{{ r.user.username }}
                </router-link>
                <span class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                  {{ formatDate(r.created_at) || t('common.justNow') }}
                </span>
              </div>

              <!-- 3D Medal + Rank-Colored Score Badge -->
              <div class="flex shrink-0 items-center gap-2">
                <img
                  :src="rankMetaFor(r).gif"
                  :alt="rankMetaFor(r).label"
                  class="medal-gif h-9 w-9 shrink-0 object-contain"
                />
                <span
                  class="rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-0.5 font-mono text-xs font-extrabold tabular-nums shadow-[2px_2px_0px_var(--kr-shadow)]"
                  :style="{ backgroundColor: rankMetaFor(r).bg, color: rankMetaFor(r).text }"
                >
                  {{ formatScore(r.result) }} · {{ rankMetaFor(r).label }}
                </span>
              </div>
            </div>

            <router-link
              v-if="r.item"
              :to="itemRoute(r.item)"
              class="block font-display text-2xl font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere] hover:text-[var(--kr-crimson)]"
            >
              {{ r.item.title }}
            </router-link>

            <p
              v-if="previewText(r.description)"
              class="line-clamp-3 text-sm font-medium leading-relaxed text-[var(--tier-muted)] [overflow-wrap:anywhere]"
            >
              {{ previewText(r.description) }}
            </p>

            <div class="flex flex-wrap items-center justify-between gap-2 pt-1">
              <router-link
                :to="`/share/rating/${safePathSegment(r.id)}`"
                class="inline-flex items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3.5 py-1 font-mono text-xs font-bold text-[var(--tier-ink)] transition-colors hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
              >
                <span>{{ t('feed.discussAndShare') }}</span>
                <ArrowUpRight class="h-3.5 w-3.5" />
              </router-link>
            </div>
          </div>
        </SpotlightCard>
      </ScrollReveal>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue';
import { ArrowRight, ArrowUpRight, Rss } from 'lucide-vue-next';
import api, { resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { formatDate, t } from '@/i18n';
import { formatScore, getRankMeta } from '@/utils/ranking';
import { markdownToPreviewText } from '@/utils/markdown';
import { safePathSegment } from '@/utils/urlSafety';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import KineticText from '@/components/fx/KineticText.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';

const loading = ref(true);
const feed = ref([]);
const brokenImages = reactive({});

function itemPoster(item) {
  return resolveMediaUrl(item?.photo?.thumbnail_url || item?.photo?.url || '');
}

function itemRoute(item) {
  const catId = item?.category_id || 'archive';
  const subId = item?.subcategory_id || 'general';
  return `/categories/${safePathSegment(catId)}/${safePathSegment(subId)}/${safePathSegment(item.id)}/rate`;
}

function rankMetaFor(rating) {
  return getRankMeta(rating?.icon || rating?.result);
}

function previewText(desc) {
  return markdownToPreviewText(desc || '');
}

async function loadFeed() {
  if (!authStore.isAuth.value) {
    loading.value = false;
    return;
  }
  loading.value = true;
  try {
    const { data } = await api.get('/feed');
    feed.value = data || [];
  } catch {
    feed.value = [];
  } finally {
    loading.value = false;
  }
}

onMounted(loadFeed);
</script>
