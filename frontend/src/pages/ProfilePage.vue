<template>
  <section class="mx-auto max-w-7xl px-5 py-12 sm:px-8 sm:py-16 lg:px-10">
    <Teleport to="body">
      <ChromeStage3D
        v-if="canUseWebGL"
        preset="tier"
        :tier-key="activeCardTheme"
        class="pointer-events-none fixed inset-0 z-0 hidden h-full w-full opacity-80 lg:block"
      />
    </Teleport>

    <!-- Loading Skeleton -->
    <div v-if="loading" class="space-y-8">
      <div class="h-64 animate-pulse rounded-[24px] border-2 border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)]" />
      <div class="grid gap-6 lg:grid-cols-12">
        <div class="h-80 animate-pulse rounded-[24px] border-2 border-[var(--kr-outline)]/20 bg-[var(--kr-surface-soft)] lg:col-span-5" />
        <div class="h-80 animate-pulse rounded-[24px] border-2 border-[var(--kr-outline)]/20 bg-[var(--kr-surface-soft)] lg:col-span-7" />
      </div>
      <div class="grid gap-6 md:grid-cols-2">
        <div v-for="n in 2" :key="n" class="h-44 animate-pulse rounded-[24px] border-2 border-[var(--kr-outline)]/20 bg-[var(--kr-surface-soft)]" />
      </div>
    </div>

    <!-- Error State -->
    <div
      v-else-if="errorMsg"
      class="card-poster bg-[var(--kr-danger-bg)] p-10 text-center"
    >
      <h1 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
        {{ t('profile.loadErrorTitle') }}
      </h1>
      <p class="mt-2 text-sm font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
        {{ errorMsg }}
      </p>
      <button
        type="button"
        class="btn-street mt-5 bg-[var(--kr-surface)] px-6 py-2.5 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
        @click="fetchProfile"
      >
        {{ t('common.retry') }}
      </button>
    </div>

    <template v-else-if="profile">
      <!-- 1. Collectible ZineFoil Critic Pass 2.0 -->
      <ProfileHeroCard
        :user="effectiveUser"
        :stats="profile.stats"
        :logging-out="loggingOut"
        :uploading-avatar="uploadingAvatar"
        @open-edit="openEditModal"
        @upload-avatar="handleQuickAvatarUpload"
        @logout="handleLogout"
      />

      <!-- 2. Taste DNA, Tier Distribution & Achievements Bento -->
      <ProfileTasteAnalytics
        :stats="profile.stats"
        :active-tier-filter="ratingTierFilter"
        @toggle-tier-filter="toggleTierFromAnalytics"
      />

      <!-- 3. Content Hub with Pill Tabs -->
      <section ref="contentHubRef" class="mt-14">
        <div class="flex flex-wrap items-center justify-between gap-4 border-b-2 border-[var(--kr-outline)] pb-4">
          <!-- Pill Tabs -->
          <div class="flex flex-wrap items-center gap-2.5" role="tablist">
            <button
              v-for="tab in contentTabs"
              :key="tab.key"
              type="button"
              role="tab"
              :aria-selected="activeTab === tab.key"
              class="inline-flex cursor-pointer items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] px-4 py-2 font-mono text-xs font-bold uppercase tracking-wider transition-all duration-150"
              :class="
                activeTab === tab.key
                  ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[3px_3px_0px_var(--kr-shadow)]'
                  : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
              "
              @click="activeTab = tab.key"
            >
              <component :is="tab.icon" class="h-3.5 w-3.5 shrink-0" />
              <span>{{ tab.label }}</span>
              <span
                class="rounded-full border border-[var(--kr-outline)]/40 px-2 py-0.5 text-[10px] font-bold tabular-nums"
                :class="
                  activeTab === tab.key
                    ? 'bg-black/15 text-current'
                    : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)]'
                "
              >
                {{ tab.count }}
              </span>
            </button>
          </div>

          <!-- Contextual Action Link -->
          <router-link
            v-if="activeTab === 'verdicts'"
            to="/categories"
            class="btn-street bg-[var(--kr-surface)] px-4 py-2 font-mono text-xs uppercase text-[var(--kr-crimson)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
          >
            <Plus class="h-3.5 w-3.5 shrink-0" />
            <span>{{ t('profile.rateSomethingNew') }}</span>
          </router-link>

          <router-link
            v-else-if="activeTab === 'favorites'"
            to="/favorites"
            class="btn-street bg-[var(--kr-surface)] px-4 py-2 font-mono text-xs uppercase text-[var(--kr-crimson)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
          >
            <Heart class="h-3.5 w-3.5 shrink-0" />
            <span>{{ t('profile.viewAllFavorites') }}</span>
          </router-link>

          <router-link
            v-else
            to="/categories"
            class="btn-street bg-[var(--tier-accent)] px-4 py-2 font-mono text-xs uppercase text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
          >
            <Plus class="h-3.5 w-3.5 shrink-0" />
            <span>{{ t('profile.addNewItem') }}</span>
          </router-link>
        </div>

        <!-- TAB 1: MY VERDICTS -->
        <div v-if="activeTab === 'verdicts'" class="mt-7">
          <!-- Filter Bar -->
          <div
            v-if="ratings.length > 0"
            class="rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-4 shadow-[4px_4px_0px_var(--kr-shadow)] sm:p-5"
          >
            <div class="grid gap-3 md:grid-cols-12 md:items-center">
              <!-- Search -->
              <div class="relative min-w-0 md:col-span-5">
                <Search class="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--tier-muted)]" />
                <input
                  v-model="ratingSearch"
                  type="search"
                  :placeholder="t('profile.searchRatingsPlaceholder')"
                  class="input-street py-2.5 pl-11 text-sm"
                  :aria-label="t('profile.searchRatingsPlaceholder')"
                />
              </div>

              <!-- Tier Filter -->
              <div class="min-w-0 md:col-span-3">
                <StreetSelect
                  v-model="ratingTierFilter"
                  :options="tierFilterOptions"
                  size="sm"
                  :aria-label="t('search.rankFilter')"
                />
              </div>

              <!-- Sort Select -->
              <div class="min-w-0 md:col-span-4">
                <StreetSelect
                  v-model="ratingSort"
                  :options="ratingSortOptions"
                  size="sm"
                  :aria-label="t('search.sortLabel')"
                />
              </div>
            </div>

            <!-- Secondary Filter Row: Only With Review Chip + Results Counter + Reset -->
            <div class="mt-3 flex flex-wrap items-center justify-between gap-3">
              <div class="flex flex-wrap items-center gap-2.5">
                <button
                  type="button"
                  class="inline-flex cursor-pointer items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-1.5 font-mono text-xs font-bold uppercase tracking-wider transition-all"
                  :class="
                    onlyWithReview
                      ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                      : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                  "
                  :aria-pressed="onlyWithReview"
                  @click="onlyWithReview = !onlyWithReview"
                >
                  <MessageSquareText class="h-3.5 w-3.5 shrink-0" />
                  <span>{{ t('profile.filterWithReview') }}</span>
                </button>

                <span class="rounded-full border border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] px-3 py-1 font-mono text-[11px] font-bold tabular-nums text-[var(--tier-muted)]">
                  {{ t('search.showingResults', { shown: filteredRatings.length, total: ratings.length }) }}
                </span>
              </div>

              <button
                v-if="hasActiveRatingFilters"
                type="button"
                class="btn-street bg-[var(--kr-surface-soft)] px-3.5 py-1.5 text-xs text-[var(--kr-crimson)] hover:bg-[var(--kr-danger-bg)]"
                @click="resetRatingFilters"
              >
                <RotateCcw class="h-3.5 w-3.5 shrink-0" />
                <span>{{ t('profile.resetRatingFilters') }}</span>
              </button>
            </div>
          </div>

          <!-- Ratings Grid -->
          <div v-if="filteredRatings.length > 0" class="mt-6 grid gap-6 md:grid-cols-2">
            <ScrollReveal
              v-for="(r, idx) in filteredRatings"
              :key="r.id"
              :y="18"
              :delay="Math.min(idx * 0.035, 0.18)"
              class="min-w-0"
            >
              <SpotlightCard
                as="article"
                clip-class="rounded-[24px]"
                class="card-poster flex h-full min-w-0 flex-col justify-between gap-4 overflow-hidden p-5"
              >
                <!-- Card Top: Mini Cover + Title/Date + Medal/Score/2-Step Delete -->
                <div class="flex min-w-0 flex-wrap items-start justify-between gap-3 sm:flex-nowrap">
                  <div class="flex min-w-0 flex-1 items-start gap-3.5">
                    <!-- Mini Object Cover -->
                    <router-link
                      v-if="getRatingCoverUrl(r)"
                      :to="ratingItemRoute(r)"
                      class="shrink-0 overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] shadow-[2px_2px_0px_var(--kr-shadow)]"
                    >
                      <img
                        :src="getRatingCoverUrl(r)"
                        :alt="ratingItemTitle(r)"
                        loading="lazy"
                        class="h-20 w-14 object-cover transition-transform duration-300 hover:scale-105 sm:h-24 sm:w-16"
                        @error="markRatingCoverFailed(r.id)"
                      />
                    </router-link>

                    <div class="min-w-0 flex-1">
                      <router-link
                        :to="ratingItemRoute(r)"
                        class="block font-display text-lg font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere] hover:text-[var(--kr-crimson)] hover:underline sm:text-xl"
                      >
                        {{ ratingItemTitle(r) }}
                      </router-link>
                      <p class="mt-1 font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                        {{ formatDate(r.created_at) }}
                      </p>
                    </div>
                  </div>

                  <!-- Right: Medal + Score Pill + 2-Step Safe Delete -->
                  <div class="flex shrink-0 items-center gap-2">
                    <img
                      :src="getRankMeta(r.icon || r.result).gif"
                      :alt="getRankMeta(r.icon || r.result).label"
                      class="medal-gif h-11 w-11 shrink-0 object-contain"
                    />

                    <div
                      class="inline-flex flex-col items-end rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-1 shadow-[2px_2px_0px_var(--kr-shadow)]"
                      :style="{
                        backgroundColor: getRankMeta(r.icon || r.result).bg,
                        color: getRankMeta(r.icon || r.result).text,
                      }"
                    >
                      <span class="font-mono text-[9px] font-bold uppercase leading-none opacity-85">
                        {{ getRankMeta(r.icon || r.result).label }}
                      </span>
                      <span class="font-mono text-sm font-bold leading-tight tabular-nums">
                        {{ formatScore(r.result) }}
                      </span>
                    </div>

                    <!-- Safe 2-Step Delete Button -->
                    <div v-if="confirmDeleteId === r.id" class="flex items-center gap-1.5">
                      <button
                        type="button"
                        :disabled="deletingId === r.id"
                        class="btn-street bg-[var(--kr-crimson)] px-3 py-1.5 text-xs text-[#0B1536]"
                        :aria-label="confirmDeleteAria"
                        @click="deleteRating(r.id)"
                      >
                        <Loader2 v-if="deletingId === r.id" class="h-3.5 w-3.5 animate-spin" />
                        <span>{{ deletingId === r.id ? t('common.deleting') : confirmDeleteLabel }}</span>
                      </button>

                      <button
                        type="button"
                        :disabled="deletingId === r.id"
                        class="btn-street h-8 w-8 bg-[var(--kr-surface-soft)] p-0 text-[var(--tier-ink)] hover:bg-[var(--kr-surface-elevated)]"
                        :aria-label="t('common.cancel')"
                        @click="confirmDeleteId = ''"
                      >
                        <X class="h-3.5 w-3.5" />
                      </button>
                    </div>

                    <button
                      v-else
                      type="button"
                      :disabled="deletingId === r.id"
                      class="btn-street h-9 w-9 bg-[var(--kr-danger-bg)] p-0 text-[var(--kr-crimson-ink)] hover:bg-[var(--kr-crimson)] hover:text-[#0B1536]"
                      :aria-label="t('rate.deleteRating')"
                      @click="confirmDeleteId = r.id"
                    >
                      <Trash2 class="h-4 w-4" />
                    </button>
                  </div>
                </div>

                <!-- Review Text Preview + Full Review Trigger -->
                <div v-if="r.description" class="min-w-0">
                  <p class="line-clamp-3 text-sm font-medium leading-relaxed text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                    {{ markdownToPreviewText(r.description) }}
                  </p>
                  <button
                    type="button"
                    class="mt-2.5 inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] px-3.5 py-1 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-ink)] transition-colors hover:border-[var(--kr-outline)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                    @click="activeReview = r"
                  >
                    <Maximize2 class="h-3 w-3 shrink-0" />
                    <span>{{ t(isExpandableReview(r.description) ? 'review.readFull' : 'review.openReview') }}</span>
                  </button>
                </div>

                <!-- 7 Criteria Chips -->
                <div class="flex flex-wrap gap-1.5">
                  <span
                    v-for="cfg in criteriaList"
                    :key="cfg.key"
                    class="rounded-full border border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tabular-nums text-[var(--tier-muted)]"
                  >
                    {{ cfg.label }} {{ r[cfg.key] }}/{{ cfg.max }}
                  </span>
                </div>
              </SpotlightCard>
            </ScrollReveal>
          </div>

          <!-- Empty Ratings (No ratings at all) -->
          <div v-else-if="ratings.length === 0" class="card-poster bg-halftone mt-6 p-10 text-center">
            <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
              {{ t('profile.noRatingsTitle') }}
            </p>
            <p class="mt-1.5 text-sm font-medium text-[var(--tier-muted)]">
              {{ t('profile.noRatingsDesc') }}
            </p>
            <router-link
              to="/categories"
              class="btn-street mt-5 bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
            >
              {{ t('profile.rateSomethingNew') }}
            </router-link>
          </div>

          <!-- Empty Search/Filter Result -->
          <div v-else class="card-poster bg-halftone mt-6 p-10 text-center">
            <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
              {{ t('profile.noMatchingRatings') }}
            </p>
            <button
              type="button"
              class="btn-street mt-4 bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
              @click="resetRatingFilters"
            >
              <RotateCcw class="h-3.5 w-3.5 shrink-0" />
              <span>{{ t('profile.resetRatingFilters') }}</span>
            </button>
          </div>
        </div>

        <!-- TAB 2: FAVORITES -->
        <div v-else-if="activeTab === 'favorites'" class="mt-7">
          <template v-if="favorites.length > 0">
            <div class="flex flex-wrap items-center justify-between gap-3">
              <div class="relative min-w-0 flex-1 sm:max-w-sm">
                <Search class="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--tier-muted)]" />
                <input
                  v-model="favoritesSearch"
                  type="search"
                  :placeholder="favoritesSearchPlaceholder"
                  class="input-street py-2.5 pl-11 text-sm"
                  :aria-label="favoritesSearchPlaceholder"
                />
              </div>

              <span class="rounded-full border border-[var(--kr-outline)]/35 bg-[var(--kr-surface)] px-3.5 py-1.5 font-mono text-xs font-bold tabular-nums text-[var(--tier-muted)]">
                {{ t('search.showingResults', { shown: filteredFavorites.length, total: favorites.length }) }}
              </span>
            </div>

            <div
              v-if="filteredFavorites.length > 0"
              class="mt-7 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4"
            >
              <ItemCard
                v-for="fav in filteredFavorites"
                :key="fav.id"
                :item="fav"
                :show-favorite="true"
                :favorited="true"
                @toggle-favorite="toggleFavoriteOnItem"
              />
            </div>

            <div v-else class="card-poster bg-halftone mt-6 p-10 text-center">
              <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
                {{ favoritesNoMatchText }}
              </p>
              <button
                type="button"
                class="btn-street mt-4 bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)]"
                @click="favoritesSearch = ''"
              >
                {{ t('common.clear') }}
              </button>
            </div>
          </template>

          <div v-else class="card-poster bg-halftone mt-6 p-10 text-center">
            <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
              {{ t('profile.noFavoritesTitle') }}
            </p>
            <p class="mt-1.5 text-sm font-medium text-[var(--tier-muted)]">
              {{ t('profile.noFavoritesDesc') }}
            </p>
            <router-link
              to="/categories"
              class="btn-street mt-5 bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
            >
              {{ t('nav.exploreCatalog') }}
            </router-link>
          </div>
        </div>

        <!-- TAB 3: CREATED OBJECTS -->
        <div v-else class="mt-7">
          <div
            v-if="createdItems.length > 0"
            class="grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4"
          >
            <ItemCard
              v-for="obj in createdItems"
              :key="obj.id"
              :item="obj"
              :show-favorite="true"
              @toggle-favorite="toggleFavoriteOnItem"
            />
          </div>

          <div v-else class="card-poster bg-halftone mt-6 p-10 text-center">
            <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
              {{ t('profile.noCreatedItemsTitle') }}
            </p>
            <p class="mt-1.5 text-sm font-medium text-[var(--tier-muted)]">
              {{ t('profile.noCreatedItemsDesc') }}
            </p>
            <router-link
              to="/categories"
              class="btn-street mt-5 bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
            >
              <Plus class="h-4 w-4 shrink-0" />
              <span>{{ t('profile.addNewItem') }}</span>
            </router-link>
          </div>
        </div>
      </section>
    </template>

    <!-- Full Markdown Review Modal -->
    <ReviewModal
      :open="Boolean(activeReview)"
      :rating="activeReview"
      :item-title="activeReview?.item?.title || ''"
      :fallback-author="profile?.user?.username || t('common.anonymous')"
      @close="activeReview = null"
    />

    <!-- Profile Edit & Security Modal -->
    <ProfileEditModal
      :open="editModalOpen"
      :user="profile?.user || null"
      :initial-tab="editModalTab"
      @close="closeEditModal"
      @user-updated="handleUserUpdated"
      @preview-theme="handlePreviewTheme"
    />
  </section>
</template>

<script setup>
import { computed, defineAsyncComponent, nextTick, onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import {
  Heart,
  Layers,
  Loader2,
  Maximize2,
  MessageSquareText,
  Plus,
  RotateCcw,
  Search,
  Star,
  Trash2,
  X,
} from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { formatDate, localeStore, t, translateSeededName } from '@/i18n';
import { usePerformanceTier } from '@/composables/usePerformanceTier';
import {
  formatScore,
  getCriteriaConfig,
  getRankFromScore,
  getRankMeta,
  getRankTiers,
} from '@/utils/ranking';
import { isExpandableReview, markdownToPreviewText } from '@/utils/markdown';
import ItemCard from '@/components/ItemCard.vue';
import ReviewModal from '@/components/ReviewModal.vue';
import StreetSelect from '@/components/StreetSelect.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';
import ProfileEditModal from '@/components/profile/ProfileEditModal.vue';
import ProfileHeroCard from '@/components/profile/ProfileHeroCard.vue';
import ProfileTasteAnalytics from '@/components/profile/ProfileTasteAnalytics.vue';

const ChromeStage3D = defineAsyncComponent(() => import('@/components/fx/ChromeStage3D.vue'));
const { canUseWebGL } = usePerformanceTier();

const ALLOWED_THEMES = ['diamond', 'platinum', 'gold', 'silver', 'bronze', 'dirt'];

const router = useRouter();
const profile = ref(null);
const loading = ref(true);
const errorMsg = ref('');
const loggingOut = ref(false);
const uploadingAvatar = ref(false);
const deletingId = ref('');
const confirmDeleteId = ref('');
const activeReview = ref(null);

const activeTab = ref('verdicts');
const contentHubRef = ref(null);

const ratingSearch = ref('');
const ratingTierFilter = ref('');
const ratingSort = ref('newest');
const onlyWithReview = ref(false);
const favoritesSearch = ref('');

const failedRatingCovers = ref({});

const editModalOpen = ref(false);
const editModalTab = ref('profile');
const previewTheme = ref('');

const ratings = computed(() => profile.value?.ratings || []);
const favorites = computed(() => profile.value?.favorites || []);
const createdItems = computed(() => profile.value?.created_items || []);

const effectiveUser = computed(() => {
  if (!profile.value?.user) return null;
  if (previewTheme.value && ALLOWED_THEMES.includes(previewTheme.value)) {
    return { ...profile.value.user, card_theme: previewTheme.value };
  }
  return profile.value.user;
});

const activeCardTheme = computed(() => {
  const raw = String(effectiveUser.value?.card_theme || 'diamond').toLowerCase();
  return ALLOWED_THEMES.includes(raw) ? raw : 'diamond';
});

const criteriaList = computed(() => getCriteriaConfig());

const contentTabs = computed(() => [
  {
    key: 'verdicts',
    label: t('profile.tabVerdicts'),
    count: ratings.value.length,
    icon: Star,
  },
  {
    key: 'favorites',
    label: t('profile.tabFavorites'),
    count: favorites.value.length,
    icon: Heart,
  },
  {
    key: 'created',
    label: t('profile.tabCreated'),
    count: createdItems.value.length,
    icon: Layers,
  },
]);

const tierFilterOptions = computed(() => [
  { value: '', label: t('profile.filterAllRanks') },
  ...getRankTiers().map((tier) => ({
    value: tier.key,
    label: tier.label,
  })),
]);

const ratingSortOptions = computed(() => [
  { value: 'newest', label: t('profile.sortNewest') },
  { value: 'oldest', label: t('profile.sortOldest') },
  { value: 'highest', label: t('profile.sortHighest') },
  { value: 'lowest', label: t('profile.sortLowest') },
]);

const hasActiveRatingFilters = computed(() =>
  Boolean(ratingSearch.value.trim() || ratingTierFilter.value || onlyWithReview.value)
);

const confirmDeleteLabel = computed(() =>
  localeStore.isRu.value ? 'Удалить?' : 'Delete?'
);
const confirmDeleteAria = computed(() =>
  localeStore.isRu.value ? 'Подтвердить удаление' : 'Confirm deletion'
);
const favoritesSearchPlaceholder = computed(() =>
  localeStore.isRu.value ? 'Найти в избранном…' : 'Search favorites...'
);
const favoritesNoMatchText = computed(() =>
  localeStore.isRu.value
    ? 'В избранном по этому запросу ничего не нашлось'
    : 'No saved items match your search'
);

const filteredRatings = computed(() => {
  const query = ratingSearch.value.trim().toLowerCase();
  const tier = ratingTierFilter.value;
  const reviewOnly = onlyWithReview.value;

  const list = ratings.value.filter((r) => {
    if (tier) {
      const rTier = String(r.icon || getRankFromScore(r.result)).toLowerCase();
      if (rTier !== tier) return false;
    }
    if (reviewOnly && (!r.description || !r.description.trim())) {
      return false;
    }
    if (query) {
      const title = String(r.item?.title || '').toLowerCase();
      const desc = String(r.description || '').toLowerCase();
      if (!title.includes(query) && !desc.includes(query)) {
        return false;
      }
    }
    return true;
  });

  const sorted = [...list];
  sorted.sort((a, b) => {
    if (ratingSort.value === 'oldest') {
      return new Date(a.created_at || 0).getTime() - new Date(b.created_at || 0).getTime();
    }
    if (ratingSort.value === 'highest') {
      return Number(b.result || 0) - Number(a.result || 0);
    }
    if (ratingSort.value === 'lowest') {
      return Number(a.result || 0) - Number(b.result || 0);
    }
    return new Date(b.created_at || 0).getTime() - new Date(a.created_at || 0).getTime();
  });

  return sorted;
});

const filteredFavorites = computed(() => {
  const query = favoritesSearch.value.trim().toLowerCase();
  if (!query) return favorites.value;

  return favorites.value.filter((item) => {
    const title = String(item.title || '').toLowerCase();
    const desc = String(item.description || '').toLowerCase();
    const subName = String(item.subcategory?.name || '').toLowerCase();
    const catName = String(item.subcategory?.category?.name || '').toLowerCase();
    const subRu = translateSeededName(item.subcategory?.name || '').toLowerCase();
    const catRu = translateSeededName(item.subcategory?.category?.name || '').toLowerCase();
    return (
      title.includes(query) ||
      desc.includes(query) ||
      subName.includes(query) ||
      catName.includes(query) ||
      subRu.includes(query) ||
      catRu.includes(query)
    );
  });
});

function ratingItemRoute(r) {
  const catId =
    r.item?.category_id ||
    r.item?.subcategory?.category_id ||
    r.item?.subcategory?.category?.id ||
    'archive';
  const subId = r.item?.subcategory_id || r.item?.subcategory?.id || 'general';
  return `/categories/${catId}/${subId}/${r.item_id}/rate`;
}

function ratingItemTitle(r) {
  return (
    r.item?.title ||
    t('profile.objectFallback', { id: String(r.item_id).slice(0, 8) })
  );
}

function getRatingCoverUrl(r) {
  if (failedRatingCovers.value[r.id]) return '';
  const raw =
    r.item?.photo?.thumbnail_url ||
    r.item?.photo?.url ||
    r.item?.photo?.preview_url ||
    r.item?.photo?.image_url ||
    '';
  return resolveMediaUrl(raw);
}

function markRatingCoverFailed(ratingId) {
  failedRatingCovers.value = { ...failedRatingCovers.value, [ratingId]: true };
}

function resetRatingFilters() {
  ratingSearch.value = '';
  ratingTierFilter.value = '';
  ratingSort.value = 'newest';
  onlyWithReview.value = false;
}

async function toggleTierFromAnalytics(tierKey) {
  const next = ratingTierFilter.value === tierKey ? '' : tierKey;
  ratingTierFilter.value = next;
  if (next) {
    activeTab.value = 'verdicts';
    await nextTick();
    if (contentHubRef.value && typeof window !== 'undefined') {
      const rect = contentHubRef.value.getBoundingClientRect();
      if (rect.top > window.innerHeight * 0.85) {
        contentHubRef.value.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    }
  }
}

function openEditModal(tab = 'profile') {
  editModalTab.value = tab === 'security' ? 'security' : 'profile';
  previewTheme.value = '';
  editModalOpen.value = true;
}

function closeEditModal() {
  editModalOpen.value = false;
  previewTheme.value = '';
}

function handlePreviewTheme(themeKey) {
  previewTheme.value = themeKey;
}

function handleUserUpdated(updatedUser) {
  if (profile.value && updatedUser) {
    profile.value = {
      ...profile.value,
      user: updatedUser,
    };
  }
  previewTheme.value = '';
}

async function fetchProfile() {
  loading.value = true;
  errorMsg.value = '';
  try {
    const { data } = await api.get('/auth/profile');
    profile.value = data;
    if (data?.user) {
      authStore.updateUser(data.user);
    }
  } catch (err) {
    errorMsg.value = extractApiError(err, t('errors.loadProfile'));
  } finally {
    loading.value = false;
  }
}

async function refreshProfileSilent() {
  try {
    const { data } = await api.get('/auth/profile');
    profile.value = data;
    if (data?.user) {
      authStore.updateUser(data.user);
    }
  } catch (err) {
    toast.error(extractApiError(err, t('errors.loadProfile')));
  }
}

async function handleQuickAvatarUpload(file) {
  if (!file || uploadingAvatar.value) return;
  uploadingAvatar.value = true;
  try {
    const formData = new FormData();
    formData.append('file', file);
    const { data } = await api.post('/auth/profile/avatar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    authStore.updateUser(data);
    if (profile.value) {
      profile.value = { ...profile.value, user: data };
    }
    toast.success(t('toast.avatarUpdated'));
  } catch (err) {
    toast.error(extractApiError(err, t('errors.updateProfile')));
  } finally {
    uploadingAvatar.value = false;
  }
}

async function deleteRating(id) {
  if (deletingId.value) return;
  deletingId.value = id;
  try {
    await api.delete(`/ratings/${id}`);
    confirmDeleteId.value = '';
    toast.info(t('toast.ratingDeleted'));
    await refreshProfileSilent();
  } catch (err) {
    toast.error(extractApiError(err, t('errors.deleteRating')));
  } finally {
    deletingId.value = '';
  }
}

async function toggleFavoriteOnItem(item) {
  try {
    const { data } = await api.post(`/items/${item.id}/favorite`);
    if (data?.is_favorite) {
      toast.success(t('toast.addedFavorite', { title: item.title }));
    } else {
      toast.info(t('toast.removedFavorite', { title: item.title }));
    }
    await refreshProfileSilent();
  } catch (err) {
    toast.error(extractApiError(err, t('errors.updateFavorite')));
  }
}

async function handleLogout() {
  loggingOut.value = true;
  try {
    await authStore.logout();
    toast.info(t('toast.signedOut'));
    router.push('/');
  } finally {
    loggingOut.value = false;
  }
}

onMounted(fetchProfile);
</script>
