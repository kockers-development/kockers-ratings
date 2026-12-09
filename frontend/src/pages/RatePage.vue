<template>
  <section class="relative mx-auto max-w-7xl px-5 py-10 sm:px-8 sm:py-14 lg:px-10">
    <!-- Tier-Synced Animated Aura Backdrop (teleported to body behind UI) -->
    <Teleport to="body">
      <div
        class="tier-aura-backdrop"
        :style="{ backgroundColor: colorStore.bgColor }"
        aria-hidden="true"
      >
        <div
          class="tier-aura-ring"
          :style="{ background: colorStore.ring }"
        />
        <div
          class="tier-aura-orb tier-aura-orb-1"
          :style="{ background: `radial-gradient(circle, ${colorStore.orb1} 0%, transparent 68%)` }"
        />
        <div
          class="tier-aura-orb tier-aura-orb-2"
          :style="{ background: `radial-gradient(circle, ${colorStore.orb2} 0%, transparent 68%)` }"
        />
        <div
          class="tier-aura-orb tier-aura-orb-3"
          :style="{ background: `radial-gradient(circle, ${colorStore.orb3} 0%, transparent 68%)` }"
        />
        <div class="tier-aura-grain" />
      </div>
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
      <div class="h-6 w-64 animate-pulse rounded-full bg-[#EADCD4]" />
      <div class="h-72 animate-pulse rounded-2xl border-2 border-[#240A07]/20 bg-[#FAF3EE]" />
      <div class="grid gap-8 lg:grid-cols-12">
        <div class="h-96 animate-pulse rounded-2xl bg-[#FAF3EE] lg:col-span-7" />
        <div class="h-96 animate-pulse rounded-2xl bg-[#FAF3EE] lg:col-span-5" />
      </div>
    </div>

    <!-- Error State -->
    <div v-else-if="errorMsg" class="card-poster bg-[#FBE2DF] p-10 text-center">
      <h1 class="font-display text-3xl font-extrabold text-[#240A07]">Object Not Found</h1>
      <p class="mt-2 text-sm font-medium text-[#4E140E] [overflow-wrap:anywhere]">{{ errorMsg }}</p>
      <div class="mt-6 flex justify-center gap-3">
        <button type="button" class="btn-street bg-[#FFFBFB] px-5 py-2.5 text-sm text-[#240A07]" @click="loadAll">
          Retry
        </button>
        <router-link
          to="/categories"
          class="btn-street bg-[var(--tier-accent)] px-5 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
        >
          Back to Catalog
        </router-link>
      </div>
    </div>

    <!-- Main Object Stage -->
    <template v-else-if="item">
      <!-- Breadcrumbs -->
      <nav
        class="flex flex-wrap items-center gap-2 font-mono text-xs font-bold uppercase text-[var(--tier-ink)]"
        aria-label="Breadcrumb"
      >
        <router-link to="/" class="rounded-full border border-transparent px-2.5 py-0.5 transition-colors hover:border-[var(--tier-ink)] hover:bg-[var(--tier-surface)]">
          Home
        </router-link>
        <span>/</span>
        <router-link to="/categories" class="rounded-full border border-transparent px-2.5 py-0.5 transition-colors hover:border-[var(--tier-ink)] hover:bg-[var(--tier-surface)]">
          Categories
        </router-link>
        <template v-if="resolvedCatId">
          <span>/</span>
          <router-link
            :to="`/categories/${resolvedCatId}`"
            class="max-w-full rounded-full border border-transparent px-2.5 py-0.5 transition-colors [overflow-wrap:anywhere] hover:border-[var(--tier-ink)] hover:bg-[var(--tier-surface)]"
          >
            {{ item.subcategory?.category?.name || 'Category' }}
          </router-link>
        </template>
        <template v-if="resolvedSubId">
          <span>/</span>
          <router-link
            :to="`/categories/${resolvedCatId || 'all'}/${resolvedSubId}`"
            class="max-w-full rounded-full border border-transparent px-2.5 py-0.5 transition-colors [overflow-wrap:anywhere] hover:border-[var(--tier-ink)] hover:bg-[var(--tier-surface)]"
          >
            {{ item.subcategory?.name || 'Subcategory' }}
          </router-link>
        </template>
        <span>/</span>
        <span class="max-w-full rounded-full border border-[var(--tier-ink)] bg-[var(--tier-surface)] px-4 py-1 [overflow-wrap:anywhere]">
          {{ item.title }}
        </span>
      </nav>

      <!-- =================================================================
           BAND 1: UNIFIED COLLECTIBLE HERO STAGE
           Poster + Info + Giant Liquid Glass 3D Medal + Vertical Foil Spine
           ================================================================= -->
      <div
        class="card-tier relative mt-5 flex flex-row overflow-visible"
        :class="`card-tier-${heroTierKey}`"
      >
        <!-- Top Masking Tape Accent -->
        <div
          class="street-tape pointer-events-none absolute -top-3 left-10 z-20 h-6 w-24 -rotate-3 rounded-full"
          aria-hidden="true"
        />

        <!-- Floating 4-Point Sparkles on Top Tiers -->
        <svg
          v-if="hasRatings && currentRankMeta.sparkles >= 1"
          class="animate-sparkle pointer-events-none absolute -right-3 -top-3.5 z-30 h-8 w-8 drop-shadow-[2px_2px_0px_#240A07]"
          viewBox="0 0 32 32"
          aria-hidden="true"
        >
          <path
            d="M16 1 C17.2 10.5 21.5 14.8 31 16 C21.5 17.2 17.2 21.5 16 31 C14.8 21.5 10.5 17.2 1 16 C10.5 14.8 14.8 10.5 16 1 Z"
            :fill="heroTierKey === 'diamond' ? '#9CF7F1' : heroTierKey === 'platinum' ? '#DCEBFF' : '#FFE97D'"
            stroke="#240A07"
            stroke-width="1.6"
            stroke-linejoin="round"
          />
        </svg>
        <svg
          v-if="hasRatings && currentRankMeta.sparkles >= 2"
          class="animate-sparkle-delay pointer-events-none absolute -bottom-3.5 -left-3 z-30 h-7 w-7 drop-shadow-[2px_2px_0px_#240A07]"
          viewBox="0 0 32 32"
          aria-hidden="true"
        >
          <path
            d="M16 1 C17.2 10.5 21.5 14.8 31 16 C21.5 17.2 17.2 21.5 16 31 C14.8 21.5 10.5 17.2 1 16 C10.5 14.8 14.8 10.5 16 1 Z"
            :fill="heroTierKey === 'diamond' ? '#E5B4FF' : '#A5C7F0'"
            stroke="#240A07"
            stroke-width="1.6"
            stroke-linejoin="round"
          />
        </svg>

        <!-- Hero Main Content Area -->
        <div
          class="relative flex min-w-0 flex-1 flex-col gap-7 p-6 sm:p-8 lg:flex-row lg:gap-10"
          :class="isLongDescription ? 'lg:items-start' : 'lg:items-center'"
        >
          <!-- Tier Texture Overlay -->
          <div
            v-if="heroTierKey === 'diamond' || heroTierKey === 'platinum'"
            class="foil-glitter-light pointer-events-none absolute inset-0 rounded-[22px] opacity-35 sm:rounded-r-none"
            aria-hidden="true"
          />
          <div
            v-else-if="heroTierKey === 'gold'"
            class="foil-glitter-gold pointer-events-none absolute inset-0 rounded-[22px] opacity-65 sm:rounded-r-none"
            aria-hidden="true"
          />
          <div
            v-else-if="heroTierKey === 'dirt'"
            class="bg-halftone pointer-events-none absolute inset-0 rounded-[22px] opacity-40 sm:rounded-r-none"
            aria-hidden="true"
          />

          <!-- Left: Compact Crisp Cover Frame -->
          <div class="relative z-10 mx-auto w-full max-w-[230px] shrink-0 sm:max-w-[244px] lg:mx-0">
            <div class="relative aspect-[3/4] w-full overflow-hidden rounded-[20px] border-2 border-[#240A07] bg-[var(--tier-surface)] shadow-[4px_4px_0px_#240A07]">
              <img
                v-if="coverUrl && !coverFailed"
                :src="coverUrl"
                :alt="item.title"
                crossOrigin="anonymous"
                class="h-full w-full object-cover"
                @error="coverFailed = true"
              />
              <div v-else class="bg-halftone flex h-full w-full flex-col items-center justify-center p-5 text-center">
                <span class="font-display text-2xl font-extrabold text-[var(--tier-ink)]/35">KOCKERS</span>
                <span class="mt-1 font-mono text-[11px] uppercase text-[var(--tier-muted)]/60">NO COVER IMAGE</span>
              </div>

              <!-- Favorite Toggle Button -->
              <button
                type="button"
                :disabled="favLoading"
                class="btn-street absolute right-2.5 top-2.5 z-20 px-3 py-1.5 text-xs"
                :class="
                  item.is_favorite
                    ? 'bg-[var(--tier-logo)] text-[#FFFBFB]'
                    : 'bg-[#FFFBFB] text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]'
                "
                @click="toggleFavorite"
              >
                <Heart class="h-3.5 w-3.5" :class="item.is_favorite ? 'fill-current' : ''" />
                <span>{{ item.is_favorite ? 'Saved' : 'Save' }}</span>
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
                {{ item.subcategory.category.name }}
              </span>
              <span
                v-if="item.subcategory?.name"
                class="max-w-full rounded-full border border-[#240A07] px-3 py-0.5 font-mono text-[11px] font-bold uppercase [overflow-wrap:anywhere]"
                :style="{ backgroundColor: colorStore.accentColor, color: colorStore.contrastInk }"
              >
                {{ item.subcategory.name }}
              </span>
              <span
                v-if="hasRatings"
                class="rounded-full border px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
                :class="
                  heroIsDark
                    ? 'border-[#A4FBF4]/40 bg-[#A4FBF4]/10 text-[#A4FBF4]'
                    : 'border-[#240A07]/40 bg-[var(--tier-surface)] text-[var(--tier-ink)]'
                "
              >
                {{ currentRankMeta.edition }}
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
                <span>{{ authStore.isAuth.value ? 'Rate Now' : 'Sign In & Rate' }}</span>
              </button>
              <div
                v-else
                class="inline-flex items-center gap-2 rounded-full border-2 border-[#240A07] bg-[var(--tier-accent)] px-4 py-2 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)] shadow-[3px_3px_0px_#240A07]"
              >
                <span>YOUR VERDICT: {{ formatScore(alreadyRated.rating?.result) }}</span>
              </div>

              <span
                class="font-mono text-xs font-bold uppercase tracking-wider"
                :class="heroIsDark ? 'text-white/70' : 'text-[var(--tier-muted)]'"
              >
                {{ item.ratings_count || 0 }} {{ Number(item.ratings_count) === 1 ? 'VERDICT' : 'VERDICTS' }} LOGGED
              </span>
            </div>
          </div>

          <!-- Right: Liquid Glass Trophy Pedestal (Giant 3D Medal + Community Score) -->
          <div
            class="relative z-10 shrink-0 rounded-[22px] border-2 border-[#240A07] p-6 shadow-[4px_4px_0px_#240A07] lg:w-[276px]"
            :style="{ backgroundColor: colorStore.isDynamic ? colorStore.blockColor : '#FAF3EE' }"
          >
            <!-- Liquid Glass Distortion Sheen Layer -->
            <div class="pointer-events-none absolute inset-0 overflow-hidden rounded-[20px]" aria-hidden="true">
              <div
                class="absolute inset-0 opacity-45 backdrop-blur-md"
                style="filter: url(#glass-distortion); background: linear-gradient(135deg, rgba(255,255,255,0.72), rgba(255,255,255,0.2));"
              />
            </div>

            <div class="relative z-10 flex flex-col items-center justify-between gap-4 text-center sm:flex-row sm:text-right lg:flex-col lg:text-center">
              <!-- Giant Spinning 3D Medal + Starburst -->
              <div class="group relative flex h-32 w-32 shrink-0 items-center justify-center sm:h-36 sm:w-36">
                <img
                  :src="currentRankMeta.svg"
                  alt=""
                  aria-hidden="true"
                  class="animate-spin-slow group-hover-spin-fast absolute inset-0 h-full w-full object-contain drop-shadow-[4px_4px_0px_#240A07]"
                />
                <img
                  :src="currentRankMeta.gif"
                  :alt="currentRankMeta.label"
                  class="medal-gif medal-gif-hover relative z-10 h-28 w-28 object-contain sm:h-32 sm:w-32"
                />
              </div>

              <div class="flex min-w-0 flex-col items-center sm:items-end lg:items-center">
                <span
                  class="inline-block whitespace-nowrap rounded-full border-2 border-[#240A07] px-3.5 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest shadow-[2px_2px_0px_#240A07]"
                  :style="
                    hasRatings
                      ? { backgroundColor: currentRankMeta.bg, color: currentRankMeta.text }
                      : { backgroundColor: '#FFFBFB', color: '#240A07' }
                  "
                >
                  {{ hasRatings ? `${currentRankMeta.label} TIER` : 'AWAITING VOTES' }}
                </span>

                <div class="mt-2 flex items-baseline gap-1.5">
                  <span class="font-mono text-4xl font-bold tracking-tight text-[var(--tier-ink)]">
                    {{ hasRatings ? formatScore(item.avg_result) : '—' }}
                  </span>
                  <span class="font-mono text-xs font-bold text-[var(--tier-muted)]">/ 25.00</span>
                </div>

                <p class="mt-1 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  BRACKET {{ currentRankMeta.range }}
                </p>
              </div>
            </div>
          </div>
        </div>

        <!-- Far-Right Vertical Collectible Foil Spine -->
        <div
          class="foil-sheen relative hidden w-10 shrink-0 flex-col items-center justify-between overflow-hidden rounded-r-[22px] border-l-2 border-[#240A07] py-6 select-none sm:flex"
          :class="`foil-spine-${heroTierKey}`"
          aria-hidden="true"
        >
          <div class="flex flex-col items-center gap-3">
            <span class="font-display text-xs font-extrabold leading-none">K</span>
            <span class="writing-vertical font-mono text-[10px] font-bold uppercase tracking-[0.24em]">
              {{ hasRatings ? `KOCKERS // ${currentRankMeta.label}` : 'KOCKERS // OPEN' }}
            </span>
          </div>
          <div class="flex flex-col items-center gap-2">
            <span class="h-6 w-[1.5px] bg-current opacity-35" />
            <span class="writing-vertical font-mono text-[11px] font-bold tracking-wider">
              {{ hasRatings ? currentRankMeta.tierCode : 'NEW' }}
            </span>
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
            <span class="inline-block rounded-full border border-[#240A07] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)]">
              MEMBER ACCESS
            </span>
            <h2 class="mt-3 font-display text-2xl font-extrabold text-[var(--tier-ink)] sm:text-3xl">
              Rate This Item
            </h2>
            <p class="mx-auto mt-2 max-w-md text-sm font-medium text-[var(--tier-muted)]">
              Sign in to score all 7 criteria with one-tap controls, unlock a 3D rank medal, and share your review.
            </p>
            <div class="mt-6 flex flex-wrap justify-center gap-3">
              <router-link
                :to="{ name: 'login', query: { redirect: route.fullPath } }"
                class="btn-street bg-[var(--tier-accent)] px-6 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
              >
                Sign In to Rate
              </router-link>
              <router-link
                to="/registration"
                class="btn-street bg-[#FFFBFB] px-6 py-3 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
              >
                Sign Up
              </router-link>
            </div>
          </div>

          <!-- User Already Rated Ticket -->
          <div
            v-else-if="alreadyRated?.already_rated && alreadyRated.rating"
            class="card-poster p-6 sm:p-7"
          >
            <div class="flex flex-wrap items-center justify-between gap-4 border-b-2 border-dashed border-[#240A07]/20 pb-5">
              <div>
                <span class="inline-block rounded-full border border-[#240A07] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-contrast-ink)]">
                  RATING SUBMITTED
                </span>
                <h2 class="mt-2 font-display text-2xl font-extrabold text-[var(--tier-ink)] sm:text-3xl">
                  Your Scorecard
                </h2>
              </div>

              <div class="flex items-center gap-3">
                <div class="relative flex h-20 w-20 shrink-0 items-center justify-center">
                  <img
                    :src="myRankMeta.svg"
                    alt=""
                    aria-hidden="true"
                    class="animate-spin-slow absolute inset-0 h-full w-full object-contain drop-shadow-[2px_2px_0px_#240A07]"
                  />
                  <img
                    :src="myRankMeta.gif"
                    :alt="myRankMeta.label"
                    class="medal-gif relative z-10 h-16 w-16 object-contain"
                  />
                </div>
                <div
                  class="rounded-full border-2 border-[#240A07] px-4 py-2 text-right shadow-[3px_3px_0px_#240A07]"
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
                v-for="cfg in CRITERIA_CONFIG"
                :key="cfg.key"
                class="flex items-center justify-between gap-2 rounded-full border-2 border-[#240A07]/15 bg-[var(--tier-surface)] px-4 py-2.5"
              >
                <div class="min-w-0">
                  <span class="block truncate font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                    {{ cfg.label }}
                  </span>
                  <span
                    v-if="hasRatings && communityAvgFor(cfg.key) !== null"
                    class="block font-mono text-[10px] font-bold text-[var(--tier-muted)]/75"
                  >
                    AVG {{ communityAvgFor(cfg.key) }}
                  </span>
                </div>
                <span class="shrink-0 whitespace-nowrap rounded-full border border-[#240A07] bg-[#FFFBFB] px-3 py-0.5 font-mono text-xs font-bold text-[var(--tier-ink)]">
                  {{ alreadyRated.rating[cfg.key] }} / {{ cfg.max }}
                </span>
              </div>
            </div>

            <div
              v-if="alreadyRated.rating.description"
              class="mt-5 overflow-hidden rounded-2xl border-2 border-[#240A07]/20 bg-[var(--tier-surface)] p-4"
            >
              <p class="line-clamp-4 text-sm font-medium leading-relaxed text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                {{ markdownToPreviewText(alreadyRated.rating.description) }}
              </p>
              <button
                type="button"
                class="mt-2.5 inline-flex items-center gap-1.5 font-mono text-xs font-bold uppercase text-[var(--tier-logo)] transition-colors hover:text-[var(--tier-ink)] hover:underline"
                @click="openReviewModal({ ...alreadyRated.rating, user: alreadyRated.rating.user || authStore.user.value })"
              >
                <Maximize2 class="h-3.5 w-3.5" />
                <span>Read full review</span>
              </button>
            </div>

            <button
              type="button"
              :disabled="deletingRating"
              class="btn-street mt-6 w-full bg-[#FBE2DF] px-5 py-3 text-sm text-[#A8362C] hover:bg-[#f6ccc7]"
              @click="handleDeleteRating(alreadyRated.rating.id)"
            >
              <Trash2 class="h-4 w-4" />
              <span>{{ deletingRating ? 'Removing...' : 'Delete My Verdict & Re-rate' }}</span>
            </button>
          </div>

          <!-- ERGONOMIC ONE-TAP RATING STUDIO -->
          <form v-else class="card-poster p-5 sm:p-7" @submit.prevent="submitRating">
            <div class="flex flex-wrap items-end justify-between gap-4 border-b-2 border-[#240A07] pb-4">
              <div>
                <span class="font-mono text-[11px] font-bold uppercase tracking-widest text-[var(--tier-muted)]">
                  RATING STUDIO // 7 WEIGHTED CRITERIA
                </span>
                <h2 class="mt-0.5 font-display text-2xl font-extrabold text-[var(--tier-ink)] sm:text-3xl">
                  Rate This Item
                </h2>
              </div>

              <!-- Quick Mood Presets (1-click starting baseline) -->
              <div class="flex flex-wrap items-center gap-1.5">
                <span class="mr-1 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]/75">
                  PRESET:
                </span>
                <button
                  v-for="preset in SCORE_PRESETS"
                  :key="preset.label"
                  type="button"
                  class="rounded-full border-2 border-[#240A07] bg-[var(--tier-surface)] px-3.5 py-1.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)] shadow-[2px_2px_0px_#240A07] transition-all hover:-translate-y-0.5 hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)] active:translate-y-0"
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
                class="flex flex-col justify-between rounded-[22px] border-2 border-[#240A07]/20 bg-[var(--tier-surface)]/80 p-3.5 transition-colors hover:border-[#240A07]/50"
              >
                <div class="flex items-start justify-between gap-2">
                  <div>
                    <div class="flex items-center gap-1.5">
                      <span class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                        {{ cfg.label }}
                      </span>
                      <span class="rounded-full border border-[#240A07]/20 bg-[#FFFBFB] px-2.5 py-0.5 font-mono text-[9px] font-bold text-[var(--tier-muted)]">
                        ×{{ cfg.weight.toFixed(2) }}
                      </span>
                    </div>
                    <p class="mt-0.5 text-[11px] font-medium leading-snug text-[var(--tier-muted)]/85">
                      {{ cfg.hint }}
                    </p>
                  </div>

                  <span
                    v-if="hasRatings && communityAvgFor(cfg.key) !== null"
                    class="shrink-0 rounded-full border border-[#240A07]/20 bg-[#FFFBFB] px-2.5 py-0.5 font-mono text-[10px] font-bold text-[var(--tier-muted)]"
                    title="Community average"
                  >
                    AVG {{ communityAvgFor(cfg.key) }}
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
                    class="flex h-10 items-center justify-center rounded-full border-2 font-mono text-sm font-bold transition-all"
                    :class="
                      form[cfg.key] === val
                        ? 'border-[var(--tier-ink)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--tier-ink)] -translate-y-0.5'
                        : val < form[cfg.key]
                          ? 'border-[var(--tier-ink)]/45 bg-[var(--tier-accent-soft)] text-[var(--tier-ink)] hover:border-[var(--tier-ink)]'
                          : 'border-[var(--tier-ink)]/25 bg-[#FFFBFB] text-[var(--tier-muted)] hover:border-[var(--tier-ink)] hover:bg-[var(--tier-surface)]'
                    "
                    @click="form[cfg.key] = val"
                  >
                    {{ val }}
                  </button>
                </div>
              </div>
            </div>

            <!-- 7th Criterion: Impression (1..10 Full-Width Tactile Bar) -->
            <div class="mt-3.5 rounded-[22px] border-2 border-[#240A07]/25 bg-[var(--tier-surface)]/80 p-4">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <div class="flex items-center gap-1.5">
                    <span class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                      {{ impressionCriteria.label }}
                    </span>
                    <span class="rounded-full border border-[#240A07]/20 bg-[#FFFBFB] px-2.5 py-0.5 font-mono text-[9px] font-bold text-[var(--tier-muted)]">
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
                    class="rounded-full border border-[#240A07]/20 bg-[#FFFBFB] px-2.5 py-0.5 font-mono text-[10px] font-bold text-[var(--tier-muted)]"
                  >
                    AVG {{ communityAvgFor('impression') }}
                  </span>
                  <span class="rounded-full border-2 border-[#240A07] bg-[#FFFBFB] px-2.5 py-0.5 font-mono text-xs font-bold text-[var(--tier-ink)]">
                    {{ form.impression }} / 10
                  </span>
                </div>
              </div>

              <div
                class="mt-3 grid grid-cols-5 gap-1.5 sm:grid-cols-10"
                role="radiogroup"
                aria-label="Impression"
              >
                <button
                  v-for="val in 10"
                  :key="val"
                  type="button"
                  role="radio"
                  :aria-checked="form.impression === val"
                  class="flex h-10 items-center justify-center rounded-full border-2 font-mono text-sm font-bold transition-all"
                  :class="
                    form.impression === val
                      ? 'border-[var(--tier-ink)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--tier-ink)] -translate-y-0.5'
                      : val < form.impression
                        ? 'border-[var(--tier-ink)]/45 bg-[var(--tier-accent-soft)] text-[var(--tier-ink)] hover:border-[var(--tier-ink)]'
                        : 'border-[var(--tier-ink)]/25 bg-[#FFFBFB] text-[var(--tier-muted)] hover:border-[var(--tier-ink)] hover:bg-[var(--tier-surface)]'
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
                  Your Review (Optional · Markdown)
                </label>

                <div class="flex items-center gap-2">
                  <span class="font-mono text-[10px] font-bold text-[var(--tier-muted)]/75">
                    {{ form.description.length }} chars · no limit
                  </span>
                  <div class="inline-flex rounded-full border-2 border-[#240A07] bg-[var(--tier-surface)] p-0.5">
                    <button
                      type="button"
                      class="rounded-full px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase transition-colors"
                      :class="
                        reviewTab === 'write'
                          ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                          : 'text-[var(--tier-muted)] hover:text-[var(--tier-ink)]'
                      "
                      @click="reviewTab = 'write'"
                    >
                      Write
                    </button>
                    <button
                      type="button"
                      class="rounded-full px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase transition-colors"
                      :class="
                        reviewTab === 'preview'
                          ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                          : 'text-[var(--tier-muted)] hover:text-[var(--tier-ink)]'
                      "
                      @click="reviewTab = 'preview'"
                    >
                      Preview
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
                  :key="tool.label"
                  type="button"
                  :title="tool.title"
                  class="rounded-full border border-[#240A07]/35 bg-[var(--tier-surface)] px-3 py-1 font-mono text-[11px] font-bold text-[var(--tier-ink)] transition-colors hover:border-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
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
                placeholder="Write as much as you want — Markdown supported (**bold**, *italic*, ## headings, > quotes, - lists, `code`)..."
                class="input-street resize-y font-sans"
              />

              <div
                v-else
                class="min-h-[120px] max-h-72 overflow-y-auto rounded-2xl border-2 border-[#240A07] bg-[#FFFBFB] p-4 shadow-[3px_3px_0px_#240A07]"
              >
                <div
                  v-if="form.description.trim()"
                  class="md-prose text-sm text-[var(--tier-ink)]"
                  v-html="reviewPreviewHtml"
                />
                <p v-else class="font-mono text-xs uppercase text-[var(--tier-muted)]/70">
                  Nothing to preview yet — switch to Write and add Markdown text.
                </p>
              </div>
            </div>

            <div
              v-if="submitError"
              class="mt-4 rounded-[20px] border-2 border-[#240A07] bg-[#FBE2DF] p-3 text-sm font-bold text-[#240A07] [overflow-wrap:anywhere]"
            >
              {{ submitError }}
            </div>

            <button
              type="submit"
              :disabled="submittingRating"
              class="btn-street mt-5 w-full bg-[var(--tier-accent)] px-6 py-4 text-sm uppercase tracking-wider text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
            >
              <Sparkles class="h-4 w-4" />
              <span>
                {{
                  submittingRating
                    ? 'Submitting Rating...'
                    : `Submit ${previewRankMeta.label} Rating (${formatScore(previewScore)})`
                }}
              </span>
            </button>
          </form>
        </div>

        <!-- RIGHT (5 cols, STICKY): Live Morphing Collectible Preview + Community Breakdown -->
        <aside class="min-w-0 space-y-6 lg:sticky lg:top-24 lg:col-span-5">
          <!-- LIVE MORPHING 3D MEDAL PREVIEW (Visible while actively rating!) -->
          <div
            v-if="authStore.isAuth.value && !alreadyRated?.already_rated"
            class="card-tier relative flex flex-row overflow-visible"
            :class="`card-tier-${previewRankMeta.key}`"
          >
            <!-- Sparkles dynamically appear as you raise your score! -->
            <svg
              v-if="previewRankMeta.sparkles >= 1"
              class="animate-sparkle pointer-events-none absolute -right-3 -top-3 z-30 h-7 w-7 drop-shadow-[1px_2px_0px_#240A07]"
              viewBox="0 0 32 32"
              aria-hidden="true"
            >
              <path
                d="M16 1 C17.2 10.5 21.5 14.8 31 16 C21.5 17.2 17.2 21.5 16 31 C14.8 21.5 10.5 17.2 1 16 C10.5 14.8 14.8 10.5 16 1 Z"
                :fill="previewRankMeta.key === 'diamond' ? '#9CF7F1' : previewRankMeta.key === 'platinum' ? '#DCEBFF' : '#FFE97D'"
                stroke="#240A07"
                stroke-width="1.6"
                stroke-linejoin="round"
              />
            </svg>
            <svg
              v-if="previewRankMeta.sparkles >= 2"
              class="animate-sparkle-delay pointer-events-none absolute -bottom-3 -left-2.5 z-30 h-6 w-6 drop-shadow-[1px_2px_0px_#240A07]"
              viewBox="0 0 32 32"
              aria-hidden="true"
            >
              <path
                d="M16 1 C17.2 10.5 21.5 14.8 31 16 C21.5 17.2 17.2 21.5 16 31 C14.8 21.5 10.5 17.2 1 16 C10.5 14.8 14.8 10.5 16 1 Z"
                :fill="previewRankMeta.key === 'diamond' ? '#E5B4FF' : '#A5C7F0'"
                stroke="#240A07"
                stroke-width="1.6"
                stroke-linejoin="round"
              />
            </svg>

            <div class="relative min-w-0 flex-1 p-5">
              <div
                v-if="previewRankMeta.key === 'diamond' || previewRankMeta.key === 'platinum'"
                class="foil-glitter-light pointer-events-none absolute inset-0 rounded-l-[22px] opacity-35"
                aria-hidden="true"
              />
              <div
                v-else-if="previewRankMeta.key === 'gold'"
                class="foil-glitter-gold pointer-events-none absolute inset-0 rounded-l-[22px] opacity-65"
                aria-hidden="true"
              />

              <div class="relative z-10 flex items-center justify-between gap-4">
                <div>
                  <span
                    class="font-mono text-[10px] font-bold uppercase tracking-widest"
                    :class="previewRankMeta.isDarkCard ? 'text-[#A4FBF4]' : 'text-[#4E140E]'"
                  >
                    LIVE PREVIEW
                  </span>

                  <div class="mt-1 flex items-baseline gap-1.5">
                    <span
                      class="font-mono text-4xl font-bold tracking-tight"
                      :class="previewRankMeta.isDarkCard ? 'text-[#FFFBFB]' : 'text-[#240A07]'"
                    >
                      {{ formatScore(previewScore) }}
                    </span>
                    <span
                      class="font-mono text-xs font-bold"
                      :class="previewRankMeta.isDarkCard ? 'text-white/65' : 'text-[#4E140E]'"
                    >
                      / 25.00
                    </span>
                  </div>

                  <span
                    class="mt-2 inline-block rounded-full border-2 border-[#240A07] px-3.5 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest shadow-[2px_2px_0px_#240A07]"
                    :style="{ backgroundColor: previewRankMeta.bg, color: previewRankMeta.text }"
                  >
                    {{ previewRankMeta.label }} · {{ previewRankMeta.edition }}
                  </span>
                </div>

                <!-- Live Giant Morphing 3D Medal -->
                <div class="relative flex h-28 w-28 shrink-0 items-center justify-center">
                  <img
                    :src="previewRankMeta.svg"
                    alt=""
                    aria-hidden="true"
                    class="animate-spin-slow absolute inset-0 h-full w-full object-contain"
                    :class="
                      previewRankMeta.key === 'platinum'
                        ? 'drop-shadow-[0_0_8px_rgba(185,214,248,0.65)]'
                        : 'drop-shadow-[3px_3px_0px_#240A07]'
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
                :class="previewRankMeta.isDarkCard ? 'border-white/20' : 'border-dashed border-[#240A07]/25'"
              >
                <div class="flex items-center justify-between font-mono text-[10px] font-bold uppercase">
                  <span :class="previewRankMeta.isDarkCard ? 'text-white/75' : 'text-[#4E140E]'">
                    {{ nextTierHint }}
                  </span>
                  <span :class="previewRankMeta.isDarkCard ? 'text-[#A4FBF4]' : 'text-[#240A07]'">
                    {{ previewPercent }}%
                  </span>
                </div>
                <div class="mt-1.5 h-2.5 w-full overflow-hidden rounded-full border border-[#240A07] bg-[#FFFBFB]/90">
                  <div
                    class="h-full rounded-full bg-[var(--tier-accent)] transition-all duration-200"
                    :style="{ width: `${previewPercent}%` }"
                  />
                </div>
              </div>
            </div>

            <!-- Vertical Live Morphing Foil Spine -->
            <div
              class="foil-sheen relative flex w-8 shrink-0 flex-col items-center justify-between overflow-hidden rounded-r-[22px] border-l-2 border-[#240A07] py-4 select-none"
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

          <!-- Community Criteria Breakdown -->
          <Chart
            :avg-attributes="item.avg_attributes"
            title="Criteria Breakdown"
            :progress-color="colorStore.isDynamic ? colorStore.barColor : '#A3D842'"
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
              COMMUNITY REVIEWS
            </span>
            <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)] sm:text-3xl">
              Reviews &amp; Ratings ({{ ratings.length }})
            </h2>
          </div>

          <span
            v-if="hasRatings"
            class="rounded-full border-2 border-[var(--tier-ink)] bg-[var(--tier-surface)] px-3.5 py-1 font-mono text-xs font-bold uppercase text-[var(--tier-ink)]"
          >
            AVG {{ formatScore(item.avg_result) }} // {{ currentRankMeta.label }}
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
                placeholder="Search by author or review text..."
                aria-label="Search reviews"
                class="input-street py-2.5 pl-10 text-sm"
              />
            </div>

            <!-- Sort dropdown -->
            <div class="md:col-span-3">
              <StreetSelect
                v-model="reviewSort"
                :options="reviewSortOptions"
                size="sm"
                aria-label="Sort reviews"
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
                    : 'bg-[#FFFBFB] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                "
                @click="reviewTextOnly = !reviewTextOnly"
              >
                <MessageSquare class="h-3.5 w-3.5" />
                <span>With text only</span>
              </button>

              <button
                v-if="hasActiveReviewFilters"
                type="button"
                class="btn-street bg-[#FFFBFB] px-3.5 py-2 text-xs text-[var(--tier-logo)] hover:bg-[var(--tier-accent-soft)]"
                @click="resetReviewFilters"
              >
                <RotateCcw class="h-3.5 w-3.5" />
                <span>Reset</span>
              </button>
            </div>
          </div>

          <!-- Tier Filter Pills with Live Counts -->
          <div class="mt-3.5 flex flex-wrap items-center gap-2 border-t border-dashed border-[#240A07]/20 pt-3.5">
            <button
              type="button"
              class="btn-street px-3.5 py-1.5 text-xs"
              :class="
                reviewTierFilter === ''
                  ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                  : 'bg-[#FFFBFB] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
              "
              @click="reviewTierFilter = ''"
            >
              <span>All</span>
              <span
                class="rounded-full border px-1.5 py-0.5 font-mono text-[10px]"
                :class="
                  reviewTierFilter === ''
                    ? 'border-current/35 bg-black/10'
                    : 'border-[#240A07]/30 bg-[var(--tier-surface)] text-[var(--tier-muted)]'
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
                  : { backgroundColor: '#FFFBFB', color: 'var(--tier-ink)' }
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
                    : 'border-[#240A07]/25 bg-[var(--tier-surface)] text-[var(--tier-muted)]'
                "
              >
                {{ reviewTierCounts[tier.key] || 0 }}
              </span>
            </button>
          </div>
        </div>

        <div v-if="filteredRatings.length > 0" class="mt-6 grid gap-5 md:grid-cols-2">
          <article
            v-for="r in filteredRatings"
            :key="r.id"
            class="card-poster flex min-w-0 flex-col justify-between overflow-hidden p-5"
          >
            <div class="min-w-0">
              <div class="flex flex-wrap items-center justify-between gap-3">
                <div class="flex min-w-0 flex-1 items-center gap-3">
                  <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border-2 border-[#240A07] bg-[var(--tier-surface)] font-mono text-sm font-bold uppercase text-[var(--tier-ink)]">
                    {{ (r.user?.username || '?').slice(0, 2) }}
                  </div>
                  <div class="min-w-0">
                    <p class="truncate font-display text-base font-extrabold text-[var(--tier-ink)]">
                      {{ r.user?.username || 'Anonymous' }}
                    </p>
                    <p class="font-mono text-[11px] text-[var(--tier-muted)]">
                      {{ formatDate(r.created_at) }}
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
                    v-if="
                      authStore.user.value?.id &&
                      (r.user?.id === authStore.user.value.id ||
                        ['admin', 'moderator'].includes(authStore.user.value.role))
                    "
                    type="button"
                    :disabled="deletingRating"
                    class="btn-street bg-[#FBE2DF] p-2 text-[#A8362C]"
                    aria-label="Delete rating"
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
                  class="mt-2 inline-flex items-center gap-1.5 rounded-full border border-[#240A07]/30 bg-[var(--tier-surface)] px-3 py-1 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-ink)] transition-colors hover:border-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                  @click="openReviewModal(r)"
                >
                  <Maximize2 class="h-3 w-3" />
                  <span>{{ isExpandableReview(r.description) ? 'Read full review' : 'Open review' }}</span>
                </button>
              </div>
            </div>

            <div class="mt-4 flex flex-wrap gap-1.5 border-t border-dashed border-[#240A07]/20 pt-3">
              <span
                v-for="cfg in CRITERIA_CONFIG"
                :key="cfg.key"
                class="rounded-full border border-[#240A07]/20 bg-[var(--tier-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]"
              >
                {{ cfg.label }}: {{ r[cfg.key] }}/{{ cfg.max }}
              </span>
            </div>
          </article>
        </div>

        <div
          v-else-if="ratings.length > 0"
          class="card-poster bg-halftone mt-6 flex flex-col items-center gap-3 p-10 text-center"
        >
          <Search class="h-8 w-8 text-[var(--tier-logo)]" />
          <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
            No Reviews Match Your Filters
          </h3>
          <p class="max-w-sm text-sm text-[var(--tier-muted)]">
            Try choosing another rank tier or clearing the search and text-only filters.
          </p>
          <button
            type="button"
            class="btn-street mt-1 bg-[var(--tier-accent)] px-5 py-2.5 text-xs uppercase text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
            @click="resetReviewFilters"
          >
            <RotateCcw class="h-3.5 w-3.5" />
            <span>Reset Filters</span>
          </button>
        </div>

        <div
          v-else
          class="card-poster bg-halftone mt-6 flex flex-col items-center gap-3 p-10 text-center"
        >
          <MessageSquare class="h-8 w-8 text-[var(--tier-logo)]" />
          <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
            No Reviews Yet
          </h3>
          <p class="max-w-sm text-sm text-[var(--tier-muted)]">
            Be the first to rate this item and set its starting rank.
          </p>
        </div>
      </section>
    </template>

    <!-- Full Markdown Review Modal styled to Reviewer's Tier -->
    <ReviewModal
      :open="Boolean(activeReview)"
      :rating="activeReview"
      :item-title="item?.title || ''"
      :fallback-author="authStore.user.value?.username || 'Anonymous'"
      @close="activeReview = null"
    />
  </section>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, reactive, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { Heart, Maximize2, MessageSquare, RotateCcw, Search, Sparkles, Trash2 } from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { applyTierTheme, colorStore, resetColors } from '@/store/colorStore';
import { toast } from '@/store/toastStore';
import {
  CRITERIA_CONFIG,
  RANK_META,
  calculateRatingResult,
  formatScore,
  getRankMeta,
} from '@/utils/ranking';
import {
  isExpandableReview,
  markdownToPreviewText,
  renderMarkdown,
} from '@/utils/markdown';
import Chart from '@/components/Chart.vue';
import ReviewModal from '@/components/ReviewModal.vue';
import StreetSelect from '@/components/StreetSelect.vue';

const reviewSortOptions = [
  { value: 'newest', label: 'Newest First' },
  { value: 'oldest', label: 'Oldest First' },
  { value: 'highest', label: 'Highest Score' },
  { value: 'lowest', label: 'Lowest Score' },
];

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
const reviewTab = ref('write');
const activeReview = ref(null);
const reviewTierFilter = ref('');
const reviewSort = ref('newest');
const reviewTextOnly = ref(false);
const reviewSearch = ref('');
const turbulenceRef = ref(null);
let animFrameId = null;
let isUnmounted = false;
let loadSeq = 0;

const REVIEW_TIERS = [
  RANK_META.diamond,
  RANK_META.platinum,
  RANK_META.gold,
  RANK_META.silver,
  RANK_META.bronze,
  RANK_META.dirt,
];

const MD_TOOLS = [
  { label: 'B', title: 'Bold (**text**)', prefix: '**', suffix: '**', placeholder: 'bold text' },
  { label: 'I', title: 'Italic (*text*)', prefix: '*', suffix: '*', placeholder: 'italic text' },
  { label: 'S', title: 'Strikethrough (~~text~~)', prefix: '~~', suffix: '~~', placeholder: 'struck text' },
  { label: 'H2', title: 'Heading (## Heading)', prefix: '## ', suffix: '', placeholder: 'Section title', lineStart: true },
  { label: 'Quote', title: 'Blockquote (> quote)', prefix: '> ', suffix: '', placeholder: 'Key takeaway', lineStart: true },
  { label: 'List', title: 'Bullet list (- item)', prefix: '- ', suffix: '', placeholder: 'Point', lineStart: true },
  { label: 'Code', title: 'Inline code (`code`)', prefix: '`', suffix: '`', placeholder: 'code' },
  { label: 'HR', title: 'Divider (---)', prefix: '\n---\n', suffix: '', placeholder: '' },
];

const coreCriteria = CRITERIA_CONFIG.filter((c) => c.key !== 'impression');
const impressionCriteria = CRITERIA_CONFIG.find((c) => c.key === 'impression');

const SCORE_PRESETS = [
  {
    label: 'DIRT',
    values: { idea: 1, quality: 1, emotion: 1, structure: 1, meaning: 1, re_experience: 1, impression: 1 },
  },
  {
    label: 'MID',
    values: { idea: 3, quality: 3, emotion: 3, structure: 3, meaning: 2, re_experience: 2, impression: 5 },
  },
  {
    label: 'GOLD',
    values: { idea: 4, quality: 4, emotion: 3, structure: 4, meaning: 3, re_experience: 3, impression: 7 },
  },
  {
    label: 'PEAK',
    values: { idea: 5, quality: 5, emotion: 4, structure: 5, meaning: 4, re_experience: 4, impression: 9 },
  },
  {
    label: 'MAX 25',
    values: { idea: 5, quality: 5, emotion: 5, structure: 5, meaning: 5, re_experience: 5, impression: 10 },
  },
];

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
const heroIsDark = computed(() => hasRatings.value && Boolean(currentRankMeta.value.isDarkCard));
const isLongDescription = computed(() => String(item.value?.description || '').length > 260);

const previewScore = computed(() => calculateRatingResult(form));
const previewRankMeta = computed(() => getRankMeta(previewScore.value));

const previewPercent = computed(() => {
  const pct = ((previewScore.value - 4.8) / (25 - 4.8)) * 100;
  return Math.max(2, Math.min(100, Math.round(pct)));
});

const nextTierHint = computed(() => {
  const s = previewScore.value;
  if (s > 22) return 'TOP TIER UNLOCKED — DIAMOND';
  if (s > 19) return `+${(22.01 - s).toFixed(2)} PTS TO DIAMOND`;
  if (s > 15) return `+${(19.01 - s).toFixed(2)} PTS TO PLATINUM`;
  if (s > 10) return `+${(15.01 - s).toFixed(2)} PTS TO GOLD`;
  if (s > 5) return `+${(10.01 - s).toFixed(2)} PTS TO SILVER`;
  return `+${(5.01 - s).toFixed(2)} PTS TO BRONZE`;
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

function formatDate(iso) {
  if (!iso) return 'Just now';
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
    errorMsg.value = extractApiError(err, 'Could not load object details.');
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

async function toggleFavorite() {
  if (!authStore.isAuth.value) {
    toast.info('Sign in to bookmark items to your favorites.');
    router.push({ name: 'login', query: { redirect: route.fullPath } });
    return;
  }
  if (!item.value || favLoading.value) return;

  const previous = Boolean(item.value.is_favorite);
  item.value.is_favorite = !previous;
  favLoading.value = true;
  try {
    const { data } = await api.post(`/items/${item.value.id}/favorite`);
    item.value.is_favorite = Boolean(data?.is_favorite);
    toast.success(
      item.value.is_favorite ? 'Pinned to your Favorites.' : 'Removed from Favorites.'
    );
  } catch (err) {
    item.value.is_favorite = previous;
    toast.error(extractApiError(err, 'Could not update favorite status.'));
  } finally {
    favLoading.value = false;
  }
}

async function submitRating() {
  submitError.value = '';
  submittingRating.value = true;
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
    toast.success(`Rating submitted (${formatScore(previewScore.value)})!`);
    form.description = '';
    reviewTab.value = 'write';
    await refreshRatingsOnly();
  } catch (err) {
    submitError.value = extractApiError(err, 'Failed to submit rating.');
  } finally {
    submittingRating.value = false;
  }
}

async function handleDeleteRating(ratingId) {
  if (!ratingId || deletingRating.value) return;
  deletingRating.value = true;
  try {
    await api.delete(`/ratings/${ratingId}`);
    toast.info('Your verdict was removed.');
    await refreshRatingsOnly();
  } catch (err) {
    toast.error(extractApiError(err, 'Failed to delete rating.'));
  } finally {
    deletingRating.value = false;
  }
}

function startGlassShimmer() {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  let tick = 0;
  const loop = () => {
    tick += 0.015;
    if (turbulenceRef.value) {
      const fx = (0.011 + Math.sin(tick) * 0.002).toFixed(4);
      const fy = (0.015 + Math.cos(tick * 0.8) * 0.002).toFixed(4);
      turbulenceRef.value.setAttribute('baseFrequency', `${fx} ${fy}`);
    }
    animFrameId = requestAnimationFrame(loop);
  };
  animFrameId = requestAnimationFrame(loop);
}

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
  loadAll();
  startGlassShimmer();
});

onUnmounted(() => {
  isUnmounted = true;
  if (animFrameId) cancelAnimationFrame(animFrameId);
  resetColors();
});
</script>
