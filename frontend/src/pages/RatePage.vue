<template>
  <section class="relative mx-auto max-w-7xl px-5 py-10 sm:px-8 sm:py-14 lg:px-10">
    <!-- Tier-Synced WebGL Aurora & Rays Backdrop (teleported to body behind UI) -->
    <Teleport to="body">
      <ShaderTierBackdrop
        :tier-key="heroTierKey"
        :bg-color="colorStore.bgColor"
        :accent-color="colorStore.accentColor"
        :logo-color="colorStore.logoColor"
        :bar-color="colorStore.barColor"
      />
      <ChromeStage3D
        v-if="canUseWebGL"
        preset="tier"
        :tier-key="heroTierKey"
        class="pointer-events-none fixed inset-0 z-0 hidden h-full w-full opacity-80 lg:block"
      />
    </Teleport>

    <!-- SVG Liquid Glass Distortion Filter -->
    <svg class="pointer-events-none absolute h-0 w-0 overflow-hidden" aria-hidden="true">
      <defs>
        <filter id="glass-distortion" x="-10%" y="-10%" width="120%" height="120%">
          <feTurbulence
            ref="turbulenceRef"
            type="fractalNoise"
            baseFrequency="0.012 0.016"
            numOctaves="2"
            seed="7"
            result="noise"
          />
          <feGaussianBlur in="noise" stdDeviation="1.4" result="blurred" />
          <feDisplacementMap
            in="SourceGraphic"
            in2="blurred"
            scale="14"
            xChannelSelector="R"
            yChannelSelector="G"
          />
        </filter>
      </defs>
    </svg>

    <!-- Loading Skeleton -->
    <div v-if="loading" class="space-y-8">
      <div class="h-6 w-64 animate-pulse rounded-full bg-[var(--kr-skeleton)]" />
      <div class="h-72 animate-pulse rounded-[24px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)]" />
      <div class="grid gap-8 lg:grid-cols-12">
        <div class="h-96 animate-pulse rounded-[24px] bg-[var(--kr-surface-soft)] lg:col-span-7" />
        <div class="h-96 animate-pulse rounded-[24px] bg-[var(--kr-surface-soft)] lg:col-span-5" />
      </div>
    </div>

    <!-- Error State -->
    <div v-else-if="errorMsg" class="card-poster bg-[var(--kr-danger-bg)] p-10 text-center">
      <h1 class="font-display text-3xl font-extrabold text-[var(--tier-ink)]">{{ t('rate.notFoundTitle') }}</h1>
      <p class="mt-2 text-sm font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">{{ errorMsg }}</p>
      <div class="mt-6 flex justify-center gap-3">
        <button
          type="button"
          class="btn-street bg-[var(--kr-surface)] px-5 py-2.5 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
          @click="loadAll"
        >
          {{ t('common.retry') }}
        </button>
        <router-link
          to="/categories"
          class="btn-street bg-[var(--tier-accent)] px-5 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
        >
          {{ t('rate.backToCatalog') }}
        </router-link>
      </div>
    </div>

    <!-- Main Object Stage -->
    <template v-else-if="item">
      <!-- Breadcrumbs -->
      <nav
        class="flex flex-wrap items-center gap-2 font-mono text-xs font-bold uppercase text-[var(--tier-ink)]"
        :aria-label="t('nav.breadcrumb')"
      >
        <router-link to="/" class="rounded-full border border-transparent px-2.5 py-0.5 transition-colors hover:border-[var(--kr-outline)] hover:bg-[var(--tier-surface)]">
          {{ t('nav.home') }}
        </router-link>
        <span>/</span>
        <router-link to="/categories" class="rounded-full border border-transparent px-2.5 py-0.5 transition-colors hover:border-[var(--kr-outline)] hover:bg-[var(--tier-surface)]">
          {{ t('nav.catalog') }}
        </router-link>
        <template v-if="resolvedCatId">
          <span>/</span>
          <router-link
            :to="`/categories/${resolvedCatId}`"
            class="max-w-full rounded-full border border-transparent px-2.5 py-0.5 transition-colors [overflow-wrap:anywhere] hover:border-[var(--kr-outline)] hover:bg-[var(--tier-surface)]"
          >
            {{ item.subcategory?.category?.name ? translateSeededName(item.subcategory.category.name) : t('catalog.categoryFallback') }}
          </router-link>
        </template>
        <template v-if="resolvedSubId">
          <span>/</span>
          <router-link
            :to="`/categories/${resolvedCatId || 'all'}/${resolvedSubId}`"
            class="max-w-full rounded-full border border-transparent px-2.5 py-0.5 transition-colors [overflow-wrap:anywhere] hover:border-[var(--kr-outline)] hover:bg-[var(--tier-surface)]"
          >
            {{ item.subcategory?.name ? translateSeededName(item.subcategory.name) : t('catalog.subcategoryFallback') }}
          </router-link>
        </template>
        <span>/</span>
        <span class="max-w-full rounded-full border border-[var(--kr-outline)] bg-[var(--tier-surface)] px-4 py-1 [overflow-wrap:anywhere]">
          {{ item.title }}
        </span>
      </nav>

      <!-- =================================================================
           BAND 1: UNIFIED COLLECTIBLE HERO STAGE
           Poster + Info + Giant Liquid Glass 3D Medal + Vertical Foil Spine
           ================================================================= -->
      <div
        ref="heroStageRef"
        class="card-tier relative mt-5 flex flex-row overflow-visible"
        :class="`card-tier-${heroTierKey}`"
      >
        <!-- Top Masking Tape Accent -->
        <div
          class="street-tape pointer-events-none absolute -top-3 left-10 z-20 h-6 w-24 -rotate-3 rounded-full"
          aria-hidden="true"
        />

        <!-- Clipped Inner Container (prevents side-border-on-rounded-card artifacts) -->
        <div class="relative flex min-w-0 flex-1 flex-row overflow-hidden rounded-[22px]">
          <!-- Hero Main Content Area -->
          <div
            class="relative flex min-w-0 flex-1 flex-col gap-7 p-6 sm:p-8 lg:flex-row lg:gap-10"
            :class="isLongDescription ? 'lg:items-start' : 'lg:items-center'"
          >
            <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
            <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />
            <!-- Tier Texture Overlay -->
            <div
              v-if="heroTierKey === 'diamond' || heroTierKey === 'platinum'"
              class="foil-glitter-light pointer-events-none absolute inset-0 opacity-35"
              aria-hidden="true"
            />
            <div
              v-else-if="heroTierKey === 'gold'"
              class="foil-glitter-gold pointer-events-none absolute inset-0 opacity-65"
              aria-hidden="true"
            />
            <div
              v-else-if="heroTierKey === 'dirt'"
              class="bg-halftone pointer-events-none absolute inset-0 opacity-40"
              aria-hidden="true"
            />

            <!-- Left: Compact Crisp Cover Frame -->
            <div class="relative z-10 mx-auto w-full max-w-[230px] shrink-0 sm:max-w-[244px] lg:mx-0">
              <div class="relative aspect-[3/4] w-full overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--tier-surface)] shadow-[4px_4px_0px_var(--kr-shadow)]">
                <img
                  v-if="coverUrl && !coverFailed"
                  :src="coverUrl"
                  :alt="item.title"
                  crossOrigin="anonymous"
                  class="h-full w-full object-cover"
                  @error="coverFailed = true"
                />
                <div v-else class="bg-halftone relative flex h-full w-full flex-col items-center justify-center p-4 text-center">
                  <div
                    class="flex aspect-square w-[86%] flex-col items-center justify-center rounded-full border-2 border-dashed border-[var(--kr-outline)]/40 p-3"
                    :class="heroIsDark ? 'bg-[#141A29]/90' : 'bg-[#FFFBFB]/80'"
                  >
                    <span
                      class="font-display text-xl font-extrabold tracking-tight"
                      :class="heroIsDark ? 'text-white/40' : 'text-[#240A07]/60'"
                    >
                      KOCKERS
                    </span>
                    <span class="mt-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-2.5 py-0.5 font-mono text-[9px] font-bold uppercase tracking-widest text-[var(--tier-muted)]">
                      {{ t('rate.editionNoCover') }}
                    </span>
                  </div>
                </div>

                <!-- Favorite Toggle Button -->
                <button
                  type="button"
                  :disabled="favLoading"
                  :aria-label="item.is_favorite ? t('rate.removeFavorite') : t('rate.saveFavorite')"
                  class="btn-street absolute right-2.5 top-2.5 z-20 px-3 py-1.5 text-xs"
                  :class="
                    item.is_favorite
                      ? themeStore.isDark.value
                        ? 'bg-[var(--tier-logo)] text-[#111014]'
                        : 'bg-[var(--tier-logo)] text-[#FFFBFB]'
                      : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]'
                  "
                  @click="toggleFavorite"
                >
                  <Heart class="h-3.5 w-3.5" :class="item.is_favorite ? 'fill-current' : ''" />
                  <span>{{ item.is_favorite ? t('rate.savedItem') : t('rate.saveItem') }}</span>
                </button>
              </div>
            </div>

            <!-- Center: Title, Taxonomy & Description -->
            <div class="relative z-10 min-w-0 flex-1">
              <div class="flex flex-wrap items-center gap-2">
                <span
                  v-if="item.subcategory?.category?.name"
                  class="max-w-full rounded-full border px-3 py-0.5 font-mono text-[11px] font-bold uppercase [overflow-wrap:anywhere]"
                  :class="
                    heroIsDark
                      ? 'border-white/30 bg-white/10 text-[#E6F7FF]'
                      : 'border-[#240A07] bg-[#FFFBFB]/85 text-[var(--tier-muted)]'
                  "
                >
                  {{ translateSeededName(item.subcategory.category.name) }}
                </span>
                <span
                  v-if="item.subcategory?.name"
                  class="max-w-full rounded-full border border-[var(--kr-outline)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase [overflow-wrap:anywhere]"
                  :style="{ backgroundColor: colorStore.accentColor, color: colorStore.contrastInk }"
                >
                  {{ translateSeededName(item.subcategory.name) }}
                </span>
                <span
                  v-if="hasRatings"
                  class="sticker-diecut-sm rounded-full border px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
                  :class="
                    heroIsDark
                      ? 'border-[#A4FBF4]/50 bg-[#13162D] text-[#A4FBF4]'
                      : 'border-[#240A07] bg-[var(--tier-surface)] text-[var(--tier-ink)]'
                  "
                >
                  <ScrambleText :text="currentRankMeta.edition" trigger="mount" />
                </span>
              </div>

              <h1
                class="mt-3 font-display text-3xl font-extrabold leading-tight [overflow-wrap:anywhere] sm:text-4xl lg:text-5xl"
                :class="heroIsDark ? 'text-[#FFFBFB]' : 'text-[var(--tier-ink)]'"
              >
                {{ item.title }}
              </h1>

              <p
                v-if="item.description"
                class="mt-3 max-w-full whitespace-pre-line text-sm font-medium leading-relaxed [overflow-wrap:anywhere] sm:text-base"
                :class="heroIsDark ? 'text-white/80' : 'text-[var(--tier-muted)]'"
              >
                {{ item.description }}
              </p>

              <!-- Action / Telemetry Strip -->
              <div class="mt-5 flex flex-wrap items-center gap-3">
                <button
                  v-if="!alreadyRated?.already_rated"
                  type="button"
                  class="btn-street bg-[var(--tier-accent)] px-5 py-2.5 text-xs uppercase tracking-wider text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                  @click="scrollToRatingConsole"
                >
                  <Sparkles class="h-4 w-4" />
                  <span>{{ authStore.isAuth.value ? t('rate.rateNow') : t('rate.signInToRate') }}</span>
                </button>
                <div
                  v-else
                  class="inline-flex items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] px-4 py-2 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)] shadow-[3px_3px_0px_var(--kr-shadow)]"
                >
                  <span>{{ t('rate.yourVerdictBadge', { score: formatScore(alreadyRated.rating?.result) }) }}</span>
                </div>

                <span
                  class="font-mono text-xs font-bold uppercase tracking-wider"
                  :class="heroIsDark ? 'text-white/70' : 'text-[var(--tier-muted)]'"
                >
                  {{ tp('rate.verdictsLogged', item.ratings_count || 0) }}
                </span>
              </div>
            </div>

            <!-- Right: Liquid Glass Trophy Pedestal (Giant 3D Medal + Community Score) -->
            <div
              class="relative z-10 shrink-0 rounded-[22px] border-2 border-[var(--kr-outline)] p-6 shadow-[4px_4px_0px_var(--kr-shadow)] lg:w-[276px]"
              :style="{ backgroundColor: colorStore.isDynamic ? colorStore.blockColor : 'var(--kr-surface-soft)' }"
            >
              <!-- Liquid Glass Distortion Sheen Layer -->
              <div class="pointer-events-none absolute inset-0 overflow-hidden rounded-[20px]" aria-hidden="true">
                <div
                  class="absolute inset-0 opacity-45 backdrop-blur-md"
                  :style="glassSheenStyle"
                />
              </div>

              <div class="relative z-10 flex flex-col items-center justify-between gap-4 text-center sm:flex-row sm:text-right lg:flex-col lg:text-center">
                <!-- Giant Spinning 3D Medal + Starburst -->
                <div class="group relative flex h-32 w-32 shrink-0 items-center justify-center sm:h-36 sm:w-36">
                  <img
                    :src="currentRankMeta.svg"
                    alt=""
                    aria-hidden="true"
                    class="animate-spin-slow group-hover-spin-fast absolute inset-0 h-full w-full object-contain drop-shadow-[4px_4px_0px_var(--kr-shadow)]"
                  />
                  <img
                    :src="currentRankMeta.gif"
                    :alt="currentRankMeta.label"
                    class="medal-gif medal-gif-hover relative z-10 h-28 w-28 object-contain sm:h-32 sm:w-32"
                  />
                </div>

                <div class="flex min-w-0 flex-col items-center sm:items-end lg:items-center">
                  <span
                    class="inline-block whitespace-nowrap rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest shadow-[2px_2px_0px_var(--kr-shadow)]"
                    :style="
                      hasRatings
                        ? { backgroundColor: currentRankMeta.bg, color: currentRankMeta.text }
                        : { backgroundColor: 'var(--kr-surface)', color: 'var(--tier-ink)' }
                    "
                  >
                    {{ hasRatings ? t('ranking.tierSuffix', { label: currentRankMeta.label }) : t('ranking.awaitingVotes') }}
                  </span>

                  <div class="mt-2 flex items-baseline gap-1.5">
                    <span class="font-mono text-4xl font-bold tracking-tight tabular-nums text-[var(--tier-ink)]">
                      <CountUpScore
                        v-if="hasRatings"
                        :value="Number(item.avg_result)"
                        :decimals="2"
                      />
                      <template v-else>—</template>
                    </span>
                    <span class="font-mono text-xs font-bold text-[var(--tier-muted)]">{{ t('common.outOf25') }}</span>
                  </div>

                  <p class="mt-1 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                    {{ t('ranking.bracket', { range: currentRankMeta.range }) }}
                  </p>
                </div>
              </div>
            </div>
          </div>

          <!-- Hairline Divider (separate from rounded container) -->
          <div
            class="hidden w-[2px] shrink-0 bg-[var(--kr-outline)] sm:block"
            aria-hidden="true"
          />

          <!-- Far-Right Vertical Collectible Foil Spine -->
          <div
            class="foil-sheen relative hidden w-10 shrink-0 flex-col items-center justify-between overflow-hidden py-6 select-none sm:flex"
            :class="`foil-spine-${heroTierKey}`"
            aria-hidden="true"
          >
            <div class="flex flex-col items-center gap-3">
              <span class="font-display text-xs font-extrabold leading-none">K</span>
              <span class="writing-vertical font-mono text-[10px] font-bold uppercase tracking-[0.24em]">
                {{ hasRatings ? `KOCKERS // ${currentRankMeta.label}` : t('rate.spineOpen') }}
              </span>
            </div>
            <div class="flex flex-col items-center gap-2">
              <span class="h-6 w-[1.5px] bg-current opacity-35" />
              <span class="writing-vertical font-mono text-[11px] font-bold tracking-wider">
                {{ hasRatings ? currentRankMeta.tierCode : t('ranking.newCode') }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- =================================================================
           BAND 2: ERGONOMIC RATING STUDIO (Left 7 cols) + STICKY RAIL (Right 5 cols)
           ================================================================= -->
      <div ref="ratingConsoleRef" class="mt-12 grid items-start gap-8 sm:gap-10 lg:grid-cols-12">
        <!-- LEFT (7 cols): Interactive Tactile Rating Console / Locked Verdict / Guest CTA -->
        <div class="min-w-0 lg:col-span-7">
          <!-- Guest Login Prompt -->
          <div v-if="!authStore.isAuth.value" class="card-poster bg-halftone p-7 text-center sm:p-10">
            <span class="inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)]">
              {{ t('rate.memberAccess') }}
            </span>
            <h2 class="mt-3 font-display text-2xl font-extrabold text-[var(--tier-ink)] sm:text-3xl">
              {{ t('rate.rateThisItem') }}
            </h2>
            <p class="mx-auto mt-2 max-w-md text-sm font-medium text-[var(--tier-muted)]">
              {{ t('rate.guestPrompt') }}
            </p>
            <div class="mt-6 flex flex-wrap justify-center gap-3">
              <router-link
                :to="{ name: 'login', query: { redirect: route.fullPath } }"
                class="btn-street bg-[var(--tier-accent)] px-6 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
              >
                {{ t('rate.signInToRateBtn') }}
              </router-link>
              <router-link
                to="/registration"
                class="btn-street bg-[var(--kr-surface)] px-6 py-3 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
              >
                {{ t('nav.signUp') }}
              </router-link>
            </div>
          </div>

          <!-- User Already Rated Ticket -->
          <div
            v-else-if="alreadyRated?.already_rated && alreadyRated.rating"
            class="card-poster p-6 sm:p-7"
          >
            <div class="flex flex-wrap items-center justify-between gap-4 border-b-2 border-dashed border-[var(--kr-outline)]/30 pb-5">
              <div>
                <span class="inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-contrast-ink)]">
                  {{ t('rate.ratingSubmitted') }}
                </span>
                <h2 class="mt-2 font-display text-2xl font-extrabold text-[var(--tier-ink)] sm:text-3xl">
                  {{ t('rate.yourScorecard') }}
                </h2>
              </div>

              <div class="flex items-center gap-3">
                <div class="relative flex h-20 w-20 shrink-0 items-center justify-center">
                  <img
                    :src="myRankMeta.svg"
                    alt=""
                    aria-hidden="true"
                    class="animate-spin-slow absolute inset-0 h-full w-full object-contain drop-shadow-[2px_2px_0px_var(--kr-shadow)]"
                  />
                  <img
                    :src="myRankMeta.gif"
                    :alt="myRankMeta.label"
                    class="medal-gif relative z-10 h-16 w-16 object-contain"
                  />
                </div>
                <div
                  class="rounded-full border-2 border-[var(--kr-outline)] px-4 py-2 text-right shadow-[3px_3px_0px_var(--kr-shadow)]"
                  :style="{ backgroundColor: myRankMeta.bg, color: myRankMeta.text }"
                >
                  <p class="font-mono text-[10px] font-bold uppercase leading-none opacity-85">
                    {{ myRankMeta.label }}
                  </p>
                  <p class="font-mono text-2xl font-bold leading-tight">
                    {{ formatScore(alreadyRated.rating.result) }}
                  </p>
                </div>
              </div>
            </div>

            <div class="mt-5 grid gap-3 sm:grid-cols-2">
              <div
                v-for="cfg in criteriaList"
                :key="cfg.key"
                class="flex items-center justify-between gap-2 rounded-full border-2 border-[var(--kr-outline)]/25 bg-[var(--tier-surface)] px-4 py-2.5"
              >
                <div class="min-w-0">
                  <span class="block truncate font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                    {{ cfg.label }}
                  </span>
                  <span
                    v-if="hasRatings && communityAvgFor(cfg.key) !== null"
                    class="block font-mono text-[10px] font-bold text-[var(--tier-muted)]/75"
                  >
                    {{ t('common.avg') }} {{ communityAvgFor(cfg.key) }}
                  </span>
                </div>
                <span class="shrink-0 whitespace-nowrap rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-xs font-bold text-[var(--tier-ink)]">
                  {{ alreadyRated.rating[cfg.key] }} / {{ cfg.max }}
                </span>
              </div>
            </div>

            <div
              v-if="alreadyRated.rating.description"
              class="mt-5 overflow-hidden rounded-[22px] border-2 border-[var(--kr-outline)]/30 bg-[var(--tier-surface)] p-4"
            >
              <p class="line-clamp-4 text-sm font-medium leading-relaxed text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                {{ markdownToPreviewText(alreadyRated.rating.description) }}
              </p>
              <button
                type="button"
                class="mt-2.5 inline-flex cursor-pointer items-center gap-1.5 font-mono text-xs font-bold uppercase text-[var(--tier-logo)] transition-colors hover:text-[var(--tier-ink)] hover:underline"
                @click="openReviewModal({ ...alreadyRated.rating, user: alreadyRated.rating.user || authStore.user.value })"
              >
                <Maximize2 class="h-3.5 w-3.5" />
                <span>{{ t('review.readFull') }}</span>
              </button>
            </div>

            <button
              type="button"
              :disabled="deletingRating"
              class="btn-street mt-6 w-full bg-[var(--kr-danger-bg)] px-5 py-3 text-sm text-[var(--kr-crimson)] hover:opacity-90"
              @click="handleDeleteRating(alreadyRated.rating.id)"
            >
              <Trash2 class="h-4 w-4" />
              <span>{{ deletingRating ? t('rate.removing') : t('rate.deleteRatingAndRerate') }}</span>
            </button>
          </div>

          <!-- ERGONOMIC ONE-TAP RATING STUDIO -->
          <SpotlightCard
            v-else
            as="form"
            clip-class="rounded-[24px]"
            class="card-poster p-5 sm:p-7"
            @submit.prevent="submitRating"
          >
            <div class="flex flex-wrap items-end justify-between gap-4 border-b-2 border-[var(--kr-outline)] pb-4">
              <div>
                <span class="font-mono text-[11px] font-bold uppercase tracking-widest text-[var(--tier-muted)]">
                  {{ t('rate.studioEyebrow') }}
                </span>
                <h2 class="mt-0.5 font-display text-2xl font-extrabold text-[var(--tier-ink)] sm:text-3xl">
                  {{ t('rate.rateThisItem') }}
                </h2>
              </div>

              <!-- Quick Mood Presets (1-click starting baseline) -->
              <div class="flex flex-wrap items-center gap-1.5">
                <span class="mr-1 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]/75">
                  {{ t('rate.presetLabel') }}
                </span>
                <button
                  v-for="preset in SCORE_PRESETS"
                  :key="preset.id"
                  type="button"
                  class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-surface)] px-3.5 py-1.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)] shadow-[2px_2px_0px_var(--kr-shadow)] transition-all hover:-translate-y-0.5 hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)] active:translate-y-0"
                  @click="applyPreset(preset.values)"
                >
                  {{ preset.label }}
                </button>
              </div>
            </div>

            <!-- 6 Core Criteria (1..5 Tactile Number Pads in crisp 2-col grid) -->
            <div class="mt-5 grid gap-3.5 sm:grid-cols-2">
              <div
                v-for="cfg in coreCriteria"
                :key="cfg.key"
                class="flex flex-col justify-between rounded-[22px] border-2 border-[var(--kr-outline)]/35 bg-[var(--tier-surface)]/80 p-3.5 transition-colors hover:border-[var(--kr-outline)]"
              >
                <div class="flex items-start justify-between gap-2">
                  <div>
                    <div class="flex items-center gap-1.5">
                      <span class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                        {{ cfg.label }}
                      </span>
                      <span class="rounded-full border border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[9px] font-bold text-[var(--tier-muted)]">
                        ×{{ cfg.weight.toFixed(2) }}
                      </span>
                    </div>
                    <p class="mt-0.5 text-[11px] font-medium leading-snug text-[var(--tier-muted)]/85">
                      {{ cfg.hint }}
                    </p>
                  </div>

                  <span
                    v-if="hasRatings && communityAvgFor(cfg.key) !== null"
                    class="shrink-0 rounded-full border border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold text-[var(--tier-muted)]"
                    :title="t('rate.communityAvgTitle')"
                  >
                    {{ t('common.avg') }} {{ communityAvgFor(cfg.key) }}
                  </span>
                </div>

                <!-- 1..5 Tactile Clickable Buttons -->
                <div
                  class="mt-3 grid grid-cols-5 gap-1.5"
                  role="radiogroup"
                  :aria-label="cfg.label"
                >
                  <button
                    v-for="val in 5"
                    :key="val"
                    type="button"
                    role="radio"
                    :aria-checked="form[cfg.key] === val"
                    class="flex h-10 cursor-pointer items-center justify-center rounded-full border-2 font-mono text-sm font-bold transition-all"
                    :class="
                      form[cfg.key] === val
                        ? 'border-[var(--kr-outline)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)] -translate-y-0.5'
                        : val < form[cfg.key]
                          ? 'border-[var(--kr-outline)]/50 bg-[var(--tier-accent-soft)] text-[var(--tier-ink)] hover:border-[var(--kr-outline)]'
                          : 'border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] text-[var(--tier-muted)] hover:border-[var(--kr-outline)] hover:bg-[var(--tier-surface)]'
                    "
                    @click="form[cfg.key] = val"
                  >
                    {{ val }}
                  </button>
                </div>
              </div>
            </div>

            <!-- 7th Criterion: Impression (1..10 Full-Width Tactile Bar) -->
            <div class="mt-3.5 rounded-[22px] border-2 border-[var(--kr-outline)]/35 bg-[var(--tier-surface)]/80 p-4">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <div class="flex items-center gap-1.5">
                    <span class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                      {{ impressionCriteria.label }}
                    </span>
                    <span class="rounded-full border border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[9px] font-bold text-[var(--tier-muted)]">
                      ×{{ impressionCriteria.weight.toFixed(2) }}
                    </span>
                  </div>
                  <p class="mt-0.5 text-[11px] font-medium text-[var(--tier-muted)]/85">
                    {{ impressionCriteria.hint }}
                  </p>
                </div>

                <div class="flex items-center gap-2">
                  <span
                    v-if="hasRatings && communityAvgFor('impression') !== null"
                    class="rounded-full border border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold text-[var(--tier-muted)]"
                  >
                    {{ t('common.avg') }} {{ communityAvgFor('impression') }}
                  </span>
                  <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-xs font-bold text-[var(--tier-ink)]">
                    {{ form.impression }} / 10
                  </span>
                </div>
              </div>

              <div
                class="mt-3 grid grid-cols-5 gap-1.5 sm:grid-cols-10"
                role="radiogroup"
                :aria-label="impressionCriteria.label"
              >
                <button
                  v-for="val in 10"
                  :key="val"
                  type="button"
                  role="radio"
                  :aria-checked="form.impression === val"
                  class="flex h-10 cursor-pointer items-center justify-center rounded-full border-2 font-mono text-sm font-bold transition-all"
                  :class="
                    form.impression === val
                      ? 'border-[var(--kr-outline)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)] -translate-y-0.5'
                      : val < form.impression
                        ? 'border-[var(--kr-outline)]/50 bg-[var(--tier-accent-soft)] text-[var(--tier-ink)] hover:border-[var(--kr-outline)]'
                        : 'border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] text-[var(--tier-muted)] hover:border-[var(--kr-outline)] hover:bg-[var(--tier-surface)]'
                  "
                  @click="form.impression = val"
                >
                  {{ val }}
                </button>
              </div>
            </div>

            <!-- Optional Markdown Review Editor (Unlimited Length) -->
            <div class="mt-5">
              <div class="mb-2 flex flex-wrap items-center justify-between gap-2">
                <label
                  for="rating-comment"
                  class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]"
                >
                  {{ t('rate.reviewLabel') }}
                </label>

                <div class="flex items-center gap-2">
                  <span class="font-mono text-[10px] font-bold text-[var(--tier-muted)]/75">
                    {{ t('rate.charsNoLimit', { count: form.description.length }) }}
                  </span>
                  <div class="inline-flex rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-surface)] p-0.5">
                    <button
                      type="button"
                      class="cursor-pointer rounded-full px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase transition-colors"
                      :class="
                        reviewTab === 'write'
                          ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                          : 'text-[var(--tier-muted)] hover:text-[var(--tier-ink)]'
                      "
                      @click="reviewTab = 'write'"
                    >
                      {{ t('rate.writeTab') }}
                    </button>
                    <button
                      type="button"
                      class="cursor-pointer rounded-full px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase transition-colors"
                      :class="
                        reviewTab === 'preview'
                          ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                          : 'text-[var(--tier-muted)] hover:text-[var(--tier-ink)]'
                      "
                      @click="reviewTab = 'preview'"
                    >
                      {{ t('rate.previewTab') }}
                    </button>
                  </div>
                </div>
              </div>

              <!-- Compact Markdown Formatting Bar -->
              <div
                v-if="reviewTab === 'write'"
                class="mb-2 flex flex-wrap items-center gap-1.5"
              >
                <button
                  v-for="tool in MD_TOOLS"
                  :key="tool.id"
                  type="button"
                  :aria-label="tool.title"
                  class="cursor-pointer rounded-full border border-[var(--kr-outline)]/40 bg-[var(--tier-surface)] px-3 py-1 font-mono text-[11px] font-bold text-[var(--tier-ink)] transition-colors hover:border-[var(--kr-outline)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                  @click="insertMarkdown(tool)"
                >
                  {{ tool.label }}
                </button>
              </div>

              <textarea
                v-if="reviewTab === 'write'"
                id="rating-comment"
                ref="reviewTextareaRef"
                v-model="form.description"
                rows="4"
                :placeholder="t('rate.reviewPlaceholder')"
                class="input-street resize-y font-sans"
              />

              <div
                v-else
                class="min-h-[120px] max-h-72 overflow-y-auto rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-4 shadow-[3px_3px_0px_var(--kr-shadow)]"
              >
                <div
                  v-if="form.description.trim()"
                  class="md-prose text-sm text-[var(--tier-ink)]"
                  v-html="reviewPreviewHtml"
                />
                <p v-else class="font-mono text-xs uppercase text-[var(--tier-muted)]/70">
                  {{ t('rate.markdownEmpty') }}
                </p>
              </div>
            </div>

            <div
              v-if="submitError"
              class="mt-4 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-3 text-sm font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]"
            >
              {{ submitError }}
            </div>

            <MagneticWrap :strength="0.2" :max-offset="6" class="mt-5 w-full">
              <button
                ref="submitBtnRef"
                type="submit"
                :disabled="submittingRating"
                class="btn-street w-full bg-[var(--tier-accent)] px-6 py-4 text-sm uppercase tracking-wider text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
              >
                <Sparkles class="h-4 w-4" />
                <span>
                  {{
                    submittingRating
                      ? t('rate.submitting')
                      : t('rate.submitTierRating', { rank: previewRankMeta.label, score: formatScore(previewScore) })
                  }}
                </span>
              </button>
            </MagneticWrap>
          </SpotlightCard>
        </div>

        <!-- RIGHT (5 cols, STICKY): Live Morphing Collectible Preview + Community Breakdown -->
        <aside class="min-w-0 space-y-6 lg:sticky lg:top-24 lg:col-span-5">
          <!-- LIVE MORPHING 3D MEDAL PREVIEW (Visible while actively rating!) -->
          <TiltHoloCard
            v-if="authStore.isAuth.value && !alreadyRated?.already_rated"
            :max-tilt="4.5"
            :scale="1.008"
            :tier="previewRankMeta.key"
          >
            <div
              ref="previewCardRef"
              class="card-tier relative flex flex-row overflow-visible"
              :class="`card-tier-${previewRankMeta.key}`"
            >
              <div class="relative flex min-w-0 flex-1 flex-row overflow-hidden rounded-[22px]">
                <div class="relative min-w-0 flex-1 p-5">
                  <div
                    class="pointer-events-none absolute inset-0 overflow-hidden"
                    aria-hidden="true"
                  >
                    <div
                      v-if="previewRankMeta.key === 'diamond' || previewRankMeta.key === 'platinum'"
                      class="foil-glitter-light h-full w-full opacity-35"
                    />
                    <div
                      v-else-if="previewRankMeta.key === 'gold'"
                      class="foil-glitter-gold h-full w-full opacity-65"
                    />
                    <div
                      class="card-foil-glare"
                      :class="`card-foil-glare-${previewRankMeta.key}`"
                    />
                  </div>

                  <div class="relative z-10 flex items-center justify-between gap-4">
                    <div>
                      <span
                        class="font-mono text-[10px] font-bold uppercase tracking-widest"
                        :class="
                          previewRankMeta.isDarkCard
                            ? 'text-[#A4FBF4]'
                            : previewIsDark
                              ? 'text-[var(--tier-accent)]'
                              : 'text-[#4E140E]'
                        "
                      >
                        {{ t('rate.livePreviewBadge') }}
                      </span>

                      <div class="mt-1 flex items-baseline gap-1.5">
                        <span
                          class="font-mono text-4xl font-bold tracking-tight tabular-nums"
                          :class="previewIsDark ? 'text-[#FFFBFB]' : 'text-[#240A07]'"
                        >
                          <CountUpScore
                            :value="previewScore"
                            :decimals="2"
                            :duration="280"
                          />
                        </span>
                        <span
                          class="font-mono text-xs font-bold"
                          :class="previewIsDark ? 'text-white/65' : 'text-[#4E140E]'"
                        >
                          {{ t('common.outOf25') }}
                        </span>
                      </div>

                      <span
                        class="mt-2 inline-block rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest shadow-[2px_2px_0px_var(--kr-shadow)]"
                        :style="{ backgroundColor: previewRankMeta.bg, color: previewRankMeta.text }"
                      >
                        {{ previewRankMeta.label }} · {{ previewRankMeta.edition }}
                      </span>
                    </div>

                    <!-- Live Giant Morphing 3D Medal -->
                    <div class="tilt-parallax-medal relative flex h-28 w-28 shrink-0 items-center justify-center">
                      <img
                        :src="previewRankMeta.svg"
                        alt=""
                        aria-hidden="true"
                        class="animate-spin-slow absolute inset-0 h-full w-full object-contain"
                        :class="
                          previewRankMeta.key === 'platinum'
                            ? 'drop-shadow-[0_0_8px_rgba(185,214,248,0.65)]'
                            : 'drop-shadow-[3px_3px_0px_var(--kr-shadow)]'
                        "
                      />
                      <img
                        :src="previewRankMeta.gif"
                        :alt="previewRankMeta.label"
                        class="medal-gif relative z-10 h-24 w-24 object-contain"
                      />
                    </div>
                  </div>

                  <!-- Next Tier Progress Hint -->
                  <div
                    class="relative z-10 mt-4 border-t pt-3"
                    :class="previewIsDark ? 'border-white/20' : 'border-dashed border-[#240A07]/25'"
                  >
                    <div class="flex items-center justify-between font-mono text-[10px] font-bold uppercase">
                      <span :class="previewIsDark ? 'text-white/75' : 'text-[#4E140E]'">
                        {{ nextTierHint }}
                      </span>
                      <span
                        :class="
                          previewRankMeta.isDarkCard
                            ? 'text-[#A4FBF4]'
                            : previewIsDark
                              ? 'text-[var(--tier-accent)]'
                              : 'text-[#240A07]'
                        "
                      >
                        {{ previewPercent }}%
                      </span>
                    </div>
                    <div
                      class="mt-1.5 h-2.5 w-full overflow-hidden rounded-full border border-[var(--kr-outline)]"
                      :class="previewIsDark ? 'bg-white/10' : 'bg-[#FFFBFB]/90'"
                    >
                      <div
                        class="h-full rounded-full bg-[var(--tier-accent)] transition-all duration-200"
                        :style="{ width: `${previewPercent}%` }"
                      />
                    </div>
                  </div>
                </div>

                <!-- Hairline Divider (separate from rounded container) -->
                <div
                  class="w-[2px] shrink-0 bg-[var(--kr-outline)]"
                  aria-hidden="true"
                />

                <!-- Vertical Live Morphing Foil Spine -->
                <div
                  class="foil-sheen relative flex w-8 shrink-0 flex-col items-center justify-between overflow-hidden py-4 select-none"
                  :class="`foil-spine-${previewRankMeta.key}`"
                  aria-hidden="true"
                >
                  <span class="writing-vertical font-mono text-[10px] font-bold uppercase tracking-[0.2em]">
                    {{ previewRankMeta.label }}
                  </span>
                  <span class="writing-vertical font-mono text-[10px] font-bold">
                    {{ previewRankMeta.tierCode }}
                  </span>
                </div>
              </div>
            </div>
          </TiltHoloCard>

          <!-- Community Criteria Breakdown -->
          <Chart
            :avg-attributes="item.avg_attributes"
            :title="t('criteria.sectionTitle')"
            :progress-color="colorStore.isDynamic ? colorStore.barColor : 'var(--tier-accent)'"
          />
        </aside>
      </div>

      <!-- =================================================================
           BAND 3: FULL-WIDTH COMMUNITY VERDICTS WALL (2-Col Balanced Grid)
           ================================================================= -->
      <section class="mt-12">
        <div class="flex flex-wrap items-end justify-between gap-3 border-b-2 border-[var(--tier-ink)] pb-3.5">
          <div>
            <span class="font-mono text-[11px] font-bold uppercase tracking-widest text-[var(--tier-muted)]">
              {{ t('rate.communityReviews') }}
            </span>
            <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)] sm:text-3xl">
              {{ t('rate.reviewsHeading', { count: ratings.length }) }}
            </h2>
          </div>

          <span
            v-if="hasRatings"
            class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-surface)] px-3.5 py-1 font-mono text-xs font-bold uppercase text-[var(--tier-ink)]"
          >
            {{ t('rate.avgSummary', { score: formatScore(item.avg_result), rank: currentRankMeta.label }) }}
          </span>
        </div>

        <!-- Reviews Filter Bar (shown when there is at least 1 review) -->
        <div
          v-if="ratings.length > 0"
          class="card-poster mt-6 bg-[var(--tier-surface)] p-4 sm:p-5"
        >
          <div class="grid gap-3 md:grid-cols-12">
            <!-- Search author / review text -->
            <div class="relative md:col-span-5">
              <Search class="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--tier-muted)]" />
              <input
                v-model="reviewSearch"
                type="search"
                :placeholder="t('rate.searchReviewsPlaceholder')"
                :aria-label="t('rate.searchReviewsAria')"
                class="input-street py-2.5 pl-10 text-sm"
              />
            </div>

            <!-- Sort dropdown -->
            <div class="md:col-span-3">
              <StreetSelect
                v-model="reviewSort"
                :options="reviewSortOptions"
                size="sm"
                :aria-label="t('rate.sortReviewsAria')"
              />
            </div>

            <!-- With text only toggle + Reset -->
            <div class="flex flex-wrap items-center gap-2 md:col-span-4 md:justify-end">
              <button
                type="button"
                class="btn-street px-4 py-2 text-xs"
                :class="
                  reviewTextOnly
                    ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                    : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                "
                @click="reviewTextOnly = !reviewTextOnly"
              >
                <MessageSquare class="h-3.5 w-3.5" />
                <span>{{ t('rate.withTextOnly') }}</span>
              </button>

              <button
                v-if="hasActiveReviewFilters"
                type="button"
                class="btn-street bg-[var(--kr-surface)] px-3.5 py-2 text-xs text-[var(--kr-crimson)] hover:bg-[var(--kr-danger-bg)]"
                @click="resetReviewFilters"
              >
                <RotateCcw class="h-3.5 w-3.5" />
                <span>{{ t('rate.resetBtn') }}</span>
              </button>
            </div>
          </div>

          <!-- Tier Filter Pills with Live Counts -->
          <div class="mt-3.5 flex flex-wrap items-center gap-2 border-t border-dashed border-[var(--kr-outline)]/30 pt-3.5">
            <button
              type="button"
              class="btn-street px-3.5 py-1.5 text-xs"
              :class="
                reviewTierFilter === ''
                  ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                  : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
              "
              @click="reviewTierFilter = ''"
            >
              <span>{{ t('rate.allTiers') }}</span>
              <span
                class="rounded-full border px-1.5 py-0.5 font-mono text-[10px]"
                :class="
                  reviewTierFilter === ''
                    ? 'border-current/35 bg-black/10'
                    : 'border-[var(--kr-outline)]/30 bg-[var(--tier-surface)] text-[var(--tier-muted)]'
                "
              >
                {{ ratings.length }}
              </span>
            </button>

            <button
              v-for="tier in REVIEW_TIERS"
              :key="tier.key"
              type="button"
              class="btn-street gap-1.5 px-3 py-1 text-xs uppercase"
              :class="reviewTierCounts[tier.key] === 0 && reviewTierFilter !== tier.key ? 'opacity-55' : ''"
              :style="
                reviewTierFilter === tier.key
                  ? { backgroundColor: tier.bg, color: tier.text }
                  : { backgroundColor: 'var(--kr-surface)', color: 'var(--tier-ink)' }
              "
              @click="reviewTierFilter = reviewTierFilter === tier.key ? '' : tier.key"
            >
              <img :src="tier.gif" :alt="tier.label" class="medal-gif h-5 w-5 shrink-0 object-contain" />
              <span>{{ tier.label }}</span>
              <span
                class="rounded-full border px-1.5 py-0.5 font-mono text-[10px] leading-none"
                :class="
                  reviewTierFilter === tier.key
                    ? 'border-current/40 bg-black/10'
                    : 'border-[var(--kr-outline)]/30 bg-[var(--tier-surface)] text-[var(--tier-muted)]'
                "
              >
                {{ reviewTierCounts[tier.key] || 0 }}
              </span>
            </button>
          </div>
        </div>

        <div v-if="filteredRatings.length > 0" class="mt-6 grid gap-5 md:grid-cols-2">
          <ScrollReveal
            v-for="(r, idx) in filteredRatings"
            :key="r.id"
            :y="18"
            :delay="Math.min(idx * 0.035, 0.2)"
            class="min-w-0"
          >
            <SpotlightCard
              as="article"
              clip-class="rounded-[24px]"
              class="card-poster flex h-full min-w-0 flex-col justify-between overflow-hidden p-5"
            >
            <div class="min-w-0">
              <div class="flex flex-wrap items-center justify-between gap-3">
                <div class="flex min-w-0 flex-1 items-center gap-3">
                  <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-surface)] font-mono text-sm font-bold uppercase text-[var(--tier-ink)]">
                    {{ (r.user?.username || '?').slice(0, 2) }}
                  </div>
                  <div class="min-w-0">
                    <p class="truncate font-display text-base font-extrabold text-[var(--tier-ink)]">
                      {{ r.user?.username || t('common.anonymous') }}
                    </p>
                    <p class="font-mono text-[11px] text-[var(--tier-muted)]">
                      {{ formatReviewDate(r.created_at) }}
                    </p>
                  </div>
                </div>

                <div class="flex shrink-0 items-center gap-2.5">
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
                    <span class="font-mono text-sm font-bold leading-tight">{{ formatScore(r.result) }}</span>
                  </div>

                  <button
                    v-if="
                      authStore.user.value?.id &&
                      (r.user?.id === authStore.user.value.id ||
                        ['admin', 'moderator'].includes(authStore.user.value.role))
                    "
                    type="button"
                    :disabled="deletingRating"
                    class="btn-street bg-[var(--kr-danger-bg)] p-2 text-[var(--kr-crimson)]"
                    :aria-label="t('rate.deleteRating')"
                    @click="handleDeleteRating(r.id)"
                  >
                    <Trash2 class="h-4 w-4" />
                  </button>
                </div>
              </div>

              <div v-if="r.description" class="mt-3.5 min-w-0">
                <p class="line-clamp-3 text-sm font-medium leading-relaxed text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ markdownToPreviewText(r.description) }}
                </p>
                <button
                  type="button"
                  class="mt-2 inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-[var(--kr-outline)]/35 bg-[var(--tier-surface)] px-3 py-1 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-ink)] transition-colors hover:border-[var(--kr-outline)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                  @click="openReviewModal(r)"
                >
                  <Maximize2 class="h-3 w-3" />
                  <span>{{ isExpandableReview(r.description) ? t('review.readFull') : t('review.openReview') }}</span>
                </button>
              </div>
            </div>

            <div class="mt-4 flex flex-wrap gap-1.5 border-t border-dashed border-[var(--kr-outline)]/25 pt-3">
              <span
                v-for="cfg in criteriaList"
                :key="cfg.key"
                class="rounded-full border border-[var(--kr-outline)]/30 bg-[var(--tier-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]"
              >
                {{ cfg.label }}: {{ r[cfg.key] }}/{{ cfg.max }}
              </span>
            </div>
            </SpotlightCard>
          </ScrollReveal>
        </div>

        <div
          v-else-if="ratings.length > 0"
          class="card-poster bg-halftone mt-6 flex flex-col items-center gap-3 p-10 text-center"
        >
          <Search class="h-8 w-8 text-[var(--tier-logo)]" />
          <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
            {{ t('rate.noMatchingReviews') }}
          </h3>
          <p class="max-w-sm text-sm text-[var(--tier-muted)]">
            {{ t('rate.noMatchingReviewsHint') }}
          </p>
          <button
            type="button"
            class="btn-street mt-1 bg-[var(--tier-accent)] px-5 py-2.5 text-xs uppercase text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
            @click="resetReviewFilters"
          >
            <RotateCcw class="h-3.5 w-3.5" />
            <span>{{ t('rate.resetFiltersBtn') }}</span>
          </button>
        </div>

        <div
          v-else
          class="card-poster bg-halftone mt-6 flex flex-col items-center gap-3 p-10 text-center"
        >
          <MessageSquare class="h-8 w-8 text-[var(--tier-logo)]" />
          <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
            {{ t('rate.noReviewsYet') }}
          </h3>
          <p class="max-w-sm text-sm text-[var(--tier-muted)]">
            {{ t('rate.beFirst') }}
          </p>
        </div>
      </section>
    </template>

    <!-- Full Markdown Review Modal styled to Reviewer's Tier -->
    <ReviewModal
      :open="Boolean(activeReview)"
      :rating="activeReview"
      :item-title="item?.title || ''"
      :fallback-author="authStore.user.value?.username || t('common.anonymous')"
      @close="activeReview = null"
    />
  </section>
</template>

<script setup>
import { computed, defineAsyncComponent, nextTick, onMounted, onUnmounted, reactive, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { Heart, Maximize2, MessageSquare, RotateCcw, Search, Sparkles, Trash2 } from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { applyTierTheme, colorStore, resetColors } from '@/store/colorStore';
import { themeStore } from '@/store/themeStore';
import { toast } from '@/store/toastStore';
import { formatDate, t, tp, translateSeededName } from '@/i18n';
import {
  calculateRatingResult,
  formatScore,
  getCriteriaConfig,
  getRankMeta,
  getRankTiers,
} from '@/utils/ranking';
import {
  isExpandableReview,
  markdownToPreviewText,
  renderMarkdown,
} from '@/utils/markdown';
import Chart from '@/components/Chart.vue';
import ReviewModal from '@/components/ReviewModal.vue';
import StreetSelect from '@/components/StreetSelect.vue';
import { usePerformanceTier } from '@/composables/usePerformanceTier';
import CountUpScore from '@/components/fx/CountUpScore.vue';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ScrambleText from '@/components/fx/ScrambleText.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';
import ShaderTierBackdrop from '@/components/fx/ShaderTierBackdrop.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';
import TiltHoloCard from '@/components/fx/TiltHoloCard.vue';

const ChromeStage3D = defineAsyncComponent(() => import('@/components/fx/ChromeStage3D.vue'));
const { perfState, canUseWebGL } = usePerformanceTier();
const TIER_ORDER = { dirt: 1, bronze: 2, silver: 3, gold: 4, platinum: 5, diamond: 6 };

const reviewSortOptions = computed(() => [
  { value: 'newest', label: t('rate.sortNewest') },
  { value: 'oldest', label: t('rate.sortOldest') },
  { value: 'highest', label: t('rate.sortHighest') },
  { value: 'lowest', label: t('rate.sortLowest') },
]);

const route = useRoute();
const router = useRouter();

const itemId = computed(() => String(route.params.item_id));
const loading = ref(true);
const errorMsg = ref('');
const item = ref(null);
const ratings = ref([]);
const alreadyRated = ref({ already_rated: false, rating: null });
const coverFailed = ref(false);
const favLoading = ref(false);
const submittingRating = ref(false);
const deletingRating = ref(false);
const submitError = ref('');

const ratingConsoleRef = ref(null);
const reviewTextareaRef = ref(null);
const heroStageRef = ref(null);
const previewCardRef = ref(null);
const submitBtnRef = ref(null);
const reviewTab = ref('write');
const activeReview = ref(null);
const reviewTierFilter = ref('');
const reviewSort = ref('newest');
const reviewTextOnly = ref(false);
const reviewSearch = ref('');
const turbulenceRef = ref(null);
const heroInView = ref(true);
const isTabHidden = ref(typeof document !== 'undefined' ? document.hidden : false);
let animFrameId = null;
let heroObserver = null;
let isUnmounted = false;
let loadSeq = 0;

const REVIEW_TIERS = computed(() => getRankTiers());

const MD_TOOLS = computed(() => [
  { id: 'b', label: t('rate.md.boldLabel'), title: t('rate.md.boldTitle'), prefix: '**', suffix: '**', placeholder: t('rate.md.boldPlaceholder') },
  { id: 'i', label: t('rate.md.italicLabel'), title: t('rate.md.italicTitle'), prefix: '*', suffix: '*', placeholder: t('rate.md.italicPlaceholder') },
  { id: 's', label: t('rate.md.strikeLabel'), title: t('rate.md.strikeTitle'), prefix: '~~', suffix: '~~', placeholder: t('rate.md.strikePlaceholder') },
  { id: 'h2', label: t('rate.md.h2Label'), title: t('rate.md.h2Title'), prefix: '## ', suffix: '', placeholder: t('rate.md.h2Placeholder'), lineStart: true },
  { id: 'quote', label: t('rate.md.quoteLabel'), title: t('rate.md.quoteTitle'), prefix: '> ', suffix: '', placeholder: t('rate.md.quotePlaceholder'), lineStart: true },
  { id: 'list', label: t('rate.md.listLabel'), title: t('rate.md.listTitle'), prefix: '- ', suffix: '', placeholder: t('rate.md.listPlaceholder'), lineStart: true },
  { id: 'code', label: t('rate.md.codeLabel'), title: t('rate.md.codeTitle'), prefix: '`', suffix: '`', placeholder: t('rate.md.codePlaceholder') },
  { id: 'hr', label: t('rate.md.hrLabel'), title: t('rate.md.hrTitle'), prefix: '\n---\n', suffix: '', placeholder: '' },
]);

const criteriaList = computed(() => getCriteriaConfig());
const coreCriteria = computed(() => criteriaList.value.filter((c) => c.key !== 'impression'));
const impressionCriteria = computed(() => criteriaList.value.find((c) => c.key === 'impression'));

const SCORE_PRESETS = computed(() => [
  {
    id: 'dirt',
    label: getRankMeta('dirt').label,
    values: { idea: 1, quality: 1, emotion: 1, structure: 1, meaning: 1, re_experience: 1, impression: 1 },
  },
  {
    id: 'mid',
    label: t('rate.presetMid'),
    values: { idea: 3, quality: 3, emotion: 3, structure: 3, meaning: 2, re_experience: 2, impression: 5 },
  },
  {
    id: 'gold',
    label: getRankMeta('gold').label,
    values: { idea: 4, quality: 4, emotion: 3, structure: 4, meaning: 3, re_experience: 3, impression: 7 },
  },
  {
    id: 'peak',
    label: t('rate.presetPeak'),
    values: { idea: 5, quality: 5, emotion: 4, structure: 5, meaning: 4, re_experience: 4, impression: 9 },
  },
  {
    id: 'max',
    label: t('rate.presetMax'),
    values: { idea: 5, quality: 5, emotion: 5, structure: 5, meaning: 5, re_experience: 5, impression: 10 },
  },
]);

const form = reactive({
  idea: 3,
  quality: 3,
  emotion: 3,
  structure: 3,
  meaning: 3,
  re_experience: 3,
  impression: 6,
  description: '',
});

const coverUrl = computed(() =>
  resolveMediaUrl(item.value?.photo?.url || item.value?.photo?.thumbnail_url || '')
);

const resolvedCatId = computed(
  () =>
    item.value?.subcategory?.category_id ||
    item.value?.subcategory?.category?.id ||
    (route.params.category_id !== 'archive' ? String(route.params.category_id) : '')
);

const resolvedSubId = computed(
  () =>
    item.value?.subcategory_id ||
    item.value?.subcategory?.id ||
    (route.params.subcategory_id !== 'general' ? String(route.params.subcategory_id) : '')
);

const hasRatings = computed(
  () =>
    item.value?.avg_result !== null &&
    item.value?.avg_result !== undefined &&
    Number(item.value?.ratings_count || 0) > 0
);

const currentRankMeta = computed(() =>
  getRankMeta(item.value?.icon || item.value?.avg_result)
);

const heroTierKey = computed(() => (hasRatings.value ? currentRankMeta.value.key : 'unrated'));
const heroIsDark = computed(
  () => themeStore.isDark.value || (hasRatings.value && Boolean(currentRankMeta.value.isDarkCard))
);
const isLongDescription = computed(() => String(item.value?.description || '').length > 260);

const glassSheenStyle = computed(() => ({
  filter: 'url(#glass-distortion)',
  background: themeStore.isDark.value
    ? 'linear-gradient(135deg, rgba(17, 16, 20, 0.65), rgba(36, 34, 44, 0.25))'
    : 'linear-gradient(135deg, rgba(255, 255, 255, 0.72), rgba(255, 255, 255, 0.2))',
}));

const previewScore = computed(() => calculateRatingResult(form));
const previewRankMeta = computed(() => getRankMeta(previewScore.value));
const previewIsDark = computed(
  () => themeStore.isDark.value || Boolean(previewRankMeta.value.isDarkCard)
);

const previewPercent = computed(() => {
  const pct = ((previewScore.value - 4.8) / (25 - 4.8)) * 100;
  return Math.max(2, Math.min(100, Math.round(pct)));
});

const nextTierHint = computed(() => {
  const s = previewScore.value;
  if (s > 22) return t('rate.topTierUnlocked', { rank: getRankMeta('diamond').label });
  if (s > 19) return t('rate.ptsToNextTier', { pts: (22.01 - s).toFixed(2), rank: getRankMeta('diamond').label });
  if (s > 15) return t('rate.ptsToNextTier', { pts: (19.01 - s).toFixed(2), rank: getRankMeta('platinum').label });
  if (s > 10) return t('rate.ptsToNextTier', { pts: (15.01 - s).toFixed(2), rank: getRankMeta('gold').label });
  if (s > 5) return t('rate.ptsToNextTier', { pts: (10.01 - s).toFixed(2), rank: getRankMeta('silver').label });
  return t('rate.ptsToNextTier', { pts: (5.01 - s).toFixed(2), rank: getRankMeta('bronze').label });
});

const myRankMeta = computed(() =>
  getRankMeta(alreadyRated.value?.rating?.icon || alreadyRated.value?.rating?.result)
);

const reviewPreviewHtml = computed(() => renderMarkdown(form.description));

const reviewTierCounts = computed(() => {
  const counts = { diamond: 0, platinum: 0, gold: 0, silver: 0, bronze: 0, dirt: 0 };
  for (const r of ratings.value) {
    const key = getRankMeta(r.icon || r.result).key;
    if (counts[key] !== undefined) counts[key] += 1;
  }
  return counts;
});

const hasActiveReviewFilters = computed(() =>
  Boolean(
    reviewTierFilter.value ||
      reviewSort.value !== 'newest' ||
      reviewTextOnly.value ||
      reviewSearch.value.trim()
  )
);

const filteredRatings = computed(() => {
  const q = reviewSearch.value.trim().toLowerCase();
  const list = ratings.value.filter((r) => {
    if (reviewTierFilter.value) {
      const key = getRankMeta(r.icon || r.result).key;
      if (key !== reviewTierFilter.value) return false;
    }
    if (reviewTextOnly.value && !(r.description && r.description.trim())) {
      return false;
    }
    if (q) {
      const author = (r.user?.username || '').toLowerCase();
      const body = (r.description || '').toLowerCase();
      if (!author.includes(q) && !body.includes(q)) return false;
    }
    return true;
  });

  const sorted = [...list];
  if (reviewSort.value === 'highest') {
    sorted.sort((a, b) => Number(b.result || 0) - Number(a.result || 0));
  } else if (reviewSort.value === 'lowest') {
    sorted.sort((a, b) => Number(a.result || 0) - Number(b.result || 0));
  } else if (reviewSort.value === 'oldest') {
    sorted.sort((a, b) => new Date(a.created_at || 0) - new Date(b.created_at || 0));
  } else {
    sorted.sort((a, b) => new Date(b.created_at || 0) - new Date(a.created_at || 0));
  }
  return sorted;
});

function resetReviewFilters() {
  reviewTierFilter.value = '';
  reviewSort.value = 'newest';
  reviewTextOnly.value = false;
  reviewSearch.value = '';
}

function openReviewModal(ratingObj) {
  if (!ratingObj) return;
  activeReview.value = ratingObj;
}

function insertMarkdown(tool) {
  const el = reviewTextareaRef.value;
  const text = form.description || '';
  if (!el) {
    form.description = `${text}${tool.prefix}${tool.placeholder}${tool.suffix}`;
    return;
  }

  const start = el.selectionStart ?? text.length;
  const end = el.selectionEnd ?? text.length;
  const selected = text.slice(start, end);
  const content = selected || tool.placeholder;
  const needsLeadingNewline = tool.lineStart && start > 0 && text[start - 1] !== '\n';
  const lead = needsLeadingNewline ? '\n' : '';
  const inserted = `${lead}${tool.prefix}${content}${tool.suffix}`;

  form.description = text.slice(0, start) + inserted + text.slice(end);

  nextTick(() => {
    el.focus();
    const selStart = start + lead.length + tool.prefix.length;
    const selEnd = selStart + content.length;
    el.setSelectionRange(selStart, selEnd);
  });
}

function communityAvgFor(key) {
  const raw = Number(item.value?.avg_attributes?.[key]);
  if (!Number.isFinite(raw) || raw <= 0) return null;
  return raw.toFixed(1);
}

function applyPreset(values) {
  Object.assign(form, values);
}

function scrollToRatingConsole() {
  ratingConsoleRef.value?.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function formatReviewDate(iso) {
  if (!iso) return t('common.justNow');
  return formatDate(iso) || t('common.justNow');
}

async function fetchAlreadyRatedSafe() {
  if (!authStore.isAuth.value) {
    return { already_rated: false, rating: null };
  }
  try {
    const { data } = await api.get(`/items/${itemId.value}/already-rated`);
    return data || { already_rated: false, rating: null };
  } catch (err) {
    if (err?.response?.status === 401) {
      authStore.clearSession();
    }
    return { already_rated: false, rating: null };
  }
}

async function loadAll() {
  const seq = ++loadSeq;
  loading.value = true;
  errorMsg.value = '';
  coverFailed.value = false;

  try {
    const [itemRes, ratingsRes, ratedData] = await Promise.all([
      api.get(`/items/${itemId.value}`),
      api.get(`/items/${itemId.value}/ratings`),
      fetchAlreadyRatedSafe(),
    ]);
    if (isUnmounted || seq !== loadSeq) return;
    item.value = itemRes.data;
    ratings.value = Array.isArray(ratingsRes.data) ? ratingsRes.data : [];
    alreadyRated.value = ratedData;
    applyTierTheme(heroTierKey.value);
  } catch (err) {
    if (isUnmounted || seq !== loadSeq) return;
    errorMsg.value = extractApiError(err, t('errors.loadItem'));
    resetColors();
  } finally {
    if (!isUnmounted && seq === loadSeq) {
      loading.value = false;
    }
  }
}

async function refreshRatingsOnly() {
  const seq = loadSeq;
  try {
    const [itemRes, ratingsRes, ratedData] = await Promise.all([
      api.get(`/items/${itemId.value}`),
      api.get(`/items/${itemId.value}/ratings`),
      fetchAlreadyRatedSafe(),
    ]);
    if (isUnmounted || seq !== loadSeq) return;
    item.value = itemRes.data;
    ratings.value = Array.isArray(ratingsRes.data) ? ratingsRes.data : [];
    alreadyRated.value = ratedData;
    applyTierTheme(heroTierKey.value);
  } catch {
    // Fallback quietly
  }
}

async function toggleFavorite(e) {
  if (!authStore.isAuth.value) {
    toast.info(t('rate.signInToFavoriteToast'));
    router.push({ name: 'login', query: { redirect: route.fullPath } });
    return;
  }
  if (!item.value || favLoading.value) return;

  const previous = Boolean(item.value.is_favorite);
  if (typeof window !== 'undefined' && e) {
    const dark = themeStore.isDark.value;
    window.dispatchEvent(
      new CustomEvent('kockers:spark', {
        detail: {
          x: e.clientX,
          y: e.clientY,
          count: 14,
          color: previous ? (dark ? '#F5F0EC' : '#240A07') : colorStore.logoColor || (dark ? '#F06458' : '#A8362C'),
          boost: true,
        },
      })
    );
  }
  item.value.is_favorite = !previous;
  favLoading.value = true;
  try {
    const { data } = await api.post(`/items/${item.value.id}/favorite`);
    item.value.is_favorite = Boolean(data?.is_favorite);
    toast.success(
      item.value.is_favorite
        ? t('toast.addedFavorite', { title: item.value.title })
        : t('toast.removedFavorite', { title: item.value.title })
    );
  } catch (err) {
    item.value.is_favorite = previous;
    toast.error(extractApiError(err, t('errors.updateFavorite')));
  } finally {
    favLoading.value = false;
  }
}

async function submitRating() {
  submitError.value = '';
  submittingRating.value = true;
  const submittedScore = previewScore.value;
  const submittedRankLabel = previewRankMeta.value.label;
  const submittedTierBg = previewRankMeta.value.bg;
  try {
    const payload = {
      idea: Number(form.idea),
      quality: Number(form.quality),
      emotion: Number(form.emotion),
      structure: Number(form.structure),
      meaning: Number(form.meaning),
      re_experience: Number(form.re_experience),
      impression: Number(form.impression),
    };
    const trimmedReview = (form.description || '').trim();
    if (trimmedReview) {
      payload.description = trimmedReview;
    }

    await api.post(`/items/${itemId.value}/ratings`, payload);
    if (typeof window !== 'undefined') {
      const anchorEl = previewCardRef.value || submitBtnRef.value;
      const rect = anchorEl?.getBoundingClientRect();
      window.dispatchEvent(
        new CustomEvent('kockers:spark', {
          detail: {
            x: rect ? rect.left + rect.width * 0.5 : window.innerWidth * 0.5,
            y: rect ? rect.top + rect.height * 0.45 : window.innerHeight * 0.4,
            count: 18,
            color: submittedTierBg || colorStore.accentColor,
            boost: true,
          },
        })
      );
    }
    toast.success(
      t('toast.ratingSubmitted', {
        rank: submittedRankLabel,
        score: formatScore(submittedScore),
      })
    );
    form.description = '';
    reviewTab.value = 'write';
    await refreshRatingsOnly();
  } catch (err) {
    submitError.value = extractApiError(err, t('errors.submitRating'));
  } finally {
    submittingRating.value = false;
  }
}

async function handleDeleteRating(ratingId) {
  if (!ratingId || deletingRating.value) return;
  deletingRating.value = true;
  try {
    await api.delete(`/ratings/${ratingId}`);
    toast.info(t('toast.ratingDeleted'));
    await refreshRatingsOnly();
  } catch (err) {
    toast.error(extractApiError(err, t('errors.deleteRating')));
  } finally {
    deletingRating.value = false;
  }
}

const shouldShimmerGlass = computed(
  () =>
    perfState.tier === 'high' &&
    !perfState.isReducedMotion &&
    heroInView.value &&
    !isTabHidden.value &&
    !loading.value &&
    Boolean(item.value)
);

let shimmerTick = 0;

function stopGlassShimmer() {
  if (animFrameId !== null) {
    cancelAnimationFrame(animFrameId);
    animFrameId = null;
  }
}

function startGlassShimmer() {
  if (animFrameId !== null || !shouldShimmerGlass.value) return;
  const loop = () => {
    animFrameId = null;
    if (!shouldShimmerGlass.value || isUnmounted) return;
    shimmerTick += 0.015;
    if (turbulenceRef.value) {
      const fx = (0.011 + Math.sin(shimmerTick) * 0.002).toFixed(4);
      const fy = (0.015 + Math.cos(shimmerTick * 0.8) * 0.002).toFixed(4);
      turbulenceRef.value.setAttribute('baseFrequency', `${fx} ${fy}`);
    }
    animFrameId = requestAnimationFrame(loop);
  };
  animFrameId = requestAnimationFrame(loop);
}

function onVisibilityChange() {
  isTabHidden.value = typeof document !== 'undefined' ? document.hidden : false;
}

watch(shouldShimmerGlass, (active) => {
  if (active) {
    startGlassShimmer();
  } else {
    stopGlassShimmer();
  }
});

watch(heroStageRef, (el) => {
  if (heroObserver) {
    heroObserver.disconnect();
    heroObserver = null;
  }
  if (!el || typeof IntersectionObserver === 'undefined') {
    heroInView.value = true;
    return;
  }
  heroObserver = new IntersectionObserver(
    (entries) => {
      const entry = entries[0];
      if (!entry) return;
      heroInView.value = entry.isIntersecting;
    },
    { threshold: 0.02 }
  );
  heroObserver.observe(el);
});

watch(
  () => previewRankMeta.value.key,
  (newTier, oldTier) => {
    if (!oldTier || newTier === oldTier) return;
    const upgraded = (TIER_ORDER[newTier] || 0) > (TIER_ORDER[oldTier] || 0);
    if (!upgraded || !['gold', 'platinum', 'diamond'].includes(newTier)) return;
    if (!previewCardRef.value || typeof window === 'undefined') return;
    const rect = previewCardRef.value.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return;
    window.dispatchEvent(
      new CustomEvent('kockers:spark', {
        detail: {
          x: rect.left + rect.width * 0.72,
          y: rect.top + rect.height * 0.38,
          count: newTier === 'diamond' ? 16 : 12,
          color: previewRankMeta.value.bg,
          boost: newTier !== 'gold',
        },
      })
    );
  }
);

watch(itemId, () => {
  resetColors();
  resetReviewFilters();
  loadAll();
});

watch(
  () => authStore.isAuth.value,
  () => {
    refreshRatingsOnly();
  }
);

onMounted(() => {
  if (typeof document !== 'undefined') {
    document.addEventListener('visibilitychange', onVisibilityChange);
  }
  loadAll();
  if (shouldShimmerGlass.value) {
    startGlassShimmer();
  }
});

onUnmounted(() => {
  isUnmounted = true;
  stopGlassShimmer();
  if (heroObserver) {
    heroObserver.disconnect();
    heroObserver = null;
  }
  if (typeof document !== 'undefined') {
    document.removeEventListener('visibilitychange', onVisibilityChange);
  }
  resetColors();
});
</script>
