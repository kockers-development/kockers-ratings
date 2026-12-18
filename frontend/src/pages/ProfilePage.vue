<template>
  <section class="mx-auto max-w-7xl px-5 py-10 sm:px-8 sm:py-14 lg:px-10">
    <!-- Loading Skeleton -->
    <div v-if="loading" class="space-y-8">
      <div class="h-64 animate-pulse rounded-[28px] border-2 border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)]" />
      <div class="h-14 w-full max-w-xl animate-pulse rounded-full bg-[var(--kr-surface-soft)]" />
      <div class="grid gap-6 md:grid-cols-2">
        <div
          v-for="n in 4"
          :key="n"
          class="h-48 animate-pulse rounded-[24px] border-2 border-[var(--kr-outline)]/20 bg-[var(--kr-surface-soft)]"
        />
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

    <template v-else-if="profile && effectiveUser">
      <!-- 1. Customizable Profile Hero Card -->
      <ProfileHeroCard
        :user="effectiveUser"
        :stats="profile.stats"
        :trophies="userTrophies"
        :logging-out="loggingOut"
        :uploading-avatar="uploadingAvatar"
        @open-edit="openCustomizeModal"
        @upload-avatar="handleQuickAvatarUpload"
        @logout="handleLogout"
        @inspect-trophy="openTrophyInspector"
      />

      <!-- 2. 5-Tab Pill Navigation -->
      <section ref="contentHubRef" class="mt-10">
        <div class="flex flex-wrap items-center justify-between gap-4 border-b-2 border-[var(--kr-outline)] pb-4">
          <div class="flex flex-wrap items-center gap-2" role="tablist">
            <button
              v-for="tab in mainTabs"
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
                v-if="tab.count !== null"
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

          <router-link
            to="/categories"
            class="btn-street bg-[var(--kr-surface)] px-4 py-2 font-mono text-xs uppercase text-[var(--kr-crimson)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
          >
            <Plus class="h-3.5 w-3.5 shrink-0" />
            <span>{{ t('profile.rateSomethingNew') }}</span>
          </router-link>
        </div>

        <!-- =========================================================
             TAB 1: OVERVIEW (Customizable Widgets in User Order)
             ========================================================= -->
        <div v-if="activeTab === 'overview'" class="mt-7 space-y-8">
          <template v-for="widgetId in activeLayout.order" :key="widgetId">
            <!-- WIDGET: 7-AXIS TASTE RADAR -->
            <article
              v-if="widgetId === 'radar' && activeLayout.show_radar"
              class="card-poster rounded-[26px] p-6 sm:p-7"
            >
              <div class="flex flex-wrap items-center justify-between gap-3 border-b-2 border-dashed border-[var(--kr-outline)]/30 pb-4">
                <div>
                  <span class="font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-muted)]">
                    {{ t('profile.tasteDnaTitle') }}
                  </span>
                  <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
                    {{ t('profile.overviewRadarTitle') }}
                  </h2>
                </div>
                <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-3 py-1 font-mono text-xs font-bold text-[var(--tier-ink)]">
                  {{ strictnessLabel }}
                </span>
              </div>

              <div v-if="ratings.length > 0" class="mt-6 grid items-center gap-8 lg:grid-cols-12">
                <div class="lg:col-span-5">
                  <RadarCompareChart :items="radarDataset" />
                </div>
                <div class="space-y-2.5 lg:col-span-7">
                  <div
                    v-for="row in criteriaAvgRows"
                    :key="row.key"
                    class="rounded-[20px] border border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] px-4 py-2.5"
                  >
                    <div class="flex items-center justify-between gap-2 font-mono text-xs font-bold">
                      <span class="truncate uppercase text-[var(--tier-ink)]">
                        {{ row.label }}
                        <span class="text-[10px] text-[var(--tier-muted)]">×{{ row.weight.toFixed(2) }}</span>
                      </span>
                      <span class="shrink-0 tabular-nums text-[var(--tier-ink)]">
                        {{ row.display }}/{{ row.max }} ({{ row.percent }}%)
                      </span>
                    </div>
                    <div class="mt-1.5 h-2 w-full overflow-hidden rounded-full border border-[var(--kr-outline)] bg-[var(--kr-bg)]">
                      <div
                        class="h-full rounded-full bg-[var(--tier-accent)] transition-all duration-500"
                        :style="{ width: `${row.percent}%` }"
                      />
                    </div>
                  </div>
                </div>
              </div>
              <p v-else class="mt-5 text-sm font-medium text-[var(--tier-muted)]">
                {{ t('profile.tasteDnaEmpty') }}
              </p>
            </article>

            <!-- WIDGET: TIER PYRAMID -->
            <article
              v-else-if="widgetId === 'tiers' && activeLayout.show_tiers"
              class="card-poster rounded-[26px] p-6 sm:p-7"
            >
              <div class="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <span class="font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-muted)]">
                    {{ isRu ? 'Клик фильтрует оценки' : 'Click a tier to filter verdicts' }}
                  </span>
                  <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
                    {{ t('profile.overviewTiersTitle') }}
                  </h2>
                </div>
                <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-1 font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]">
                  {{ ratings.length }}
                </span>
              </div>

              <div class="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                <button
                  v-for="tier in tierBreakdown"
                  :key="tier.key"
                  type="button"
                  class="flex min-w-0 cursor-pointer items-center justify-between gap-3 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3.5 py-2 transition-all hover:-translate-y-0.5 hover:bg-[var(--tier-accent-soft)]"
                  @click="jumpToTierFilter(tier.key)"
                >
                  <span class="flex min-w-0 items-center gap-3">
                    <img :src="tier.gif" :alt="tier.label" class="h-11 w-11 shrink-0 object-contain sm:h-12 sm:w-12" />
                    <span class="truncate font-mono text-xs font-extrabold uppercase text-[var(--tier-ink)] sm:text-sm">
                      {{ tier.label }}
                    </span>
                  </span>
                  <span
                    class="shrink-0 rounded-full border-2 border-[var(--kr-outline)] px-3 py-0.5 font-mono text-xs font-bold tabular-nums"
                    :style="{ backgroundColor: tier.bg, color: tier.text }"
                  >
                    {{ tier.count }}
                  </span>
                </button>
              </div>
            </article>

            <!-- WIDGET: SEASON PROGRESS -->
            <article
              v-else-if="widgetId === 'season' && activeLayout.show_season"
              class="card-poster overflow-hidden rounded-[26px] p-6 sm:p-7"
            >
              <div class="flex flex-wrap items-center justify-between gap-4">
                <div class="flex min-w-0 items-center gap-4">
                  <div
                    class="flex h-20 w-20 shrink-0 items-center justify-center rounded-[22px] border-2 border-[var(--kr-outline)] p-2"
                    :style="{ backgroundColor: getSeasonAsset(activeSeasonCode).palette.bgDark }"
                  >
                    <SeasonTrophy3D
                      :season-code="activeSeasonCode"
                      :tier="activeSeasonTier"
                      mode="card"
                      size="sm"
                      class="!h-16 !w-16"
                    />
                  </div>
                  <div class="min-w-0">
                    <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-contrast-ink)]">
                      {{ getSeasonAsset(activeSeasonCode).stamp }}
                    </span>
                    <h2 class="mt-1.5 font-display text-xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                      {{ t('profile.overviewSeasonTitle') }} · {{ getSeasonTitle(getSeasonAsset(activeSeasonCode), isRu) }}
                    </h2>
                    <p class="mt-0.5 font-mono text-xs font-bold text-[var(--tier-muted)]">
                      {{ seasonKxpValue }} Season KXP · {{ getSeasonTrophyName(getSeasonAsset(activeSeasonCode), isRu) }}
                    </p>
                  </div>
                </div>

                <router-link
                  to="/seasons"
                  class="btn-street bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                >
                  <Trophy class="h-4 w-4 shrink-0" />
                  <span>{{ t('profile.seasonsBtn') }}</span>
                </router-link>
              </div>
            </article>

            <!-- WIDGET: RECAP & WRAPPED -->
            <ProfileRecapCard
              v-else-if="widgetId === 'recap' && activeLayout.show_recap"
              :initial-recap="profile.recap"
              :username="effectiveUser?.username || ''"
              class="!mt-0"
            />

            <!-- WIDGET: RECENT VERDICTS -->
            <article
              v-else-if="widgetId === 'recent_verdicts' && activeLayout.show_recent_verdicts"
              class="card-poster rounded-[26px] p-6 sm:p-7"
            >
              <div class="flex flex-wrap items-center justify-between gap-3 border-b-2 border-dashed border-[var(--kr-outline)]/30 pb-4">
                <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
                  {{ t('profile.overviewRecentTitle') }}
                </h2>
                <button
                  type="button"
                  class="btn-street bg-[var(--kr-surface-soft)] px-4 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                  @click="activeTab = 'verdicts'"
                >
                  <span>{{ t('profile.viewAllVerdicts') }} ({{ ratings.length }})</span>
                  <ArrowUpRight class="h-3.5 w-3.5 shrink-0" />
                </button>
              </div>

              <div v-if="ratings.length > 0" class="mt-5 grid gap-4 md:grid-cols-2">
                <router-link
                  v-for="r in ratings.slice(0, 4)"
                  :key="`ov-${r.id}`"
                  :to="ratingItemRoute(r)"
                  class="flex min-w-0 items-center justify-between gap-3 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3.5 transition-all hover:-translate-y-0.5 hover:bg-[var(--tier-accent-soft)]"
                >
                  <div class="flex min-w-0 flex-1 items-center gap-3">
                    <img
                      v-if="getRatingCoverUrl(r)"
                      :src="getRatingCoverUrl(r)"
                      :alt="ratingItemTitle(r)"
                      class="h-14 w-10 shrink-0 rounded-[20px] border border-[var(--kr-outline)] object-cover"
                    />
                    <div class="min-w-0">
                      <p class="truncate font-display text-sm font-extrabold text-[var(--tier-ink)]">
                        {{ ratingItemTitle(r) }}
                      </p>
                      <p class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                        {{ formatDate(r.created_at) }}
                      </p>
                    </div>
                  </div>

                  <div class="flex shrink-0 items-center gap-2">
                    <span
                      v-if="ratingPenalty(r) > 0"
                      class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] px-2 py-0.5 font-mono text-[10px] font-bold text-[var(--kr-crimson-ink)]"
                    >
                      −{{ ratingPenalty(r).toFixed(1) }}
                    </span>
                    <span
                      class="rounded-full border-2 border-[var(--kr-outline)] px-3 py-1 font-mono text-xs font-extrabold tabular-nums"
                      :style="{
                        backgroundColor: getRankMeta(r.icon || r.result).bg,
                        color: getRankMeta(r.icon || r.result).text,
                      }"
                    >
                      {{ formatScore(r.result) }}
                    </span>
                  </div>
                </router-link>
              </div>
              <p v-else class="mt-4 text-sm font-medium text-[var(--tier-muted)]">
                {{ t('profile.noRatingsDesc') }}
              </p>
            </article>
          </template>
        </div>

        <!-- =========================================================
             TAB 2: VERDICTS (Full Ratings List with Penalty Badges)
             ========================================================= -->
        <div v-else-if="activeTab === 'verdicts'" class="mt-7">
          <div
            v-if="ratings.length > 0"
            class="rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-4 shadow-[4px_4px_0px_var(--kr-shadow)] sm:p-5"
          >
            <div class="grid gap-3 md:grid-cols-12 md:items-center">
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

              <div class="min-w-0 md:col-span-3">
                <StreetSelect
                  v-model="ratingTierFilter"
                  :options="tierFilterOptions"
                  size="sm"
                  :aria-label="t('search.rankFilter')"
                />
              </div>

              <div class="min-w-0 md:col-span-4">
                <StreetSelect
                  v-model="ratingSort"
                  :options="ratingSortOptions"
                  size="sm"
                  :aria-label="t('search.sortLabel')"
                />
              </div>
            </div>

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
                <div class="flex min-w-0 flex-wrap items-start justify-between gap-3 sm:flex-nowrap">
                  <div class="flex min-w-0 flex-1 items-start gap-3.5">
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
                      <div class="mt-1 flex flex-wrap items-center gap-2">
                        <p class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                          {{ formatDate(r.created_at) }}
                        </p>
                        <span
                          v-if="ratingPenalty(r) > 0"
                          class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--kr-crimson-ink)]"
                        >
                          {{ t('profile.penaltyAppliedTag', { penalty: ratingPenalty(r).toFixed(2) }) }}
                        </span>
                      </div>
                    </div>
                  </div>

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

                    <div v-if="confirmDeleteId === r.id" class="flex items-center gap-1.5">
                      <button
                        type="button"
                        :disabled="deletingId === r.id"
                        class="btn-street bg-[var(--kr-crimson)] px-3 py-1.5 text-xs text-[#0B1536]"
                        @click="deleteRating(r.id)"
                      >
                        <Loader2 v-if="deletingId === r.id" class="h-3.5 w-3.5 animate-spin" />
                        <span>{{ deletingId === r.id ? t('common.deleting') : (isRu ? 'Удалить?' : 'Delete?') }}</span>
                      </button>

                      <button
                        type="button"
                        :disabled="deletingId === r.id"
                        class="btn-street h-8 w-8 bg-[var(--kr-surface-soft)] p-0 text-[var(--tier-ink)]"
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

                <div class="flex flex-wrap gap-1.5">
                  <span
                    v-for="cfg in criteriaForRating(r)"
                    :key="cfg.key"
                    class="rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tabular-nums"
                    :class="
                      hasCriterionScore(r, cfg.key) && Number(r[cfg.key]) < 2
                        ? 'border-[var(--kr-crimson)] bg-[var(--kr-danger-bg)] text-[var(--kr-crimson-ink)]'
                        : 'border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)] text-[var(--tier-muted)]'
                    "
                  >
                    {{ cfg.label }} {{ hasCriterionScore(r, cfg.key) ? `${r[cfg.key]}/${cfg.max}` : t('rate.naShort') }}
                  </span>
                </div>
              </SpotlightCard>
            </ScrollReveal>
          </div>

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

          <div v-else class="card-poster bg-halftone mt-6 p-10 text-center">
            <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
              {{ t('profile.noMatchingRatings') }}
            </p>
            <button
              type="button"
              class="btn-street mt-4 bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)]"
              @click="resetRatingFilters"
            >
              <RotateCcw class="h-3.5 w-3.5 shrink-0" />
              <span>{{ t('profile.resetRatingFilters') }}</span>
            </button>
          </div>
        </div>

        <!-- =========================================================
             TAB 3: ACHIEVEMENTS (52)
             ========================================================= -->
        <ProfileAchievementsTab
          v-else-if="activeTab === 'achievements'"
          :achievements="mergedAchievements"
          :user="effectiveUser"
          @user-updated="handleUserUpdated"
        />

        <!-- =========================================================
             TAB 4: TROPHIES
             ========================================================= -->
        <ProfileTrophiesTab
          v-else-if="activeTab === 'trophies'"
          :trophies="userTrophies"
          :user="effectiveUser"
          @user-updated="handleUserUpdated"
          @inspect-trophy="openTrophyInspector"
        />

        <!-- =========================================================
             TAB 5: COLLECTION (Favorites + Created Items + Collections)
             ========================================================= -->
        <div v-else-if="activeTab === 'collection'" class="mt-7 space-y-6">
          <!-- Sub-tabs inside Collection -->
          <div class="flex flex-wrap items-center justify-between gap-3">
            <div class="flex flex-wrap items-center gap-2">
              <button
                type="button"
                class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] px-4 py-1.5 font-mono text-xs font-bold uppercase transition-all"
                :class="
                  collectionSubtab === 'favorites'
                    ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                    : 'bg-[var(--kr-surface)] text-[var(--tier-ink)]'
                "
                @click="collectionSubtab = 'favorites'"
              >
                {{ t('profile.favoritesSubtab') }} ({{ favorites.length }})
              </button>
              <button
                type="button"
                class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] px-4 py-1.5 font-mono text-xs font-bold uppercase transition-all"
                :class="
                  collectionSubtab === 'created'
                    ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                    : 'bg-[var(--kr-surface)] text-[var(--tier-ink)]'
                "
                @click="collectionSubtab = 'created'"
              >
                {{ t('profile.createdSubtab') }} ({{ createdItems.length }})
              </button>
              <button
                type="button"
                class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] px-4 py-1.5 font-mono text-xs font-bold uppercase transition-all"
                :class="
                  collectionSubtab === 'collections'
                    ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                    : 'bg-[var(--kr-surface)] text-[var(--tier-ink)]'
                "
                @click="collectionSubtab = 'collections'"
              >
                {{ t('profile.collectionsSubtab') }} ({{ myCollections.length }})
              </button>
            </div>

            <router-link
              to="/collections"
              class="btn-street bg-[var(--kr-surface)] px-4 py-2 font-mono text-xs uppercase text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
            >
              <Layers class="h-3.5 w-3.5 shrink-0" />
              <span>{{ t('profile.openCollectionsPage') }}</span>
            </router-link>
          </div>

          <!-- Favorites Subtab -->
          <div v-if="collectionSubtab === 'favorites'">
            <template v-if="favorites.length > 0">
              <div class="relative max-w-sm">
                <Search class="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--tier-muted)]" />
                <input
                  v-model="favoritesSearch"
                  type="search"
                  :placeholder="isRu ? 'Найти в избранном…' : 'Search favorites...'"
                  class="input-street py-2.5 pl-11 text-sm"
                />
              </div>

              <div
                v-if="filteredFavorites.length > 0"
                class="mt-6 grid grid-cols-1 gap-7 sm:grid-cols-2 sm:gap-8 lg:grid-cols-4"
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
                  {{ isRu ? 'В избранном ничего не нашлось' : 'No saved items match your search' }}
                </p>
              </div>
            </template>

            <div v-else class="card-poster bg-halftone p-10 text-center">
              <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
                {{ t('profile.noFavoritesTitle') }}
              </p>
              <p class="mt-1.5 text-sm font-medium text-[var(--tier-muted)]">
                {{ t('profile.noFavoritesDesc') }}
              </p>
            </div>
          </div>

          <!-- Created Objects Subtab -->
          <div v-else-if="collectionSubtab === 'created'">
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
            <div v-else class="card-poster bg-halftone p-10 text-center">
              <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
                {{ t('profile.noCreatedItemsTitle') }}
              </p>
              <p class="mt-1.5 text-sm font-medium text-[var(--tier-muted)]">
                {{ t('profile.noCreatedItemsDesc') }}
              </p>
            </div>
          </div>

          <!-- Collections Subtab -->
          <div v-else>
            <div
              v-if="myCollections.length > 0"
              class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3"
            >
              <router-link
                v-for="col in myCollections"
                :key="col.id"
                :to="`/collections/${safePathSegment(col.id)}`"
                class="card-poster group flex flex-col justify-between rounded-[24px] p-5"
              >
                <div>
                  <div class="flex items-center justify-between gap-2">
                    <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)]">
                      {{ col.kind === 'tierlist' ? t('collections.kindTierlist') : t('collections.kindList') }}
                    </span>
                    <span class="font-mono text-xs font-bold text-[var(--tier-muted)]">
                      {{ tp('common.items', col.items_count || 0) }}
                    </span>
                  </div>
                  <h3 class="mt-3 font-display text-lg font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                    {{ col.title }}
                  </h3>
                  <p v-if="col.description" class="mt-1 line-clamp-2 text-xs font-medium text-[var(--tier-muted)]">
                    {{ col.description }}
                  </p>
                </div>
                <span class="mt-4 inline-flex items-center gap-1 font-mono text-xs font-bold text-[var(--tier-ink)] group-hover:underline">
                  <span>{{ t('collections.openCard') }}</span>
                  <ArrowUpRight class="h-3.5 w-3.5" />
                </span>
              </router-link>
            </div>

            <div v-else class="card-poster bg-halftone p-10 text-center">
              <p class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
                {{ t('profile.noCollectionsTitle') }}
              </p>
              <p class="mt-1.5 text-sm font-medium text-[var(--tier-muted)]">
                {{ t('profile.noCollectionsDesc') }}
              </p>
              <router-link
                to="/collections"
                class="btn-street mt-5 bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)]"
              >
                {{ t('profile.openCollectionsPage') }}
              </router-link>
            </div>
          </div>
        </div>
      </section>
    </template>

    <!-- Full Markdown Review Modal -->
    <ReviewModal
      :open="Boolean(activeReview)"
      :rating="activeReview"
      :category="activeReview?.item?.subcategory?.category || null"
      :item-title="activeReview?.item?.title || ''"
      :fallback-author="profile?.user?.username || t('common.anonymous')"
      @close="activeReview = null"
    />

    <!-- Profile Customization Modal (3 Tabs) -->
    <ProfileCustomizeModal
      :open="customizeModalOpen"
      :user="effectiveUser"
      :achievements="mergedAchievements"
      :trophies="userTrophies"
      :initial-tab="customizeModalTab"
      @close="closeCustomizeModal"
      @user-updated="handleUserUpdated"
      @preview-theme="handlePreviewTheme"
    />

    <!-- Interactive 3D Trophy Inspector Modal -->
    <TrophyInspectorModal
      :open="inspector.open"
      :season-code="inspector.code"
      :initial-tier="inspector.tier"
      @close="inspector.open = false"
    />
  </section>
</template>

<script setup>
import { computed, nextTick, onMounted, reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import {
  ArrowUpRight,
  Award,
  Layers,
  LayoutGrid,
  Loader2,
  Maximize2,
  MessageSquareText,
  Plus,
  RotateCcw,
  Search,
  Star,
  Trash2,
  Trophy,
  X,
} from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { formatDate, localeStore, t, translateSeededName } from '@/i18n';
import {
  calculateRatingBreakdown,
  formatScore,
  getCriteriaConfig,
  getCriteriaConfigForCategory,
  getRankFromScore,
  getRankMeta,
  getRankTiers,
} from '@/utils/ranking';
import { isExpandableReview, markdownToPreviewText } from '@/utils/markdown';
import { safePathSegment } from '@/utils/urlSafety';
import {
  getCurrentSeasonFallback,
  getSeasonAsset,
  getSeasonTitle,
  getSeasonTrophyName,
} from '@/data/seasonAssets';
import {
  mergeAchievements,
  mergeUserCustomization,
  normalizeProfileLayout,
} from '@/data/profileAssets';
import ItemCard from '@/components/ItemCard.vue';
import RadarCompareChart from '@/components/RadarCompareChart.vue';
import ReviewModal from '@/components/ReviewModal.vue';
import StreetSelect from '@/components/StreetSelect.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';
import SeasonTrophy3D from '@/components/seasons/SeasonTrophy3D.vue';
import TrophyInspectorModal from '@/components/seasons/TrophyInspectorModal.vue';
import ProfileAchievementsTab from '@/components/profile/ProfileAchievementsTab.vue';
import ProfileCustomizeModal from '@/components/profile/ProfileCustomizeModal.vue';
import ProfileHeroCard from '@/components/profile/ProfileHeroCard.vue';
import ProfileRecapCard from '@/components/profile/ProfileRecapCard.vue';
import ProfileTrophiesTab from '@/components/profile/ProfileTrophiesTab.vue';

const ALLOWED_THEMES = ['diamond', 'platinum', 'gold', 'silver', 'bronze', 'dirt'];

const router = useRouter();
const isRu = computed(() => localeStore.isRu.value);
const seasonFallback = getCurrentSeasonFallback();

const profile = ref(null);
const myCollections = ref([]);
const loading = ref(true);
const errorMsg = ref('');
const loggingOut = ref(false);
const uploadingAvatar = ref(false);
const deletingId = ref('');
const confirmDeleteId = ref('');
const activeReview = ref(null);

const activeTab = ref('overview');
const collectionSubtab = ref('favorites');
const contentHubRef = ref(null);

const ratingSearch = ref('');
const ratingTierFilter = ref('');
const ratingSort = ref('newest');
const onlyWithReview = ref(false);
const favoritesSearch = ref('');
const failedRatingCovers = ref({});

const customizeModalOpen = ref(false);
const customizeModalTab = ref('style');
const previewTheme = ref('');

const inspector = reactive({
  open: false,
  code: seasonFallback.code,
  tier: 'SEASON_CHAMPION',
});

const ratings = computed(() => profile.value?.ratings || []);
const favorites = computed(() => profile.value?.favorites || []);
const createdItems = computed(() => profile.value?.created_items || []);
const userTrophies = computed(() =>
  profile.value?.trophies || profile.value?.season_trophies || []
);

const effectiveUser = computed(() => {
  if (!profile.value?.user) return null;
  const merged = mergeUserCustomization(profile.value.user);
  if (previewTheme.value && ALLOWED_THEMES.includes(previewTheme.value)) {
    return { ...merged, card_theme: previewTheme.value };
  }
  return merged;
});

const activeLayout = computed(() =>
  normalizeProfileLayout(effectiveUser.value?.profile_layout)
);

const mergedAchievements = computed(() =>
  mergeAchievements(profile.value?.achievements || [], {
    ...profile.value,
    user: effectiveUser.value,
    collections: myCollections.value,
  })
);

const unlockedAchievementsCount = computed(
  () => mergedAchievements.value.filter((a) => a.unlocked).length
);

const seasonStats = computed(
  () => profile.value?.season_stats || profile.value?.season_progress || null
);
const activeSeasonCode = computed(
  () => seasonStats.value?.season_code || seasonFallback.code
);
const seasonKxpValue = computed(
  () => Number(seasonStats.value?.season_kxp ?? 0)
);
const activeSeasonTier = computed(() => {
  const stats = seasonStats.value;
  if (stats?.tier) return stats.tier;
  const rankPos = Number(stats?.rank_position ?? 0);
  if (rankPos === 1) return 'SEASON_CHAMPION';
  if (rankPos === 2) return 'TOP_2';
  if (rankPos === 3) return 'TOP_3';
  if (rankPos >= 4 && rankPos <= 20) return 'TOP_20_STICKER';
  return 'FINISHER';
});

const criteriaList = computed(() => getCriteriaConfig());

const mainTabs = computed(() => [
  { key: 'overview', label: t('profile.tabOverview'), count: null, icon: LayoutGrid },
  { key: 'verdicts', label: t('profile.tabVerdicts'), count: ratings.value.length, icon: Star },
  {
    key: 'achievements',
    label: `${t('profile.tabAchievements')} (${mergedAchievements.value.length})`,
    count: unlockedAchievementsCount.value,
    icon: Award,
  },
  { key: 'trophies', label: t('profile.tabTrophies'), count: userTrophies.value.length, icon: Trophy },
  {
    key: 'collection',
    label: t('profile.tabCollection'),
    count: favorites.value.length + createdItems.value.length + myCollections.value.length,
    icon: Layers,
  },
]);

const radarDataset = computed(() => {
  if (!effectiveUser.value) return [];
  return [
    {
      id: effectiveUser.value.id || 'me',
      title: effectiveUser.value.username || t('nav.profile'),
      avg_attributes: profile.value?.stats?.avg_attributes || {},
    },
  ];
});

const criteriaAvgRows = computed(() => {
  const attrs = profile.value?.stats?.avg_attributes || {};
  return criteriaList.value.map((cfg) => {
    const raw = Number(attrs[cfg.key]);
    const valid = Number.isFinite(raw) && raw > 0 ? raw : 0;
    const clamped = Math.min(cfg.max, Math.max(0, valid));
    return {
      ...cfg,
      display: valid > 0 ? clamped.toFixed(1) : '0.0',
      percent: Math.round((clamped / cfg.max) * 100),
    };
  });
});

const strictnessLabel = computed(() => {
  const avg = Number(profile.value?.stats?.avg_score_given || 0);
  if (avg === 0) return t('profile.balancedCritic');
  if (avg < 13) return t('profile.strictCritic');
  if (avg < 19) return t('profile.balancedCritic');
  return t('profile.generousCritic');
});

const tierBreakdown = computed(() => {
  const dist = profile.value?.stats?.tier_distribution || {};
  return getRankTiers().map((tier) => ({
    ...tier,
    count: Math.max(0, Number(dist[tier.key] || 0)),
  }));
});

const tierFilterOptions = computed(() => [
  { value: '', label: t('profile.filterAllRanks') },
  ...getRankTiers().map((tier) => ({ value: tier.key, label: tier.label })),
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

const filteredRatings = computed(() => {
  const query = ratingSearch.value.trim().toLowerCase();
  const tier = ratingTierFilter.value;
  const reviewOnly = onlyWithReview.value;

  const list = ratings.value.filter((r) => {
    if (tier) {
      const rTier = String(r.icon || getRankFromScore(r.result)).toLowerCase();
      if (rTier !== tier) return false;
    }
    if (reviewOnly && (!r.description || !r.description.trim())) return false;
    if (query) {
      const title = String(r.item?.title || '').toLowerCase();
      const desc = String(r.description || '').toLowerCase();
      if (!title.includes(query) && !desc.includes(query)) return false;
    }
    return true;
  });

  const sorted = [...list];
  sorted.sort((a, b) => {
    if (ratingSort.value === 'oldest') {
      return new Date(a.created_at || 0).getTime() - new Date(b.created_at || 0).getTime();
    }
    if (ratingSort.value === 'highest') return Number(b.result || 0) - Number(a.result || 0);
    if (ratingSort.value === 'lowest') return Number(a.result || 0) - Number(b.result || 0);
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

function hasCriterionScore(r, key) {
  const val = r?.[key];
  return val !== null && val !== undefined && Number(val) > 0;
}

function criteriaForRating(r) {
  const cat = r?.item?.subcategory?.category || null;
  const list = getCriteriaConfigForCategory(cat);
  if (cat?.rubric_preset) return list;
  const scored = list.filter((cfg) => hasCriterionScore(r, cfg.key));
  return scored.length > 0 ? scored : list;
}

function ratingPenalty(r) {
  if (r?.penalty_applied !== undefined && r?.penalty_applied !== null) {
    return Number(r.penalty_applied) || 0;
  }
  return calculateRatingBreakdown(r).penalty;
}

function ratingItemRoute(r) {
  const catId =
    r.item?.category_id ||
    r.item?.subcategory?.category_id ||
    r.item?.subcategory?.category?.id ||
    'archive';
  const subId = r.item?.subcategory_id || r.item?.subcategory?.id || 'general';
  return `/categories/${safePathSegment(catId)}/${safePathSegment(subId)}/${safePathSegment(r.item_id)}/rate`;
}

function ratingItemTitle(r) {
  return r.item?.title || t('profile.objectFallback', { id: String(r.item_id).slice(0, 8) });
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

async function jumpToTierFilter(tierKey) {
  ratingTierFilter.value = tierKey;
  activeTab.value = 'verdicts';
  await nextTick();
  contentHubRef.value?.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function openCustomizeModal(tab = 'style') {
  customizeModalTab.value = ['style', 'layout', 'account'].includes(tab) ? tab : 'style';
  previewTheme.value = '';
  customizeModalOpen.value = true;
}

function closeCustomizeModal() {
  customizeModalOpen.value = false;
  previewTheme.value = '';
}

function handlePreviewTheme(themeKey) {
  previewTheme.value = themeKey;
}

function handleUserUpdated(updatedUser) {
  if (profile.value && updatedUser) {
    profile.value = { ...profile.value, user: updatedUser };
  }
  previewTheme.value = '';
}

function openTrophyInspector(tr) {
  inspector.code = tr?.season_code || tr?.code || seasonFallback.code;
  inspector.tier = tr?.tier || 'SEASON_CHAMPION';
  inspector.open = true;
}

async function fetchProfile() {
  loading.value = true;
  errorMsg.value = '';
  try {
    const [profRes, colsRes] = await Promise.allSettled([
      api.get('/auth/profile'),
      api.get('/collections', { params: { mine: true } }),
    ]);

    if (profRes.status !== 'fulfilled') {
      throw profRes.reason;
    }
    const data = profRes.value.data;
    profile.value = data;
    if (data?.user) {
      authStore.updateUser(mergeUserCustomization(data.user));
    }
    if (colsRes.status === 'fulfilled') {
      myCollections.value = Array.isArray(colsRes.value.data) ? colsRes.value.data : [];
    } else if (Array.isArray(data?.collections)) {
      myCollections.value = data.collections;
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
      authStore.updateUser(mergeUserCustomization(data.user));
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
    const merged = mergeUserCustomization(data);
    authStore.updateUser(merged);
    if (profile.value) {
      profile.value = { ...profile.value, user: merged };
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
    await api.delete(`/ratings/${safePathSegment(id)}`);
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
    const { data } = await api.post(`/items/${safePathSegment(item.id)}/favorite`);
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
