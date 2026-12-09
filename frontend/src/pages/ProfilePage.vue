<template>
  <section class="mx-auto max-w-7xl px-5 py-12 sm:px-8 sm:py-16 lg:px-10">
    <!-- Loading -->
    <div v-if="loading" class="space-y-8">
      <div class="h-48 animate-pulse rounded-[24px] border-2 border-[#240A07]/20 bg-[#FAF3EE]" />
      <div class="grid gap-6 sm:grid-cols-3">
        <div v-for="n in 3" :key="n" class="h-28 animate-pulse rounded-[24px] bg-[#FAF3EE]" />
      </div>
    </div>

    <!-- Error -->
    <div v-else-if="errorMsg" class="card-poster bg-[#FBE2DF] p-10 text-center">
      <h1 class="font-display text-2xl font-extrabold text-[#240A07]">Could Not Load Profile</h1>
      <p class="mt-2 text-sm text-[#4E140E] [overflow-wrap:anywhere]">{{ errorMsg }}</p>
      <button type="button" class="btn-street mt-4 bg-[#FFFBFB] px-6 py-2.5 text-sm text-[#240A07]" @click="fetchProfile">
        Retry
      </button>
    </div>

    <template v-else-if="profile">
      <!-- ZineFoil Collectible Critic Pass -->
      <div class="card-tier card-tier-diamond relative flex flex-row overflow-visible">
        <div
          class="street-tape pointer-events-none absolute -top-2.5 left-10 z-20 h-5 w-24 -rotate-2 rounded-full"
          aria-hidden="true"
        />
        <svg
          class="animate-sparkle pointer-events-none absolute -right-3 -top-3 z-30 h-8 w-8 drop-shadow-[2px_2px_0px_#240A07]"
          viewBox="0 0 32 32"
          aria-hidden="true"
        >
          <path
            d="M16 1 C17.2 10.5 21.5 14.8 31 16 C21.5 17.2 17.2 21.5 16 31 C14.8 21.5 10.5 17.2 1 16 C10.5 14.8 14.8 10.5 16 1 Z"
            fill="#9CF7F1"
            stroke="#240A07"
            stroke-width="1.6"
            stroke-linejoin="round"
          />
        </svg>

        <div class="relative min-w-0 flex-1 overflow-hidden rounded-[22px] p-6 sm:rounded-r-none sm:p-9">
          <div class="foil-glitter-light pointer-events-none absolute inset-0 opacity-35" aria-hidden="true" />

          <div class="relative z-10 flex flex-wrap items-center justify-between gap-6">
            <div class="flex min-w-0 max-w-full items-center gap-5">
              <img
                :src="defaultAvatar"
                alt="Profile avatar"
                class="h-20 w-20 shrink-0 rounded-full border-2 border-[#240A07] bg-[#FFFBFB] object-cover shadow-[4px_4px_0px_#240A07]"
              />
              <div class="min-w-0 flex-1">
                <span class="inline-block rounded-full border border-[#240A07] bg-[#A3D842] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[#240A07]">
                  MEMBER PROFILE
                </span>
                <h1 class="mt-2 font-display text-3xl font-extrabold text-[#FFFBFB] [overflow-wrap:anywhere] sm:text-4xl">
                  {{ profile.user?.username }}
                </h1>
                <p class="mt-0.5 font-mono text-xs font-bold text-[#A4FBF4] [overflow-wrap:anywhere]">
                  {{ profile.user?.email }}
                </p>
              </div>
            </div>

            <button
              type="button"
              :disabled="loggingOut"
              class="btn-street bg-[#FFFBFB] px-5 py-3 text-sm text-[#A8362C] hover:bg-[#FBE2DF]"
              @click="handleLogout"
            >
              <LogOut class="h-4 w-4" />
              <span>{{ loggingOut ? 'Signing Out...' : 'Logout' }}</span>
            </button>
          </div>

          <!-- 3 Stat Stamps -->
          <div class="relative z-10 mt-8 grid gap-4 sm:grid-cols-3">
            <div class="rounded-2xl border-2 border-[#240A07] bg-[#FFFBFB] p-4 sm:p-5 shadow-[3px_3px_0px_#240A07]">
              <p class="font-mono text-[11px] font-bold uppercase text-[#4E140E]">VERDICTS GIVEN</p>
              <p class="mt-1 font-mono text-3xl font-bold text-[#240A07]">
                {{ profile.stats?.ratings_count ?? 0 }}
              </p>
            </div>
            <div class="rounded-2xl border-2 border-[#240A07] bg-[#FFFBFB] p-4 sm:p-5 shadow-[3px_3px_0px_#240A07]">
              <p class="font-mono text-[11px] font-bold uppercase text-[#4E140E]">AVG SCORE GIVEN</p>
              <p class="mt-1 font-mono text-3xl font-bold text-[#240A07]">
                {{ formatScore(profile.stats?.avg_score_given) }}
              </p>
            </div>
            <div class="rounded-2xl border-2 border-[#240A07] bg-[#FFFBFB] p-4 sm:p-5 shadow-[3px_3px_0px_#240A07]">
              <p class="font-mono text-[11px] font-bold uppercase text-[#4E140E]">SAVED FAVORITES</p>
              <p class="mt-1 font-mono text-3xl font-bold text-[#240A07]">
                {{ profile.stats?.favorites_count ?? 0 }}
              </p>
            </div>
          </div>
        </div>

        <!-- Vertical Collectible Foil Spine -->
        <div
          class="foil-sheen foil-spine-diamond relative hidden w-10 shrink-0 flex-col items-center justify-between overflow-hidden rounded-r-[22px] border-l-2 border-[#240A07] py-6 select-none sm:flex"
          aria-hidden="true"
        >
          <div class="flex flex-col items-center gap-3">
            <span class="font-display text-xs font-extrabold leading-none">K</span>
            <span class="writing-vertical font-mono text-[10px] font-bold uppercase tracking-[0.24em]">
              KOCKERS // ID
            </span>
          </div>
          <span class="writing-vertical font-mono text-[10px] font-bold">
            ID
          </span>
        </div>
      </div>

      <!-- My Ratings Wall -->
      <section class="mt-16">
        <div class="flex items-center justify-between border-b-2 border-[#240A07] pb-4">
          <h2 class="font-display text-2xl font-extrabold text-[#240A07] sm:text-3xl">
            My Verdicts ({{ ratings.length }})
          </h2>
          <router-link to="/categories" class="font-mono text-xs font-bold uppercase text-[#A8362C] hover:underline">
            Rate Something New
          </router-link>
        </div>

        <div v-if="ratings.length > 0" class="mt-7 grid gap-6 md:grid-cols-2">
          <article
            v-for="r in ratings"
            :key="r.id"
            class="card-poster flex min-w-0 flex-col justify-between gap-4 overflow-hidden p-5"
          >
            <div class="flex min-w-0 items-start justify-between gap-3">
              <div class="min-w-0">
                <router-link
                  :to="ratingItemRoute(r)"
                  class="block truncate font-display text-xl font-extrabold text-[#240A07] hover:text-[#A8362C] hover:underline"
                >
                  {{ r.item?.title || `Object #${String(r.item_id).slice(0, 8)}` }}
                </router-link>
                <p class="mt-0.5 font-mono text-[11px] text-[#4E140E]">
                  {{ formatDate(r.created_at) }}
                </p>
              </div>

              <div class="flex shrink-0 items-center gap-2.5">
                <img
                  :src="getRankMeta(r.icon || r.result).gif"
                  :alt="getRankMeta(r.icon || r.result).label"
                  class="medal-gif h-11 w-11 shrink-0 object-contain"
                />
                <div
                  class="inline-flex flex-col items-end rounded-full border-2 border-[#240A07] px-3.5 py-1 shadow-[2px_2px_0px_#240A07]"
                  :style="{
                    backgroundColor: getRankMeta(r.icon || r.result).bg,
                    color: getRankMeta(r.icon || r.result).text,
                  }"
                >
                  <span class="font-mono text-[9px] font-bold uppercase leading-none opacity-85">
                    {{ getRankMeta(r.icon || r.result).label }}
                  </span>
                  <span class="font-mono text-sm font-bold leading-tight">{{ formatScore(r.result) }}</span>
                </div>

                <button
                  type="button"
                  :disabled="deletingId === r.id"
                  class="btn-street bg-[#FBE2DF] p-2 text-[#A8362C]"
                  aria-label="Delete rating"
                  @click="deleteRating(r.id)"
                >
                  <Trash2 class="h-4 w-4" />
                </button>
              </div>
            </div>

            <div v-if="r.description" class="min-w-0">
              <p class="line-clamp-3 text-sm font-medium leading-relaxed text-[#240A07] [overflow-wrap:anywhere]">
                {{ markdownToPreviewText(r.description) }}
              </p>
              <button
                type="button"
                class="mt-2 inline-flex items-center gap-1.5 rounded-full border border-[#240A07]/30 bg-[#FAF3EE] px-3 py-1 font-mono text-[10px] font-bold uppercase tracking-wider text-[#240A07] transition-colors hover:border-[#240A07] hover:bg-[#A3D842]"
                @click="activeReview = r"
              >
                <Maximize2 class="h-3 w-3" />
                <span>{{ isExpandableReview(r.description) ? 'Read full review' : 'Open review' }}</span>
              </button>
            </div>

            <div class="flex flex-wrap gap-1.5">
              <span
                v-for="cfg in CRITERIA_CONFIG"
                :key="cfg.key"
                class="rounded-full border border-[#240A07]/20 bg-[#FAF3EE] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[#4E140E]"
              >
                {{ cfg.label }} {{ r[cfg.key] }}/{{ cfg.max }}
              </span>
            </div>
          </article>
        </div>

        <div v-else class="card-poster bg-halftone mt-6 p-10 text-center">
          <p class="font-display text-xl font-extrabold text-[#240A07]">No Ratings Yet</p>
          <p class="mt-1 text-sm text-[#4E140E]">Explore the catalog and submit your first rating.</p>
        </div>
      </section>

      <!-- Saved Favorites Grid -->
      <section class="mt-16">
        <div class="flex items-center justify-between border-b-2 border-[#240A07] pb-4">
          <h2 class="font-display text-2xl font-extrabold text-[#240A07] sm:text-3xl">
            Saved Favorites ({{ favorites.length }})
          </h2>
          <router-link to="/favorites" class="font-mono text-xs font-bold uppercase text-[#A8362C] hover:underline">
            View All Favorites
          </router-link>
        </div>

        <div v-if="favorites.length > 0" class="mt-8 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4">
          <ItemCard
            v-for="fav in favorites"
            :key="fav.id"
            :item="fav"
            :show-favorite="true"
            :favorited="true"
            @toggle-favorite="unfavoriteFromProfile"
          />
        </div>

        <div v-else class="card-poster bg-halftone mt-6 p-10 text-center">
          <p class="font-display text-xl font-extrabold text-[#240A07]">No Favorites Pinned</p>
          <p class="mt-1 text-sm text-[#4E140E]">Hit Save on any object page to bookmark it here.</p>
        </div>
      </section>
    </template>

    <!-- Full Markdown Review Modal styled to Reviewer's Tier -->
    <ReviewModal
      :open="Boolean(activeReview)"
      :rating="activeReview"
      :item-title="activeReview?.item?.title || ''"
      :fallback-author="profile?.user?.username || 'Anonymous'"
      @close="activeReview = null"
    />
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import { LogOut, Maximize2, Trash2 } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { CRITERIA_CONFIG, formatScore, getRankMeta } from '@/utils/ranking';
import { isExpandableReview, markdownToPreviewText } from '@/utils/markdown';
import defaultAvatar from '@/assets/default-profile.png';
import ItemCard from '@/components/ItemCard.vue';
import ReviewModal from '@/components/ReviewModal.vue';

const router = useRouter();
const profile = ref(null);
const loading = ref(true);
const errorMsg = ref('');
const loggingOut = ref(false);
const deletingId = ref('');
const activeReview = ref(null);

const ratings = computed(() => profile.value?.ratings || []);
const favorites = computed(() => profile.value?.favorites || []);

function ratingItemRoute(r) {
  const catId =
    r.item?.category_id ||
    r.item?.subcategory?.category_id ||
    r.item?.subcategory?.category?.id ||
    'archive';
  const subId = r.item?.subcategory_id || r.item?.subcategory?.id || 'general';
  return `/categories/${catId}/${subId}/${r.item_id}/rate`;
}

function formatDate(iso) {
  if (!iso) return '';
  try {
    return new Date(iso).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  } catch {
    return '';
  }
}

async function fetchProfile() {
  loading.value = true;
  errorMsg.value = '';
  try {
    const { data } = await api.get('/auth/profile');
    profile.value = data;
  } catch (err) {
    errorMsg.value = extractApiError(err, 'Unable to load profile.');
  } finally {
    loading.value = false;
  }
}

async function deleteRating(id) {
  deletingId.value = id;
  try {
    await api.delete(`/ratings/${id}`);
    toast.info('Rating deleted.');
    await fetchProfile();
  } catch (err) {
    toast.error(extractApiError(err, 'Failed to delete rating.'));
  } finally {
    deletingId.value = '';
  }
}

async function unfavoriteFromProfile(item) {
  try {
    await api.post(`/items/${item.id}/favorite`);
    toast.info(`Removed "${item.title}" from favorites.`);
    await fetchProfile();
  } catch (err) {
    toast.error(extractApiError(err, 'Failed to update favorite.'));
  }
}

async function handleLogout() {
  loggingOut.value = true;
  try {
    await authStore.logout();
    toast.info('Signed out cleanly.');
    router.push('/');
  } finally {
    loggingOut.value = false;
  }
}

onMounted(fetchProfile);
</script>
