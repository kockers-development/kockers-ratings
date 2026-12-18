<template>
  <section class="mx-auto max-w-7xl px-5 py-10 sm:px-8 sm:py-14 lg:px-10">
    <!-- Loading Skeletons -->
    <div v-if="loading" class="space-y-8">
      <div class="h-44 animate-pulse rounded-[28px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)]" />
      <div class="h-72 animate-pulse rounded-[28px] border-2 border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)]" />
    </div>

    <!-- Error State -->
    <div v-else-if="errorMsg" class="card-poster bg-[var(--kr-danger-bg)] p-10 text-center">
      <p class="font-display text-2xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
        {{ errorMsg }}
      </p>
      <router-link
        to="/"
        class="btn-street mt-5 inline-flex bg-[var(--tier-accent)] px-6 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
      >
        {{ t('sharedRating.backHome') }}
      </router-link>
    </div>

    <div v-else-if="rating" class="space-y-8">
      <!-- Zine Editorial Header -->
      <div class="relative overflow-hidden rounded-[28px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[5px_5px_0px_var(--kr-shadow)] sm:p-8">
        <div class="bg-halftone pointer-events-none absolute inset-0 opacity-35" aria-hidden="true" />
        <span
          class="pointer-events-none absolute right-6 top-1/2 z-0 -translate-y-1/2 select-none font-display text-[5.5rem] font-extrabold leading-none tracking-tighter text-[var(--tier-ink)] opacity-[0.06] dark:opacity-[0.09] sm:right-10 sm:text-[8.5rem]"
          aria-hidden="true"
        >
          {{ t('sharedRating.watermark') }}
        </span>
        <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
        <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />

        <div class="relative z-10 flex flex-wrap items-end justify-between gap-5">
          <div class="min-w-0">
            <div class="flex flex-wrap items-center gap-2">
              <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
                {{ t('sharedRating.badge') }}
              </span>
              <router-link
                :to="`/u/${safePathSegment(rating.user.username)}`"
                class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-0.5 font-mono text-xs font-bold text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
              >
                @{{ rating.user.username }}
              </router-link>
            </div>
            <div class="mt-3 inline-flex max-w-full flex-col items-start">
              <KineticText
                :text="rating.item?.title || t('sharedRating.fallbackTitle')"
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
          </div>

          <div class="flex flex-wrap items-center gap-2.5">
            <button
              type="button"
              class="btn-street bg-[var(--tier-accent)] px-4 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
              @click="copyLink"
            >
              <Share2 class="h-4 w-4" />
              <span>{{ t('sharedRating.copyOgLink') }}</span>
            </button>
            <a
              :href="ogImageUrl"
              :download="`kockers-rating-${rating.id}.png`"
              class="btn-street bg-[var(--kr-surface)] px-4 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
            >
              <Download class="h-4 w-4" />
              <span>{{ t('sharedRating.downloadPng') }}</span>
            </a>
            <router-link
              v-if="rating.item"
              :to="itemRoute"
              class="btn-street bg-[var(--kr-surface)] px-4 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
            >
              <span>{{ t('sharedRating.goToItem') }}</span>
              <ArrowUpRight class="h-4 w-4" />
            </router-link>
          </div>
        </div>
      </div>

      <!-- Main Rating Breakdown + Poster + 3D Medal -->
      <ScrollReveal :y="18">
        <div class="card-poster rounded-[28px] p-6 sm:p-8">
          <div class="flex flex-col gap-7 lg:flex-row">
            <!-- Poster -->
            <div class="mx-auto w-44 shrink-0 sm:w-48 lg:mx-0">
              <div class="aspect-[3/4] w-full overflow-hidden rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] shadow-[4px_4px_0px_var(--kr-shadow)]">
                <img
                  v-if="coverUrl && !coverFailed"
                  :src="coverUrl"
                  :alt="rating.item?.title || t('sharedRating.fallbackTitle')"
                  class="h-full w-full object-cover"
                  @error="coverFailed = true"
                />
                <div v-else class="bg-halftone flex h-full w-full flex-col items-center justify-center p-4 text-center">
                  <span class="font-display text-lg font-extrabold text-[var(--tier-ink)]/55">KOCKERS</span>
                  <span class="mt-1 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[9px] font-bold uppercase text-[var(--tier-muted)]">
                    {{ t('common.noCover') }}
                  </span>
                </div>
              </div>
            </div>

            <!-- Verdict Body -->
            <div class="min-w-0 flex-1 space-y-4">
              <div class="flex flex-wrap items-center justify-between gap-3">
                <div class="flex items-center gap-3">
                  <div class="relative flex h-16 w-16 shrink-0 items-center justify-center">
                    <img
                      :src="rankMeta.svg"
                      alt=""
                      aria-hidden="true"
                      class="animate-spin-slow absolute inset-0 h-full w-full object-contain drop-shadow-[2px_2px_0px_var(--kr-shadow)]"
                    />
                    <img
                      :src="rankMeta.gif"
                      :alt="rankMeta.label"
                      class="medal-gif relative z-10 h-14 w-14 object-contain"
                    />
                  </div>
                  <div>
                    <span
                      class="inline-block rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-0.5 font-mono text-xs font-extrabold uppercase shadow-[2px_2px_0px_var(--kr-shadow)]"
                      :style="{ backgroundColor: rankMeta.bg, color: rankMeta.text }"
                    >
                      {{ formatScore(rating.result) }} {{ t('common.outOf25') }} · {{ rankMeta.label }}
                    </span>
                    <p class="mt-1 font-mono text-xs font-bold text-[var(--tier-muted)]">
                      {{ formatDate(rating.created_at) }}
                    </p>
                  </div>
                </div>
              </div>

              <!-- Criteria Badges -->
              <div class="flex flex-wrap gap-2">
                <span
                  v-for="cfg in visibleCriteria"
                  :key="cfg.key"
                  class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-1 font-mono text-xs font-bold text-[var(--tier-ink)]"
                >
                  {{ cfg.label }}: {{ hasCriterionScore(cfg.key) ? `${rating[cfg.key]}/${cfg.max}` : t('rate.naShort') }}
                </span>
              </div>

              <!-- Safe Markdown Review -->
              <div
                v-if="rating.description"
                class="md-prose rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-5 text-sm text-[var(--tier-ink)]"
                v-html="renderMarkdown(rating.description)"
              />
            </div>
          </div>
        </div>
      </ScrollReveal>

      <!-- OG Preview Deck + Discussion -->
      <div class="grid gap-6 lg:grid-cols-12">
        <!-- OG Preview -->
        <ScrollReveal :y="18" class="min-w-0 lg:col-span-6">
          <div class="card-zine-deck relative overflow-hidden p-6">
            <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
            <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />
            <div class="mb-3 flex flex-wrap items-center justify-between gap-2">
              <p class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                {{ t('sharedRating.ogPreviewTitle') }}
              </p>
              <a
                :href="ogImageUrl"
                :download="`kockers-rating-${rating.id}.png`"
                class="inline-flex items-center gap-1 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-1 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
              >
                <Download class="h-3 w-3" />
                <span>PNG</span>
              </a>
            </div>
            <img
              :src="ogImageUrl"
              :alt="t('sharedRating.ogPreviewTitle')"
              class="w-full rounded-[20px] border-2 border-[var(--kr-outline)]"
            />
          </div>
        </ScrollReveal>

        <!-- Discussion Comments -->
        <ScrollReveal :y="18" :delay="0.06" class="min-w-0 lg:col-span-6">
          <div class="card-poster flex h-full flex-col rounded-[26px] p-6">
            <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
              {{ t('sharedRating.discussionTitle', { count: comments.length }) }}
            </h2>

            <div v-if="authStore.isAuth.value" class="mt-4 flex flex-wrap gap-2 sm:flex-nowrap">
              <input
                v-model.trim="newComment"
                type="text"
                maxlength="1000"
                :placeholder="t('sharedRating.commentPlaceholder')"
                class="input-street min-w-0 flex-1"
                @keydown.enter="postComment"
              />
              <button
                type="button"
                :disabled="!newComment || posting"
                class="btn-street bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                @click="postComment"
              >
                {{ t('sharedRating.sendBtn') }}
              </button>
            </div>

            <div class="mt-4 flex-1 space-y-2.5">
              <div
                v-for="c in comments"
                :key="c.id"
                class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3.5"
              >
                <div class="flex items-center justify-between gap-2">
                  <router-link
                    :to="`/u/${safePathSegment(c.user.username)}`"
                    class="font-mono text-xs font-bold text-[var(--tier-ink)] hover:underline"
                  >
                    @{{ c.user.username }}
                  </router-link>
                  <button
                    v-if="canDeleteComment(c)"
                    type="button"
                    class="cursor-pointer font-mono text-[11px] font-bold text-[var(--kr-crimson)] hover:underline"
                    @click="deleteComment(c.id)"
                  >
                    {{ t('common.delete') }}
                  </button>
                </div>
                <p class="mt-1 text-sm font-medium text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ c.content }}
                </p>
              </div>

              <div
                v-if="!comments.length"
                class="bg-halftone rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/30 p-6 text-center text-sm font-medium text-[var(--tier-muted)]"
              >
                {{ t('sharedRating.noComments') }}
              </div>
            </div>
          </div>
        </ScrollReveal>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { useRoute } from 'vue-router';
import { ArrowUpRight, Download, Share2 } from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { formatDate, t } from '@/i18n';
import { formatScore, getCriteriaConfigForCategory, getRankMeta } from '@/utils/ranking';
import { renderMarkdown } from '@/utils/markdown';
import { isValidEntityId, safePathSegment } from '@/utils/urlSafety';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import KineticText from '@/components/fx/KineticText.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';

const route = useRoute();
const loading = ref(true);
const errorMsg = ref('');
const rating = ref(null);
const comments = ref([]);
const newComment = ref('');
const posting = ref(false);
const coverFailed = ref(false);

const resolvedCategory = computed(() => rating.value?.item?.subcategory?.category || null);
const criteriaList = computed(() => getCriteriaConfigForCategory(resolvedCategory.value));

function hasCriterionScore(key) {
  const val = rating.value?.[key];
  return val !== null && val !== undefined && Number(val) > 0;
}

const visibleCriteria = computed(() => {
  if (resolvedCategory.value?.rubric_preset) {
    return criteriaList.value;
  }
  const scored = criteriaList.value.filter((cfg) => hasCriterionScore(cfg.key));
  return scored.length > 0 ? scored : criteriaList.value;
});

const coverUrl = computed(() =>
  resolveMediaUrl(rating.value?.item?.photo?.thumbnail_url || rating.value?.item?.photo?.url || '')
);

const rankMeta = computed(() =>
  getRankMeta(rating.value?.icon || rating.value?.result)
);

const ogImageUrl = computed(() =>
  rating.value ? `/api/v1/og/rating/${safePathSegment(rating.value.id)}.png` : ''
);

const itemRoute = computed(() => {
  const it = rating.value?.item;
  if (!it) return '/categories';
  return `/categories/${safePathSegment(it.category_id || 'archive')}/${safePathSegment(it.subcategory_id || 'general')}/${safePathSegment(it.id)}/rate`;
});

function canDeleteComment(c) {
  if (!authStore.isAuth.value) return false;
  const u = authStore.user.value;
  return u.id === c.user_id || u.role === 'admin' || u.role === 'moderator';
}

async function loadData() {
  loading.value = true;
  errorMsg.value = '';
  coverFailed.value = false;
  const ratingId = String(route.params.rating_id ?? '').trim();
  if (!isValidEntityId(ratingId)) {
    errorMsg.value = t('sharedRating.notFound');
    loading.value = false;
    return;
  }
  const encodedId = safePathSegment(ratingId);
  try {
    const [rRes, cRes] = await Promise.all([
      api.get(`/ratings/${encodedId}`),
      api.get(`/ratings/${encodedId}/comments`),
    ]);
    rating.value = rRes.data;
    comments.value = cRes.data || [];
  } catch (err) {
    errorMsg.value = extractApiError(err, t('sharedRating.notFound'));
  } finally {
    loading.value = false;
  }
}

async function postComment() {
  if (!newComment.value) return;
  const ratingId = String(route.params.rating_id ?? '').trim();
  if (!isValidEntityId(ratingId)) {
    toast.error(t('sharedRating.commentAddError'));
    return;
  }
  posting.value = true;
  try {
    const { data } = await api.post(`/ratings/${safePathSegment(ratingId)}/comments`, {
      content: newComment.value,
    });
    comments.value.push(data);
    newComment.value = '';
    toast.success(t('toast.commentAdded'));
  } catch (err) {
    toast.error(extractApiError(err, t('sharedRating.commentAddError')));
  } finally {
    posting.value = false;
  }
}

async function deleteComment(id) {
  try {
    await api.delete(`/comments/${safePathSegment(id)}`);
    comments.value = comments.value.filter((c) => c.id !== id);
    toast.info(t('toast.commentDeleted'));
  } catch (err) {
    toast.error(extractApiError(err, t('sharedRating.commentDeleteError')));
  }
}

async function copyLink() {
  const url = `${window.location.origin}/share/rating/${safePathSegment(rating.value.id)}`;
  try {
    await navigator.clipboard.writeText(url);
    toast.success(t('toast.ratingShareCopied'));
  } catch {
    toast.info(url);
  }
}

onMounted(loadData);
</script>
