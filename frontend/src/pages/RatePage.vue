<template>
  <section class="relative mx-auto max-w-7xl px-5 py-10 sm:px-8 sm:py-14 lg:px-10">
    <!-- Tier-Synced WebGL Aurora & Rays Backdrop (teleported to body behind UI) -->
    <Teleport to="body">
      <Transition name="backdrop-fade" appear>
        <ShaderTierBackdrop
          v-if="item"
          :tier-key="heroTierKey"
          :bg-color="colorStore.bgColor"
          :accent-color="colorStore.accentColor"
          :logo-color="colorStore.logoColor"
          :bar-color="colorStore.barColor"
        />
      </Transition>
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
            :to="`/categories/${safePathSegment(resolvedCatId)}`"
            class="max-w-full rounded-full border border-transparent px-2.5 py-0.5 transition-colors [overflow-wrap:anywhere] hover:border-[var(--kr-outline)] hover:bg-[var(--tier-surface)]"
          >
            {{ item.subcategory?.category?.name ? translateSeededName(item.subcategory.category.name) : t('catalog.categoryFallback') }}
          </router-link>
        </template>
        <template v-if="resolvedSubId">
          <span>/</span>
          <router-link
            :to="`/categories/${safePathSegment(resolvedCatId || 'all')}/${safePathSegment(resolvedSubId)}`"
            class="max-w-full rounded-full border border-transparent px-2.5 py-0.5 transition-colors [overflow-wrap:anywhere] hover:border-[var(--kr-outline)] hover:bg-[var(--tier-surface)]"
          >
            {{ item.subcategory?.name ? translateSeededName(item.subcategory.name) : t('catalog.subcategoryFallback') }}
          </router-link>
        </template>
        <template v-if="item.parent_id && item.parent_title">
          <span>/</span>
          <router-link
            :to="`/categories/${safePathSegment(resolvedCatId || 'archive')}/${safePathSegment(resolvedSubId || 'general')}/${safePathSegment(item.parent_id)}/rate`"
            class="max-w-full rounded-full border border-transparent px-2.5 py-0.5 transition-colors [overflow-wrap:anywhere] hover:border-[var(--kr-outline)] hover:bg-[var(--tier-surface)]"
          >
            {{ item.parent_title }}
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
                <template v-if="coverUrl && !coverFailed">
                  <div
                    v-if="!coverLoaded"
                    class="absolute inset-0 animate-pulse bg-[var(--kr-skeleton)]"
                    aria-hidden="true"
                  />
                  <img
                    :key="coverUrl"
                    :src="coverUrl"
                    :alt="item.title"
                    fetchpriority="high"
                    decoding="async"
                    crossOrigin="anonymous"
                    class="h-full w-full object-cover transition-opacity duration-300"
                    :class="coverLoaded ? 'opacity-100' : 'opacity-0'"
                    @load="coverLoaded = true"
                    @error="onCoverError"
                  />
                </template>
                <div v-else class="bg-halftone relative flex h-full w-full flex-col items-center justify-center p-4 text-center">
                  <div
                    class="flex aspect-square w-[86%] flex-col items-center justify-center rounded-full border-2 border-dashed border-[var(--kr-outline)]/40 p-3"
                    :class="heroIsDark ? 'bg-[#0D1635]/90' : 'bg-[#FFFFFF]/85'"
                  >
                    <span
                      class="font-display text-xl font-extrabold tracking-tight"
                      :class="heroIsDark ? 'text-white/40' : 'text-[#0B1536]/60'"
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
                        ? 'bg-[var(--tier-logo)] text-[#08112B]'
                        : 'bg-[var(--tier-logo)] text-[#FFFFFF]'
                      : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]'
                  "
                  @click="toggleFavorite"
                >
                  <Heart class="h-3.5 w-3.5" :class="item.is_favorite ? 'fill-current' : ''" />
                  <span>{{ item.is_favorite ? t('rate.savedItem') : t('rate.saveItem') }}</span>
                </button>

                <!-- Seasonal Cover Stickers -->
                <div
                  v-if="itemSeasonBadges.length > 0"
                  class="pointer-events-none absolute bottom-2.5 left-2.5 z-20 flex max-w-[calc(100%-1.25rem)] flex-wrap gap-1.5"
                >
                  <SeasonSticker
                    v-for="(badge, bIdx) in itemSeasonBadges"
                    :key="bIdx"
                    :season-code="badge.seasonCode"
                    :rank="badge.rank"
                    :label-override="badge.label"
                    size="xs"
                  />
                </div>
              </div>

              <!-- Quick Item Action Pills: VS, Collection, Report -->
              <div class="mt-2.5 flex flex-wrap justify-center gap-1.5">
                <router-link
                  :to="`/compare?ids=${safePathSegment(item.id)}`"
                  class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-1 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                >
                  VS
                </router-link>
                <button
                  v-if="authStore.isAuth.value"
                  type="button"
                  class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-1 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                  @click="collectionModalOpen = true"
                >
                  {{ t('rate.addToCollection') }}
                </button>
                <button
                  v-if="canEditItem"
                  type="button"
                  class="inline-flex cursor-pointer items-center gap-1 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-1 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                  @click="editModalOpen = true"
                >
                  <Pencil class="h-3 w-3 shrink-0" />
                  <span>{{ isDirectEdit ? t('editEntity.editBtn') : t('editEntity.requestEditBtn') }}</span>
                </button>
                <button
                  v-if="authStore.isAuth.value"
                  type="button"
                  class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-1 font-mono text-[10px] font-bold uppercase text-[var(--kr-crimson)] hover:bg-[var(--kr-danger-bg)]"
                  @click="openReport('item', item.id, item.title)"
                >
                  {{ t('rate.reportBtn') }}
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
                      : 'border-[#0B1536] bg-[#FFFFFF]/90 text-[var(--tier-muted)]'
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
                <router-link
                  v-for="sg in itemSubgenres"
                  :key="sg.id"
                  :to="subgenreSearchRoute(sg)"
                  class="inline-flex max-w-full items-center gap-1 rounded-full border px-3 py-0.5 font-mono text-[11px] font-bold uppercase transition-colors hover:border-[var(--kr-outline)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)] [overflow-wrap:anywhere]"
                  :class="
                    heroIsDark
                      ? 'border-white/30 bg-white/10 text-[#F5F8FF]'
                      : 'border-[#0B1536]/60 bg-[var(--kr-surface)] text-[var(--tier-ink)]'
                  "
                >
                  <span aria-hidden="true">+</span>
                  <span>{{ translateSeededName(sg.name) }}</span>
                </router-link>
                <span
                  v-if="hasRatings"
                  class="sticker-diecut-sm rounded-full border px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
                  :class="
                    heroIsDark
                      ? 'border-[#A4FBF4]/50 bg-[#13162D] text-[#A4FBF4]'
                      : 'border-[#0B1536] bg-[var(--tier-surface)] text-[var(--tier-ink)]'
                  "
                >
                  <ScrambleText :text="currentRankMeta.edition" trigger="mount" />
                </span>
                <span
                  v-if="item.release_year !== null && item.release_year !== undefined && item.release_year !== ''"
                  class="rounded-full border px-3 py-0.5 font-mono text-[11px] font-bold uppercase tabular-nums"
                  :class="
                    heroIsDark
                      ? 'border-white/30 bg-white/10 text-[#F5F8FF]'
                      : 'border-[#0B1536] bg-[var(--kr-surface)] text-[var(--tier-ink)]'
                  "
                >
                  {{ item.release_year }}
                </span>
                <router-link
                  v-if="item.creator?.id && item.creator?.name"
                  :to="`/creators/${safePathSegment(item.creator.id)}`"
                  class="inline-flex max-w-full items-center gap-1.5 rounded-full border border-[var(--kr-outline)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase transition-colors hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                  :class="
                    heroIsDark
                      ? 'border-white/35 bg-white/10 text-[#F5F8FF]'
                      : 'bg-[var(--kr-surface)] text-[var(--tier-ink)]'
                  "
                >
                  <User class="h-3 w-3 shrink-0" />
                  <span class="truncate">{{ item.creator.name }}</span>
                </router-link>
              </div>

              <h1
                class="mt-3 font-display text-3xl font-extrabold leading-tight [overflow-wrap:anywhere] sm:text-4xl lg:text-5xl"
                :class="heroIsDark ? 'text-[#F5F8FF]' : 'text-[var(--tier-ink)]'"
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
           BAND 1.5: CONTAINER TRACKLIST / PARTS BLOCK
           ================================================================= -->
      <section
        v-if="item.item_kind === 'container'"
        class="card-poster mt-8 rounded-[24px] p-6 sm:p-7"
      >
        <div class="flex flex-wrap items-start justify-between gap-4 border-b-2 border-dashed border-[var(--kr-outline)]/35 pb-4">
          <div class="min-w-0">
            <div class="flex flex-wrap items-center gap-2">
              <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
                <ListMusic v-if="itemMetaTemplate === 'music'" class="h-3.5 w-3.5 shrink-0" />
                <Layers v-else class="h-3.5 w-3.5 shrink-0" />
                <span>{{ containerBlockBadge }}</span>
              </span>
              <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase tabular-nums text-[var(--tier-ink)]">
                {{ containerPartsCountLabel }}
              </span>
            </div>
            <h2 class="mt-2 font-display text-2xl font-extrabold text-[var(--tier-ink)]">
              {{ item.title }}
            </h2>
          </div>

          <div class="flex flex-wrap items-center gap-2">
            <span
              v-if="Number(item.children_rated_count || 0) > 0 && item.children_avg_result > 0"
              class="inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-1 font-mono text-xs font-extrabold tabular-nums shadow-[2px_2px_0px_var(--kr-shadow)]"
              :style="{
                backgroundColor: getRankMeta(item.children_avg_result).bg,
                color: getRankMeta(item.children_avg_result).text,
              }"
            >
              {{
                t('rate.children.communityAvgLabel', {
                  score: formatScore(item.children_avg_result),
                  rated: item.children_rated_count ?? 0,
                  total: item.children_count ?? sortedChildren.length,
                })
              }}
            </span>
            <span
              v-if="Number(item.user_children_rated_count || 0) > 0 && item.user_children_avg_result > 0"
              class="inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-3.5 py-1 font-mono text-xs font-extrabold tabular-nums text-[var(--tier-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]"
            >
              {{
                t('rate.children.userAvgLabel', {
                  score: formatScore(item.user_children_avg_result),
                  rated: item.user_children_rated_count ?? 0,
                  total: item.children_count ?? sortedChildren.length,
                })
              }}
            </span>
          </div>
        </div>

        <!-- Children List -->
        <div v-if="sortedChildren.length > 0" class="mt-5 space-y-2.5">
          <div
            v-for="(child, idx) in sortedChildren"
            :key="child.id"
            class="flex flex-wrap items-center justify-between gap-3 rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-3 transition-colors hover:bg-[var(--tier-accent-soft)]/50"
          >
            <div class="flex min-w-0 flex-1 items-center gap-3">
              <span class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]">
                {{ String(child.position ?? idx + 1).padStart(2, '0') }}
              </span>
              <div class="min-w-0 flex-1">
                <router-link
                  :to="childRateRoute(child)"
                  class="block font-display text-sm font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere] hover:text-[var(--kr-crimson)] hover:underline sm:text-base"
                >
                  {{ child.title }}
                </router-link>
                <p class="font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                  {{ tp('common.votes', child.ratings_count || 0) }}
                </p>
              </div>
            </div>

            <div class="flex shrink-0 flex-wrap items-center gap-2">
              <span
                v-if="child.user_result !== null && child.user_result !== undefined"
                class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-3 py-1 font-mono text-[11px] font-bold tabular-nums text-[var(--tier-ink)]"
              >
                {{ t('rate.children.yourScoreShort', { score: formatScore(child.user_result) }) }}
              </span>

              <span
                v-if="child.avg_result !== null && child.avg_result !== undefined && Number(child.ratings_count || 0) > 0"
                class="rounded-full border-2 border-[var(--kr-outline)] px-3 py-0.5 font-mono text-xs font-extrabold tabular-nums shadow-[2px_2px_0px_var(--kr-shadow)]"
                :style="{
                  backgroundColor: getRankMeta(child.icon || child.avg_result).bg,
                  color: getRankMeta(child.icon || child.avg_result).text,
                }"
              >
                {{ formatScore(child.avg_result) }}
              </span>
              <span
                v-else
                class="rounded-full border border-[var(--kr-outline)]/40 bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-xs font-bold text-[var(--tier-muted)]"
              >
                —
              </span>

              <button
                v-if="canEditChild(child)"
                type="button"
                :disabled="loadingChildEditId === child.id"
                class="btn-street h-8 w-8 shrink-0 rounded-full bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                :aria-label="t('rate.children.editChildBtn')"
                @click="openChildEditModal(child)"
              >
                <Pencil class="h-3.5 w-3.5 shrink-0" />
              </button>

              <router-link
                :to="childRateRoute(child)"
                class="btn-street bg-[var(--tier-accent)] px-3.5 py-1.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
              >
                <span>
                  {{
                    child.user_result !== null && child.user_result !== undefined
                      ? t('rate.children.openChildBtn')
                      : t('rate.children.rateChildBtn')
                  }}
                </span>
                <ArrowRight class="h-3.5 w-3.5 shrink-0" />
              </router-link>
            </div>
          </div>
        </div>

        <p
          v-else
          class="mt-4 rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] px-4 py-5 text-center font-mono text-xs font-bold text-[var(--tier-muted)]"
        >
          {{ t('rate.children.emptyTitle') }}
        </p>

        <!-- Inline Add Track / Part for Authenticated Users -->
        <div v-if="authStore.isAuth.value" class="mt-4">
          <button
            v-if="!addChildOpen"
            type="button"
            class="btn-street bg-[var(--kr-surface)] px-4 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
            @click="addChildOpen = true"
          >
            <Plus class="h-3.5 w-3.5 shrink-0" />
            <span>{{ addChildButtonLabel }}</span>
          </button>

          <form
            v-else
            class="space-y-3 rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-4 shadow-[3px_3px_0px_var(--kr-shadow)]"
            @submit.prevent="submitNewChild"
          >
            <div class="grid gap-3 sm:grid-cols-12">
              <div class="min-w-0 sm:col-span-6">
                <input
                  v-model.trim="newChildTitle"
                  type="text"
                  maxlength="200"
                  :placeholder="addChildPlaceholder"
                  class="input-street py-2.5 text-sm"
                  required
                />
              </div>
              <div class="min-w-0 sm:col-span-6">
                <input
                  v-model.trim="newChildDesc"
                  type="text"
                  maxlength="500"
                  :placeholder="t('rate.children.addDescPlaceholder')"
                  class="input-street py-2.5 text-sm"
                />
              </div>
            </div>

            <p v-if="newChildError" class="font-mono text-xs font-bold text-[var(--kr-crimson)]">
              {{ newChildError }}
            </p>

            <div class="flex flex-wrap items-center gap-2">
              <button
                type="submit"
                :disabled="addingChild"
                class="btn-street bg-[var(--tier-accent)] px-4 py-2 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
              >
                <Plus class="h-3.5 w-3.5 shrink-0" />
                <span>{{ addingChild ? t('rate.children.adding') : t('rate.children.addSubmit') }}</span>
              </button>
              <button
                type="button"
                :disabled="addingChild"
                class="btn-street bg-[var(--kr-surface)] px-4 py-2 text-xs text-[var(--tier-ink)]"
                @click="cancelNewChild"
              >
                {{ t('common.cancel') }}
              </button>
            </div>
          </form>
        </div>
      </section>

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
            v-else-if="alreadyRated?.already_rated && alreadyRated.rating && !editingRatingId"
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
                  {{
                    alreadyRated.rating[cfg.key] !== null && alreadyRated.rating[cfg.key] !== undefined
                      ? `${alreadyRated.rating[cfg.key]} / ${cfg.max}`
                      : t('rate.naShort')
                  }}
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

            <div class="mt-6 flex flex-wrap gap-3">
              <button
                type="button"
                :disabled="deletingRating"
                class="btn-street flex-1 bg-[var(--tier-accent)] px-5 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                @click="startEditRating"
              >
                <Pencil class="h-4 w-4" />
                <span>{{ t('rate.editRatingBtn') }}</span>
              </button>

              <button
                type="button"
                :disabled="deletingRating"
                class="btn-street flex-1 bg-[var(--kr-danger-bg)] px-5 py-3 text-sm text-[var(--kr-crimson)] hover:opacity-90"
                @click="handleDeleteRating(alreadyRated.rating.id)"
              >
                <Trash2 class="h-4 w-4" />
                <span>{{ deletingRating ? t('rate.removing') : t('rate.deleteRatingAndRerate') }}</span>
              </button>
            </div>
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
                  {{ tp('rate.studioEyebrowCount', criteriaList.length) }}
                </span>
                <h2 class="mt-0.5 font-display text-2xl font-extrabold text-[var(--tier-ink)] sm:text-3xl">
                  {{ editingRatingId ? t('rate.editRatingBtn') : t('rate.rateThisItem') }}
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

            <!-- Category Criteria Hints Selector Strip (for universal preset) -->
            <div
              v-if="showCategoryGuideStrip"
              class="mt-4 flex flex-wrap items-center justify-between gap-2 rounded-[24px] border-2 border-[var(--kr-outline)]/40 bg-[var(--kr-surface-soft)] px-3.5 py-2.5"
            >
              <span class="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                {{ t('rate.categoryGuideLabel') }}:
              </span>
              <div class="flex flex-wrap items-center gap-1.5">
                <button
                  v-for="group in categoryHintGroups"
                  :key="group.id"
                  type="button"
                  class="cursor-pointer rounded-full border px-3 py-1 font-mono text-[10px] font-bold uppercase transition-colors"
                  :class="
                    activeHintGroup === group.id
                      ? 'border-[var(--kr-outline)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                      : 'border-[var(--kr-outline)]/35 bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                  "
                  @click="manualHintGroup = group.id"
                >
                  {{ group.label }}
                </button>
              </div>
            </div>

            <!-- Core Criteria (1..5 Tactile Number Pads in crisp 2-col grid) -->
            <div class="mt-4 grid gap-3.5 sm:grid-cols-2">
              <div
                v-for="cfg in coreCriteria"
                :key="cfg.key"
                class="flex flex-col justify-between rounded-[24px] border-2 bg-[var(--tier-surface)]/80 p-3.5 transition-colors hover:border-[var(--kr-outline)]"
                :class="
                  isCriterionSkipped(cfg.key)
                    ? 'border-dashed border-[var(--kr-outline)]/35 opacity-80'
                    : form[cfg.key] < 2
                      ? 'border-[var(--kr-crimson)]'
                      : 'border-[var(--kr-outline)]/35'
                "
              >
                <div class="flex items-start justify-between gap-2">
                  <div class="min-w-0">
                    <div class="flex flex-wrap items-center gap-1.5">
                      <span class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                        {{ cfg.label }}
                      </span>
                      <span class="rounded-full border border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[9px] font-bold text-[var(--tier-muted)]">
                        ×{{ cfg.weight.toFixed(2) }}
                      </span>
                      <span
                        v-if="!isCriterionSkipped(cfg.key) && form[cfg.key] < 2"
                        class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] px-2 py-0.5 font-mono text-[9px] font-bold uppercase text-[var(--kr-crimson)]"
                      >
                        {{ t('rate.criterionPenaltyBadge', { penalty: criterionPenaltyDisplay(cfg.key) }) }}
                      </span>
                    </div>
                    <p class="mt-0.5 text-[11px] font-medium leading-snug text-[var(--tier-muted)]/90 [overflow-wrap:anywhere]">
                      {{ criterionHintFor(cfg) }}
                    </p>
                  </div>

                  <div class="flex shrink-0 items-center gap-1.5">
                    <span
                      v-if="hasRatings && communityAvgFor(cfg.key) !== null"
                      class="rounded-full border border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold text-[var(--tier-muted)]"
                      :title="t('rate.communityAvgTitle')"
                    >
                      {{ t('common.avg') }} {{ communityAvgFor(cfg.key) }}
                    </span>
                    <button
                      type="button"
                      :disabled="isLastActiveCriterion(cfg.key)"
                      :aria-pressed="isCriterionSkipped(cfg.key)"
                      :aria-label="
                        isCriterionSkipped(cfg.key)
                          ? t('rate.unskipCriterionAria', { label: cfg.label })
                          : t('rate.skipCriterionAria', { label: cfg.label })
                      "
                      class="cursor-pointer rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase transition-colors"
                      :class="
                        isCriterionSkipped(cfg.key)
                          ? 'border-[var(--kr-outline)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                          : isLastActiveCriterion(cfg.key)
                            ? 'cursor-not-allowed border-[var(--kr-outline)]/25 bg-[var(--kr-surface)] text-[var(--tier-muted)] opacity-45'
                            : 'border-[var(--kr-outline)]/40 bg-[var(--kr-surface)] text-[var(--tier-muted)] hover:border-[var(--kr-outline)] hover:text-[var(--tier-ink)]'
                      "
                      @click="toggleSkipCriterion(cfg.key)"
                    >
                      {{ t('rate.naShort') }}
                    </button>
                    <div class="group/help relative">
                      <button
                        type="button"
                        class="flex h-7 w-7 cursor-pointer items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] text-[var(--tier-ink)] shadow-[2px_2px_0px_var(--kr-shadow)] transition-all hover:-translate-y-0.5 hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                        :aria-label="t('rate.criterionHelpAria', { label: cfg.label })"
                        @click="openCriterionHelp(cfg.key)"
                      >
                        <HelpCircle class="h-3.5 w-3.5" />
                      </button>
                      <span
                        class="pointer-events-none absolute bottom-[calc(100%+8px)] right-0 z-30 hidden whitespace-nowrap rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-1 font-mono text-[10px] font-bold text-[var(--tier-ink)] opacity-0 shadow-[3px_3px_0px_var(--kr-shadow)] transition-opacity duration-150 group-hover/help:opacity-100 group-focus-within/help:opacity-100 sm:block"
                        aria-hidden="true"
                      >
                        {{ t('rate.criterionHelpTitle') }}
                      </span>
                    </div>
                  </div>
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
                        : !isCriterionSkipped(cfg.key) && val < form[cfg.key]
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

            <!-- Impression Criterion (1..10 Full-Width Tactile Bar) -->
            <div
              v-if="impressionCriteria"
              class="mt-3.5 rounded-[24px] border-2 bg-[var(--tier-surface)]/80 p-4"
              :class="
                isCriterionSkipped('impression')
                  ? 'border-dashed border-[var(--kr-outline)]/35 opacity-80'
                  : form.impression < 2
                    ? 'border-[var(--kr-crimson)]'
                    : 'border-[var(--kr-outline)]/35'
              "
            >
              <div class="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <div class="flex flex-wrap items-center gap-1.5">
                    <span class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                      {{ impressionCriteria.label }}
                    </span>
                    <span class="rounded-full border border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[9px] font-bold text-[var(--tier-muted)]">
                      ×{{ impressionCriteria.weight.toFixed(2) }}
                    </span>
                    <span
                      v-if="!isCriterionSkipped('impression') && form.impression < 2"
                      class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] px-2 py-0.5 font-mono text-[9px] font-bold uppercase text-[var(--kr-crimson)]"
                    >
                      {{ t('rate.criterionPenaltyBadge', { penalty: criterionPenaltyDisplay('impression') }) }}
                    </span>
                  </div>
                  <p class="mt-0.5 text-[11px] font-medium text-[var(--tier-muted)]/90 [overflow-wrap:anywhere]">
                    {{ criterionHintFor(impressionCriteria) }}
                  </p>
                </div>

                <div class="flex flex-wrap items-center gap-2">
                  <span
                    v-if="hasRatings && communityAvgFor('impression') !== null"
                    class="rounded-full border border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold text-[var(--tier-muted)]"
                  >
                    {{ t('common.avg') }} {{ communityAvgFor('impression') }}
                  </span>
                  <button
                    type="button"
                    :disabled="isLastActiveCriterion('impression')"
                    :aria-pressed="isCriterionSkipped('impression')"
                    :aria-label="
                      isCriterionSkipped('impression')
                        ? t('rate.unskipCriterionAria', { label: impressionCriteria.label })
                        : t('rate.skipCriterionAria', { label: impressionCriteria.label })
                    "
                    class="cursor-pointer rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase transition-colors"
                    :class="
                      isCriterionSkipped('impression')
                        ? 'border-[var(--kr-outline)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                        : isLastActiveCriterion('impression')
                          ? 'cursor-not-allowed border-[var(--kr-outline)]/25 bg-[var(--kr-surface)] text-[var(--tier-muted)] opacity-45'
                          : 'border-[var(--kr-outline)]/40 bg-[var(--kr-surface)] text-[var(--tier-muted)] hover:border-[var(--kr-outline)] hover:text-[var(--tier-ink)]'
                    "
                    @click="toggleSkipCriterion('impression')"
                  >
                    {{ t('rate.naShort') }}
                  </button>
                  <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-xs font-bold text-[var(--tier-ink)]">
                    {{ !isCriterionSkipped('impression') ? `${form.impression} / 10` : t('rate.naShort') }}
                  </span>
                  <div class="group/help relative">
                    <button
                      type="button"
                      class="flex h-7 w-7 cursor-pointer items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] text-[var(--tier-ink)] shadow-[2px_2px_0px_var(--kr-shadow)] transition-all hover:-translate-y-0.5 hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                      :aria-label="t('rate.criterionHelpAria', { label: impressionCriteria.label })"
                      @click="openCriterionHelp('impression')"
                    >
                      <HelpCircle class="h-3.5 w-3.5" />
                    </button>
                    <span
                      class="pointer-events-none absolute bottom-[calc(100%+8px)] right-0 z-30 hidden whitespace-nowrap rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-1 font-mono text-[10px] font-bold text-[var(--tier-ink)] opacity-0 shadow-[3px_3px_0px_var(--kr-shadow)] transition-opacity duration-150 group-hover/help:opacity-100 group-focus-within/help:opacity-100 sm:block"
                      aria-hidden="true"
                    >
                      {{ t('rate.criterionHelpTitle') }}
                    </span>
                  </div>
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
                      : !isCriterionSkipped('impression') && val < form.impression
                        ? 'border-[var(--kr-outline)]/50 bg-[var(--tier-accent-soft)] text-[var(--tier-ink)] hover:border-[var(--kr-outline)]'
                        : 'border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] text-[var(--tier-muted)] hover:border-[var(--kr-outline)] hover:bg-[var(--tier-surface)]'
                  "
                  @click="form.impression = val"
                >
                  {{ val }}
                </button>
              </div>
            </div>

            <!-- Live Penalty Indicator (when any criterion < 2) -->
            <div
              v-if="previewBreakdown.penalty > 0"
              class="mt-4 flex flex-wrap items-center justify-between gap-2 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] px-4 py-3 text-xs font-bold text-[var(--tier-ink)] shadow-[3px_3px_0px_var(--kr-shadow)]"
              role="status"
            >
              <div class="min-w-0">
                <p class="font-mono text-xs font-extrabold uppercase text-[var(--kr-crimson-ink)]">
                  {{ t('rate.penaltyActive', { penalty: previewBreakdown.penalty.toFixed(2) }) }}
                </p>
                <p class="mt-0.5 font-mono text-[11px] font-bold text-[var(--tier-ink)]">
                  {{
                    t('rate.penaltyBreakdown', {
                      raw: previewBreakdown.raw.toFixed(2),
                      penalty: previewBreakdown.penalty.toFixed(2),
                      total: previewBreakdown.total.toFixed(2),
                    })
                  }}
                </p>
              </div>
              <span
                v-if="previewBreakdown.isFloored"
                class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)]"
              >
                {{ t('rate.penaltyFloorNote') }}
              </span>
            </div>

            <!-- KXP Reward Hint & Live 40-char Review Bonus Progress -->
            <div class="mt-4 rounded-[22px] border-2 border-[var(--kr-outline)]/40 bg-[var(--kr-surface-soft)] px-4 py-3">
              <div class="flex flex-wrap items-center justify-between gap-2 font-mono text-[11px] font-bold">
                <div class="flex flex-wrap items-center gap-2">
                  <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-2.5 py-0.5 text-[10px] text-[var(--tier-contrast-ink)]">
                    {{ t('rate.kxpRatingBonus') }}
                  </span>
                  <span
                    class="rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 text-[10px]"
                    :class="
                      reviewLength >= 40
                        ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                        : 'bg-[var(--kr-surface)] text-[var(--tier-muted)]'
                    "
                  >
                    {{ t('rate.kxpReviewBonus') }}
                  </span>
                </div>
                <span
                  class="tabular-nums"
                  :class="reviewLength >= 40 ? 'text-[var(--tier-bar)]' : 'text-[var(--tier-muted)]'"
                >
                  {{
                    reviewLength >= 40
                      ? t('rate.kxpReviewUnlocked')
                      : t('rate.kxpReviewCharsLeft', { current: reviewLength })
                  }}
                </span>
              </div>
              <div class="mt-2 h-2 w-full overflow-hidden rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)]">
                <div
                  class="h-full rounded-full transition-all duration-200"
                  :style="{
                    width: `${Math.min(100, Math.round((reviewLength / 40) * 100))}%`,
                    backgroundColor: reviewLength >= 40 ? 'var(--tier-accent)' : 'var(--tier-bar)',
                  }"
                />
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
                @keydown="onReviewKeydown"
              />
              <div
                v-if="reviewTab === 'write'"
                class="mt-1.5 flex flex-wrap items-center justify-between gap-2 font-mono text-[10px] font-bold text-[var(--tier-muted)]"
              >
                <span>{{ t('rate.hotkeyHint') }}</span>
                <span v-if="draftSavedAt" class="flex items-center gap-2 text-[var(--tier-ink)]">
                  <span>{{ t('rate.draftSaved') }}</span>
                  <button
                    type="button"
                    class="cursor-pointer underline hover:text-[var(--kr-crimson)]"
                    @click="clearRatingDraft"
                  >
                    {{ t('rate.resetBtn') }}
                  </button>
                </span>
              </div>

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

            <div class="mt-5 flex flex-wrap items-center gap-3">
              <MagneticWrap :strength="0.2" :max-offset="6" class="min-w-0 flex-1">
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
                        : editingRatingId
                          ? t('rate.saveEditedRating', { rank: previewRankMeta.label, score: formatScore(previewScore) })
                          : t('rate.submitTierRating', { rank: previewRankMeta.label, score: formatScore(previewScore) })
                    }}
                  </span>
                </button>
              </MagneticWrap>

              <button
                v-if="editingRatingId"
                type="button"
                :disabled="submittingRating"
                class="btn-street bg-[var(--kr-surface)] px-5 py-4 text-sm text-[var(--tier-ink)] hover:bg-[var(--kr-surface-soft)]"
                @click="cancelEditRating"
              >
                {{ t('rate.cancelEditBtn') }}
              </button>
            </div>
          </SpotlightCard>
        </div>

        <!-- RIGHT (5 cols, STICKY): Live Morphing Collectible Preview + Community Breakdown -->
        <aside class="min-w-0 space-y-6 lg:sticky lg:top-24 lg:col-span-5">
          <!-- LIVE MORPHING 3D MEDAL PREVIEW (Visible while actively rating!) -->
          <TiltHoloCard
            v-if="authStore.isAuth.value && (!alreadyRated?.already_rated || editingRatingId)"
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
                    <div class="min-w-0">
                      <span
                        class="font-mono text-[10px] font-bold uppercase tracking-widest"
                        :class="
                          previewRankMeta.isDarkCard
                            ? 'text-[#A4FBF4]'
                            : previewIsDark
                              ? 'text-[var(--tier-accent)]'
                              : 'text-[#33457A]'
                        "
                      >
                        {{ t('rate.livePreviewBadge') }}
                      </span>

                      <div class="mt-1 flex items-baseline gap-1.5">
                        <span
                          class="font-mono text-4xl font-bold tracking-tight tabular-nums"
                          :class="previewIsDark ? 'text-[#F5F8FF]' : 'text-[#0B1536]'"
                        >
                          <CountUpScore
                            :value="previewScore"
                            :decimals="2"
                            :duration="280"
                          />
                        </span>
                        <span
                          class="font-mono text-xs font-bold"
                          :class="previewIsDark ? 'text-white/65' : 'text-[#33457A]'"
                        >
                          {{ t('common.outOf25') }}
                        </span>
                      </div>

                      <span
                        class="mt-2 inline-block max-w-full truncate rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-0.5 font-mono text-[11px] font-bold uppercase tracking-widest shadow-[2px_2px_0px_var(--kr-shadow)]"
                        :style="{ backgroundColor: previewRankMeta.bg, color: previewRankMeta.text }"
                      >
                        {{ previewRankMeta.label }} · {{ previewRankMeta.edition }}
                      </span>
                      <span
                        v-if="previewBreakdown.penalty > 0"
                        class="mt-1.5 inline-block max-w-full truncate rounded-full border border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--kr-crimson-ink)]"
                      >
                        {{ t('rate.penaltyActive', { penalty: previewBreakdown.penalty.toFixed(2) }) }}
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
                    :class="previewIsDark ? 'border-white/20' : 'border-dashed border-[#0B1536]/25'"
                  >
                    <div class="flex items-center justify-between font-mono text-[10px] font-bold uppercase">
                      <span :class="previewIsDark ? 'text-white/75' : 'text-[#33457A]'">
                        {{ nextTierHint }}
                      </span>
                      <span
                        :class="
                          previewRankMeta.isDarkCard
                            ? 'text-[#A4FBF4]'
                            : previewIsDark
                              ? 'text-[var(--tier-accent)]'
                              : 'text-[#0B1536]'
                        "
                      >
                        {{ previewPercent }}%
                      </span>
                    </div>
                    <div
                      class="mt-1.5 h-2.5 w-full overflow-hidden rounded-full border border-[var(--kr-outline)]"
                      :class="previewIsDark ? 'bg-white/10' : 'bg-[#FFFFFF]/90'"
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
            :category="itemCategory"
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
                  <router-link
                    v-if="r.user?.username"
                    :to="`/u/${safePathSegment(r.user.username)}`"
                    class="flex h-10 w-10 shrink-0 items-center justify-center overflow-hidden rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-surface)] font-mono text-sm font-bold uppercase text-[var(--tier-ink)]"
                    :style="reviewAvatarFrameStyle(r.user?.avatar_frame)"
                  >
                    <img
                      v-if="r.user?.avatar_url && !failedReviewAvatars[r.id]"
                      :src="resolveMediaUrl(r.user.avatar_url)"
                      :alt="r.user.username"
                      loading="lazy"
                      class="h-full w-full rounded-full object-cover"
                      @error="failedReviewAvatars[r.id] = true"
                    />
                    <span v-else>{{ (r.user?.username || '?').slice(0, 2) }}</span>
                  </router-link>
                  <div
                    v-else
                    class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-surface)] font-mono text-sm font-bold uppercase text-[var(--tier-ink)]"
                  >
                    {{ (r.user?.username || '?').slice(0, 2) }}
                  </div>
                  <div class="min-w-0">
                    <router-link
                      v-if="r.user?.username"
                      :to="`/u/${safePathSegment(r.user.username)}`"
                      class="block truncate font-display text-base font-extrabold text-[var(--tier-ink)] hover:underline"
                    >
                      {{ r.user.username }}
                    </router-link>
                    <p v-else class="truncate font-display text-base font-extrabold text-[var(--tier-ink)]">
                      {{ t('common.anonymous') }}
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
                {{ cfg.label }}:
                {{
                  r[cfg.key] !== null && r[cfg.key] !== undefined && Number(r[cfg.key]) > 0
                    ? `${r[cfg.key]}/${cfg.max}`
                    : t('rate.naShort')
                }}
              </span>
            </div>

            <!-- Social Reactions, Comments & Share Bar -->
            <div class="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-dashed border-[var(--kr-outline)]/20 pt-2.5">
              <div class="flex flex-wrap items-center gap-1.5">
                <button
                  type="button"
                  class="inline-flex cursor-pointer items-center gap-1 rounded-full border border-[var(--kr-outline)]/45 px-2.5 py-1 font-mono text-[11px] font-bold transition-colors"
                  :class="
                    r.user_reaction === 1
                      ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                      : 'bg-[var(--tier-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                  "
                  @click="reactToReview(r, r.user_reaction === 1 ? 0 : 1)"
                >
                  <span>👍</span>
                  <span>{{ r.likes_count || 0 }}</span>
                </button>
                <button
                  type="button"
                  class="inline-flex cursor-pointer items-center gap-1 rounded-full border border-[var(--kr-outline)]/45 px-2.5 py-1 font-mono text-[11px] font-bold transition-colors"
                  :class="
                    r.user_reaction === -1
                      ? 'bg-[var(--kr-crimson)] text-white'
                      : 'bg-[var(--tier-surface)] text-[var(--tier-ink)] hover:bg-[var(--kr-danger-bg)]'
                  "
                  @click="reactToReview(r, r.user_reaction === -1 ? 0 : -1)"
                >
                  <span>👎</span>
                  <span>{{ r.dislikes_count || 0 }}</span>
                </button>
                <router-link
                  :to="`/share/rating/${safePathSegment(r.id)}`"
                  class="inline-flex items-center gap-1 rounded-full border border-[var(--kr-outline)]/45 bg-[var(--tier-surface)] px-2.5 py-1 font-mono text-[11px] font-bold text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
                >
                  <span>💬 {{ r.comments_count || 0 }}</span>
                </router-link>
              </div>
              <div class="flex items-center gap-1.5">
                <button
                  type="button"
                  class="cursor-pointer rounded-full border border-[var(--kr-outline)]/40 bg-[var(--tier-surface)] px-2.5 py-1 font-mono text-[10px] font-bold text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
                  @click="copyRatingShareLink(r.id)"
                >
                  {{ t('rate.shareBtn') }}
                </button>
                <button
                  v-if="authStore.isAuth.value"
                  type="button"
                  class="cursor-pointer rounded-full border border-[var(--kr-outline)]/40 bg-[var(--tier-surface)] px-2.5 py-1 font-mono text-[10px] font-bold text-[var(--kr-crimson)] hover:bg-[var(--kr-danger-bg)]"
                  @click="openReport('rating', r.id, t('rate.reportReviewTarget', { user: r.user?.username || t('common.anonymous') }))"
                >
                  {{ t('rate.reportBtn') }}
                </button>
              </div>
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
      :category="itemCategory"
      :item-title="item?.title || ''"
      :fallback-author="authStore.user.value?.username || t('common.anonymous')"
      @close="activeReview = null"
    />

    <AddToCollectionModal
      v-if="item"
      :open="collectionModalOpen"
      :item-id="item.id"
      @close="collectionModalOpen = false"
    />

    <ReportModal
      :open="reportState.open"
      :target-type="reportState.targetType"
      :target-id="reportState.targetId"
      :target-label="reportState.targetLabel"
      @close="reportState.open = false"
    />

    <EditEntityModal
      v-if="item"
      :open="editModalOpen"
      entity-type="item"
      :entity="item"
      :is-direct-edit="isDirectEdit"
      @close="editModalOpen = false"
      @updated="onItemUpdated"
    />

    <EditEntityModal
      v-if="editingChildEntity"
      :open="childEditModalOpen"
      entity-type="item"
      :entity="editingChildEntity"
      :is-direct-edit="isDirectEdit"
      @close="childEditModalOpen = false"
      @updated="onChildUpdated"
    />

    <!-- Criterion Details Guide Modal -->
    <Teleport to="body">
      <Transition name="page-fade">
        <div
          v-if="activeHelpCriterion"
          class="fixed inset-0 z-[95] flex items-center justify-center p-4 sm:p-6 overscroll-contain"
          role="dialog"
          aria-modal="true"
          :aria-label="t('criteria.modalAria', { label: activeHelpCriterion.label })"
          @click.self="closeCriterionHelp"
        >
          <div
            class="pointer-events-none fixed inset-0 bg-[#040818]/75 backdrop-blur-sm"
            aria-hidden="true"
          />

          <div class="relative z-10 flex max-h-[90vh] w-full max-w-2xl flex-col overflow-hidden rounded-[28px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] shadow-[8px_8px_0px_var(--kr-shadow)]">
            <div class="bg-halftone pointer-events-none absolute inset-0 opacity-35" aria-hidden="true" />
            <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
            <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />

            <!-- Modal Header -->
            <div class="relative z-10 flex items-start justify-between gap-4 border-b-2 border-[var(--kr-outline)] px-6 py-5 sm:px-7">
              <div class="min-w-0 flex-1">
                <div class="flex flex-wrap items-center gap-2">
                  <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-contrast-ink)]">
                    {{ activeHelpCriterion.formulaNote }}
                  </span>
                  <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-2.5 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-muted)]">
                    {{ t('criteria.modalBadge', { current: helpCriterionIdx + 1, total: criteriaList.length }) }}
                  </span>
                </div>
                <h2 class="mt-3 font-display text-2xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-3xl">
                  {{ activeHelpCriterion.label }}
                </h2>
                <p class="mt-1 text-sm font-bold text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                  {{ activeHelpCriterion.hint }}
                </p>
              </div>

              <button
                type="button"
                class="btn-street h-10 w-10 shrink-0 bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                :aria-label="t('criteria.closePopup')"
                @click="closeCriterionHelp"
              >
                <X class="h-5 w-5" />
              </button>
            </div>

            <!-- Modal Body -->
            <div class="relative z-10 flex-1 space-y-5 overflow-y-auto px-6 py-5 sm:px-7">
              <div class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-4">
                <p class="text-sm font-medium leading-relaxed text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ activeHelpCriterion.details }}
                </p>
              </div>

              <div>
                <p class="mb-2.5 font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                  {{ t('criteria.scaleHeading') }}
                </p>
                <div class="space-y-2">
                  <div
                    v-for="row in activeHelpCriterion.scale"
                    :key="row.range"
                    class="flex items-start gap-3 rounded-[20px] border-2 px-3.5 py-2.5 transition-colors"
                    :class="
                      isCurrentHelpScaleMatch(activeHelpCriterion.key, row.range)
                        ? 'border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                        : 'border-[var(--kr-outline)]/30 bg-[var(--kr-surface)]'
                    "
                  >
                    <span
                      class="mt-0.5 inline-flex min-w-[3rem] shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-xs font-extrabold"
                      :class="
                        isCurrentHelpScaleMatch(activeHelpCriterion.key, row.range)
                          ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                          : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)]'
                      "
                    >
                      {{ row.range }}
                    </span>
                    <div class="min-w-0 flex-1">
                      <div class="flex flex-wrap items-center gap-2">
                        <span class="font-display text-sm font-extrabold text-[var(--tier-ink)]">
                          {{ row.title }}
                        </span>
                        <span
                          v-if="isCurrentHelpScaleMatch(activeHelpCriterion.key, row.range)"
                          class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-2 py-0.5 font-mono text-[9px] font-bold uppercase text-[var(--tier-contrast-ink)]"
                        >
                          {{ t('criteria.currentScoreTag') }}
                        </span>
                      </div>
                      <p class="mt-0.5 text-xs font-medium leading-snug text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                        {{ row.desc }}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- Modal Footer: Prev / Next Criterion -->
            <div class="relative z-10 flex items-center justify-between gap-3 border-t-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-6 py-4 sm:px-7">
              <button
                type="button"
                class="btn-street bg-[var(--kr-surface)] px-4 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                @click="stepCriterionHelp(-1)"
              >
                <ArrowLeft class="h-3.5 w-3.5 shrink-0" />
                <span>{{ t('criteria.prevCriterion') }}</span>
              </button>

              <div class="hidden items-center gap-1.5 sm:flex" aria-hidden="true">
                <button
                  v-for="(cfg, idx) in criteriaList"
                  :key="cfg.key"
                  type="button"
                  class="h-2.5 cursor-pointer rounded-full border border-[var(--kr-outline)] transition-all"
                  :class="idx === helpCriterionIdx ? 'w-7 bg-[var(--tier-accent)]' : 'w-2.5 bg-[var(--kr-surface)]'"
                  :aria-label="cfg.label"
                  @click="helpCriterionIdx = idx"
                />
              </div>

              <button
                type="button"
                class="btn-street bg-[var(--tier-accent)] px-4 py-2 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                @click="stepCriterionHelp(1)"
              >
                <span>{{ t('criteria.nextCriterion') }}</span>
                <ArrowRight class="h-3.5 w-3.5 shrink-0" />
              </button>
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>
  </section>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, reactive, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import {
  ArrowLeft,
  ArrowRight,
  Heart,
  HelpCircle,
  Layers,
  ListMusic,
  Maximize2,
  MessageSquare,
  Pencil,
  Plus,
  RotateCcw,
  Search,
  Sparkles,
  Trash2,
  User,
  X,
} from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { applyTierTheme, colorStore, resetColors } from '@/store/colorStore';
import { themeStore } from '@/store/themeStore';
import { toast } from '@/store/toastStore';
import { formatDate, localeStore, t, tp, translateSeededName } from '@/i18n';
import {
  calculateRatingBreakdown,
  CATEGORY_CRITERIA_HINTS,
  formatScore,
  getCategoryCriteriaHints,
  getCriteriaConfigForCategory,
  getRankMeta,
  getRankTiers,
  resolveCategoryHintGroup,
} from '@/utils/ranking';
import { SEASON_ASSETS } from '@/data/seasonAssets';
import { getAvatarFrameMeta } from '@/data/profileAssets';
import SeasonSticker from '@/components/seasons/SeasonSticker.vue';
import {
  isExpandableReview,
  markdownToPreviewText,
  renderMarkdown,
} from '@/utils/markdown';
import Chart from '@/components/Chart.vue';
import AddToCollectionModal from '@/components/AddToCollectionModal.vue';
import EditEntityModal from '@/components/EditEntityModal.vue';
import ReportModal from '@/components/ReportModal.vue';
import ReviewModal from '@/components/ReviewModal.vue';
import StreetSelect from '@/components/StreetSelect.vue';
import { handleMarkdownKeydown, isEditableElement } from '@/composables/useHotkeys';
import { usePerformanceTier } from '@/composables/usePerformanceTier';
import { useScrollLock } from '@/composables/useScrollLock';
import { safePathSegment } from '@/utils/urlSafety';
import CountUpScore from '@/components/fx/CountUpScore.vue';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ScrambleText from '@/components/fx/ScrambleText.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';
import ShaderTierBackdrop from '@/components/fx/ShaderTierBackdrop.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';
import TiltHoloCard from '@/components/fx/TiltHoloCard.vue';

const { perfState } = usePerformanceTier();
const TIER_ORDER = { dirt: 1, bronze: 2, silver: 3, gold: 4, platinum: 5, diamond: 6 };

const reviewSortOptions = computed(() => [
  { value: 'newest', label: t('rate.sortNewest') },
  { value: 'oldest', label: t('rate.sortOldest') },
  { value: 'highest', label: t('rate.sortHighest') },
  { value: 'lowest', label: t('rate.sortLowest') },
]);

const route = useRoute();
const router = useRouter();

const itemId = computed(() => String(route.params.item_id ?? '').trim());
const loading = ref(true);
const errorMsg = ref('');
const item = ref(null);
const ratings = ref([]);
const alreadyRated = ref({ already_rated: false, rating: null });
const coverFailed = ref(false);
const coverLoaded = ref(false);
const coverCandidateIdx = ref(0);
const coverRetryCount = ref(0);
const failedReviewAvatars = reactive({});
function reviewAvatarFrameStyle(frameId) {
  if (!frameId || frameId === 'none') return undefined;
  const meta = getAvatarFrameMeta(frameId);
  if (!meta?.ringStyle) return undefined;
  const bg = meta.ringStyle.replace(/^background:\s*/i, '').replace(/;$/, '');
  return { background: bg, padding: '2px' };
}
const favLoading = ref(false);
const submittingRating = ref(false);
const deletingRating = ref(false);
const submitError = ref('');
const editingRatingId = ref('');

const addChildOpen = ref(false);
const newChildTitle = ref('');
const newChildDesc = ref('');
const newChildError = ref('');
const addingChild = ref(false);

const ratingConsoleRef = ref(null);
const reviewTextareaRef = ref(null);
const heroStageRef = ref(null);
const previewCardRef = ref(null);
const submitBtnRef = ref(null);
const reviewTab = ref('write');
const activeReview = ref(null);
const collectionModalOpen = ref(false);
const editModalOpen = ref(false);
const childEditModalOpen = ref(false);
const editingChildEntity = ref(null);
const loadingChildEditId = ref('');
const isDirectEdit = computed(() => authStore.isAdminOrMod.value);
const canEditItem = computed(
  () =>
    authStore.isAuthenticated.value &&
    Boolean(item.value) &&
    (isDirectEdit.value ||
      (Boolean(item.value?.created_by) && item.value.created_by === authStore.user.value?.id))
);
function canEditChild(child) {
  if (!authStore.isAuthenticated.value || !item.value || !child?.id) return false;
  if (isDirectEdit.value) return true;
  const uid = authStore.user.value?.id;
  if (!uid) return false;
  return (
    (Boolean(child.created_by) && child.created_by === uid) ||
    (Boolean(item.value?.created_by) && item.value.created_by === uid)
  );
}
async function openChildEditModal(child) {
  if (!child?.id || loadingChildEditId.value) return;
  loadingChildEditId.value = child.id;
  try {
    const { data } = await api.get(`/items/${safePathSegment(child.id)}`);
    editingChildEntity.value = {
      ...data,
      parent_id: data?.parent_id || item.value?.id,
    };
  } catch {
    editingChildEntity.value = {
      ...child,
      parent_id: item.value?.id,
    };
  } finally {
    loadingChildEditId.value = '';
  }
  childEditModalOpen.value = true;
}
async function onChildUpdated() {
  childEditModalOpen.value = false;
  await loadAll();
}
function onItemUpdated(updatedItem) {
  if (!updatedItem) return;
  const prevPhotoId = item.value?.photo?.id || '';
  const nextPhotoId = updatedItem?.photo?.id || '';
  const prevUrl = item.value?.photo?.url || '';
  const nextUrl = updatedItem?.photo?.url || '';
  const prevThumb = item.value?.photo?.thumbnail_url || '';
  const nextThumb = updatedItem?.photo?.thumbnail_url || '';
  const photoChanged = prevPhotoId !== nextPhotoId || prevUrl !== nextUrl || prevThumb !== nextThumb;
  item.value = updatedItem;
  coverFailed.value = false;
  coverCandidateIdx.value = 0;
  coverRetryCount.value = 0;
  if (photoChanged) {
    coverLoaded.value = false;
  }
}
const reportState = reactive({ open: false, targetType: 'item', targetId: '', targetLabel: '' });
const draftSavedAt = ref(0);
const activeCriterionIndex = ref(0);
const helpCriterionIdx = ref(null);
useScrollLock(() => helpCriterionIdx.value !== null);
const ALL_CRITERIA_KEYS = ['quality', 'emotion', 'idea', 'structure', 'meaning', 're_experience', 'impression'];
const manualHintGroup = ref('');

const itemCategory = computed(() => item.value?.subcategory?.category || null);
const itemMetaTemplate = computed(() => itemCategory.value?.meta_template || 'none');
const itemSubgenres = computed(() =>
  Array.isArray(item.value?.subgenres) ? item.value.subgenres : []
);
function subgenreSearchRoute(sg) {
  const catId = sg?.category_id || item.value?.category_id || itemCategory.value?.id || '';
  const qObj = { subcategory_id: sg.id };
  if (catId) qObj.category_id = catId;
  return { path: '/search', query: qObj };
}

const containerBlockBadge = computed(() => {
  const tpl = itemMetaTemplate.value;
  if (tpl === 'music') return t('rate.children.badgeMusic');
  if (tpl === 'film' || tpl === 'anime') return t('rate.children.badgeFilm');
  return t('rate.children.badgeDefault');
});

const sortedChildren = computed(() => {
  const raw = Array.isArray(item.value?.children) ? item.value.children : [];
  return [...raw].sort((a, b) => Number(a.position ?? 0) - Number(b.position ?? 0));
});

const containerPartsCountLabel = computed(() => {
  const count = Number(item.value?.children_count ?? sortedChildren.value.length ?? 0);
  const key = itemMetaTemplate.value === 'music' ? 'catalog.tracksCount' : 'catalog.partsCount';
  return tp(key, count);
});

const addChildButtonLabel = computed(() =>
  itemMetaTemplate.value === 'music'
    ? t('rate.children.addBtnMusic')
    : t('rate.children.addBtnDefault')
);

const addChildPlaceholder = computed(() =>
  itemMetaTemplate.value === 'music'
    ? t('rate.children.addPlaceholderMusic')
    : t('rate.children.addPlaceholderDefault')
);

function childRateRoute(child) {
  const catId = child?.category_id || resolvedCatId.value || 'archive';
  const subId = child?.subcategory_id || resolvedSubId.value || 'general';
  return `/categories/${safePathSegment(catId)}/${safePathSegment(subId)}/${safePathSegment(child.id)}/rate`;
}

function cancelNewChild() {
  addChildOpen.value = false;
  newChildTitle.value = '';
  newChildDesc.value = '';
  newChildError.value = '';
}

async function submitNewChild() {
  newChildError.value = '';
  const trimmed = newChildTitle.value.trim();
  if (!trimmed) {
    newChildError.value = t('rate.children.titleRequiredError');
    return;
  }
  if (!item.value?.id || addingChild.value) return;

  addingChild.value = true;
  try {
    const nextPos =
      sortedChildren.value.reduce((max, c) => Math.max(max, Number(c.position || 0)), 0) + 1;
    const payload = { title: trimmed, position: nextPos };
    const trimmedDesc = newChildDesc.value.trim();
    if (trimmedDesc) {
      payload.description = trimmedDesc;
    }
    const { data } = await api.post(`/items/${safePathSegment(item.value.id)}/children`, payload);
    if (!Array.isArray(item.value.children)) {
      item.value.children = [];
    }
    item.value.children.push(data);
    item.value.children_count = Number(item.value.children_count ?? item.value.children.length - 1) + 1;
    toast.success(t('rate.children.addedToast'));
    cancelNewChild();
  } catch (err) {
    newChildError.value = extractApiError(err, t('rate.children.addError'));
  } finally {
    addingChild.value = false;
  }
}

const categoryHintGroups = computed(() =>
  Object.values(CATEGORY_CRITERIA_HINTS).map((g) => ({
    id: g.id,
    label: localeStore.isRu.value ? g.labelRu : g.labelEn,
  }))
);

const activeHintGroup = computed(() => {
  if (manualHintGroup.value) return manualHintGroup.value;
  return resolveCategoryHintGroup(
    item.value?.subcategory?.category?.name || item.value?.category_name || '',
    item.value?.subcategory?.name || item.value?.subcategory_name || ''
  );
});

const activeCategoryHints = computed(() =>
  getCategoryCriteriaHints(activeHintGroup.value)
);

const itemSeasonBadges = computed(() => {
  const raw = item.value?.season_badges;
  if (!Array.isArray(raw)) return [];
  return raw.slice(0, 4).map((entry) => {
    if (typeof entry === 'string') {
      const upper = entry.toUpperCase();
      const matched = SEASON_ASSETS.find(
        (s) => upper.includes(s.stamp) || upper.includes(s.code)
      );
      return {
        seasonCode: matched ? matched.code : 'WINTER_2027',
        rank: '',
        label: entry,
      };
    }
    return {
      seasonCode: entry?.season_code || entry?.code || 'WINTER_2027',
      rank: entry?.rank || '',
      label: entry?.label || '',
    };
  });
});

const activeHelpCriterion = computed(() => {
  if (helpCriterionIdx.value === null) return null;
  return criteriaList.value[helpCriterionIdx.value] || null;
});

function openCriterionHelp(key) {
  const idx = criteriaList.value.findIndex((c) => c.key === key);
  helpCriterionIdx.value = idx >= 0 ? idx : 0;
}

function closeCriterionHelp() {
  helpCriterionIdx.value = null;
}

function stepCriterionHelp(delta) {
  const len = criteriaList.value.length;
  if (!len || helpCriterionIdx.value === null) return;
  helpCriterionIdx.value = (helpCriterionIdx.value + delta + len) % len;
}

function isCurrentHelpScaleMatch(key, rangeStr) {
  if (form[key] === null || form[key] === undefined) return false;
  const currentVal = Number(form[key]);
  if (!Number.isFinite(currentVal) || currentVal <= 0) return false;
  const parts = String(rangeStr || '').split(/[–-]/).map((s) => Number(s.trim()));
  if (parts.length === 2 && Number.isFinite(parts[0]) && Number.isFinite(parts[1])) {
    return currentVal >= parts[0] && currentVal <= parts[1];
  }
  return currentVal === parts[0];
}

function openReport(targetType, targetId, targetLabel = '') {
  reportState.targetType = targetType;
  reportState.targetId = targetId;
  reportState.targetLabel = targetLabel;
  reportState.open = true;
}

function getDraftKey() {
  return `kockers_draft_rating_${itemId.value}`;
}

function resetFormDefaults() {
  form.idea = 3;
  form.quality = 3;
  form.emotion = 3;
  form.structure = 3;
  form.meaning = 3;
  form.re_experience = 3;
  form.impression = 6;
  form.description = '';
}

function ensureMinOneActiveCriterion() {
  const list = criteriaList.value;
  if (!list.length) return;
  const hasAny = list.some((cfg) => !isCriterionSkipped(cfg.key));
  if (!hasAny) {
    const first = list[0];
    form[first.key] = first.key === 'impression' ? 6 : 3;
  }
}

function restoreRatingDraft() {
  try {
    const raw = localStorage.getItem(getDraftKey());
    if (!raw) return;
    const parsed = JSON.parse(raw);
    for (const k of ALL_CRITERIA_KEYS) {
      if (parsed[k] === null || (typeof parsed[k] === 'number' && parsed[k] > 0)) {
        form[k] = parsed[k];
      }
    }
    if (typeof parsed.description === 'string') form.description = parsed.description;
    ensureMinOneActiveCriterion();
    draftSavedAt.value = parsed.savedAt || Date.now();
  } catch {
    // Ignore malformed draft
  }
}

function clearRatingDraft() {
  try {
    localStorage.removeItem(getDraftKey());
  } catch {
    // Ignore storage error
  }
  draftSavedAt.value = 0;
  form.description = '';
}

function onReviewKeydown(event) {
  const descProxy = {
    get value() {
      return form.description;
    },
    set value(v) {
      form.description = v;
    },
  };
  handleMarkdownKeydown(event, reviewTextareaRef.value, descProxy, () => {
    reviewTab.value = reviewTab.value === 'write' ? 'preview' : 'write';
  });
}

function onRateHotkeys(event) {
  if (helpCriterionIdx.value !== null) {
    if (event.key === 'Escape') {
      event.preventDefault();
      closeCriterionHelp();
    } else if (event.key === 'ArrowLeft') {
      event.preventDefault();
      stepCriterionHelp(-1);
    } else if (event.key === 'ArrowRight') {
      event.preventDefault();
      stepCriterionHelp(1);
    }
    return;
  }
  if (!authStore.isAuth.value || (alreadyRated.value?.already_rated && !editingRatingId.value)) return;
  if (isEditableElement(event.target) || event.ctrlKey || event.metaKey || event.altKey) return;
  const activeKeys = criteriaList.value.map((c) => c.key);
  if (!activeKeys.length) return;
  const key = event.key;
  const safeIdx = activeCriterionIndex.value % activeKeys.length;
  const criterion = activeKeys[safeIdx];
  const maxVal = criterion === 'impression' ? 10 : 5;

  if (key === 'ArrowDown') {
    activeCriterionIndex.value = (safeIdx + 1) % activeKeys.length;
  } else if (key === 'ArrowUp') {
    activeCriterionIndex.value = (safeIdx - 1 + activeKeys.length) % activeKeys.length;
  } else if (key === 'ArrowRight') {
    const curr = form[criterion];
    form[criterion] = curr === null || curr === undefined ? (criterion === 'impression' ? 6 : 3) : Math.min(maxVal, Number(curr) + 1);
  } else if (key === 'ArrowLeft') {
    const curr = form[criterion];
    form[criterion] = curr === null || curr === undefined ? (criterion === 'impression' ? 6 : 3) : Math.max(1, Number(curr) - 1);
  } else if (/^[1-9]$/.test(key)) {
    const n = Number(key);
    if (n <= maxVal) form[criterion] = n;
  } else if (key === '0' && criterion === 'impression') {
    form.impression = 10;
  }
}

async function reactToReview(r, value) {
  if (!authStore.isAuth.value) {
    toast.info(t('toast.authRequired'));
    return;
  }
  try {
    const { data } = await api.post(`/ratings/${safePathSegment(r.id)}/react`, { value });
    r.likes_count = data.likes_count;
    r.dislikes_count = data.dislikes_count;
    r.user_reaction = data.user_reaction;
  } catch (err) {
    toast.error(extractApiError(err, t('toast.reactionFailed')));
  }
}

async function copyRatingShareLink(ratingId) {
  const url = `${window.location.origin}/share/rating/${safePathSegment(ratingId)}`;
  try {
    await navigator.clipboard.writeText(url);
    toast.success(t('toast.ratingShareCopied'));
  } catch {
    toast.info(url);
  }
}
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

const criteriaList = computed(() => getCriteriaConfigForCategory(itemCategory.value));
const coreCriteria = computed(() => criteriaList.value.filter((c) => c.key !== 'impression'));
const impressionCriteria = computed(() => criteriaList.value.find((c) => c.key === 'impression') || null);
const showCategoryGuideStrip = computed(
  () => (itemCategory.value?.rubric_preset || 'universal') === 'universal'
);

function criterionHintFor(cfg) {
  if (manualHintGroup.value) {
    return activeCategoryHints.value.criteria[cfg.key] || cfg.hint;
  }
  const preset = itemCategory.value?.rubric_preset || 'universal';
  if (preset === 'universal' && ['food', 'gear', 'places'].includes(activeHintGroup.value)) {
    return activeCategoryHints.value.criteria[cfg.key] || cfg.hint;
  }
  return cfg.hint;
}

function isCriterionSkipped(key) {
  const val = form[key];
  return val === null || val === undefined || Number(val) <= 0;
}

const activeScoreCount = computed(
  () => criteriaList.value.filter((cfg) => !isCriterionSkipped(cfg.key)).length
);

function isLastActiveCriterion(key) {
  return !isCriterionSkipped(key) && activeScoreCount.value <= 1;
}

function toggleSkipCriterion(key) {
  if (isCriterionSkipped(key)) {
    form[key] = key === 'impression' ? 6 : 3;
    return;
  }
  if (activeScoreCount.value <= 1) {
    toast.info(t('rate.minOneCriterionRequired'));
    return;
  }
  form[key] = null;
}

const activeScoresPayload = computed(() => {
  const activeKeys = new Set(criteriaList.value.map((c) => c.key));
  const out = {};
  for (const k of ALL_CRITERIA_KEYS) {
    const raw = form[k];
    out[k] =
      activeKeys.has(k) && raw !== null && raw !== undefined && Number(raw) > 0
        ? Number(raw)
        : null;
  }
  return out;
});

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

const coverCandidates = computed(() => {
  const list = [
    resolveMediaUrl(item.value?.photo?.url || ''),
    resolveMediaUrl(item.value?.photo?.thumbnail_url || ''),
  ].filter(Boolean);
  return [...new Set(list)];
});

const coverUrl = computed(() => {
  const base = coverCandidates.value[coverCandidateIdx.value] || '';
  if (!base) return '';
  if (coverRetryCount.value > 0) {
    const sep = base.includes('?') ? '&' : '?';
    return `${base}${sep}_r=${coverRetryCount.value}`;
  }
  return base;
});

function onCoverError() {
  if (coverCandidateIdx.value + 1 < coverCandidates.value.length) {
    coverCandidateIdx.value += 1;
    coverLoaded.value = false;
    return;
  }
  if (coverRetryCount.value < 1) {
    coverCandidateIdx.value = 0;
    coverRetryCount.value += 1;
    coverLoaded.value = false;
    return;
  }
  coverFailed.value = true;
}

const resolvedCatId = computed(
  () =>
    item.value?.subcategory?.category_id ||
    item.value?.subcategory?.category?.id ||
    (route.params.category_id !== 'archive' ? String(route.params.category_id ?? '').trim() : '')
);

const resolvedSubId = computed(
  () =>
    item.value?.subcategory_id ||
    item.value?.subcategory?.id ||
    (route.params.subcategory_id !== 'general' ? String(route.params.subcategory_id ?? '').trim() : '')
);

const hasRatings = computed(
  () =>
    item.value?.avg_result !== null &&
    item.value?.avg_result !== undefined &&
    (Number(item.value?.ratings_count || 0) > 0 ||
      (item.value?.item_kind === 'container' &&
        Number(item.value?.children_rated_count || 0) > 0))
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

const previewBreakdown = computed(() => calculateRatingBreakdown(activeScoresPayload.value));
const previewScore = computed(() => previewBreakdown.value.total);

function criterionPenaltyDisplay(key) {
  const found = previewBreakdown.value.penalties?.find((p) => p.key === key);
  if (found) return found.penalty.toFixed(2);
  const val = form[key];
  if (val === null || val === undefined || val >= 2) return '0.00';
  const cfg = criteriaList.value.find((c) => c.key === key);
  const weight = cfg ? cfg.weight : 1;
  return ((2 - val) * 2 * weight * (previewBreakdown.value.scale || 1)).toFixed(2);
}
const previewRankMeta = computed(() => getRankMeta(previewScore.value));
const previewIsDark = computed(
  () => themeStore.isDark.value || Boolean(previewRankMeta.value.isDarkCard)
);
const reviewLength = computed(() => (form.description || '').trim().length);

const previewPercent = computed(() => {
  const pct = ((previewScore.value - 1.0) / (25.0 - 1.0)) * 100;
  return Math.max(2, Math.min(100, Math.round(pct)));
});

const nextTierHint = computed(() => {
  const s = previewScore.value;
  if (s >= 23.0) return t('rate.topTierUnlocked', { rank: getRankMeta('diamond').label });
  if (s >= 19.5) return t('rate.ptsToNextTier', { pts: (23.0 - s).toFixed(2), rank: getRankMeta('diamond').label });
  if (s >= 15.5) return t('rate.ptsToNextTier', { pts: (19.5 - s).toFixed(2), rank: getRankMeta('platinum').label });
  if (s >= 11.0) return t('rate.ptsToNextTier', { pts: (15.5 - s).toFixed(2), rank: getRankMeta('gold').label });
  if (s >= 6.0) return t('rate.ptsToNextTier', { pts: (11.0 - s).toFixed(2), rank: getRankMeta('silver').label });
  return t('rate.ptsToNextTier', { pts: (6.0 - s).toFixed(2), rank: getRankMeta('bronze').label });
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
  const activeKeys = new Set(criteriaList.value.map((c) => c.key));
  for (const k of ALL_CRITERIA_KEYS) {
    if (activeKeys.has(k) && values[k] !== undefined) {
      form[k] = values[k];
    } else {
      form[k] = null;
    }
  }
}

function startEditRating() {
  const existing = alreadyRated.value?.rating;
  if (!existing) return;
  const activeKeys = new Set(criteriaList.value.map((c) => c.key));
  for (const k of ALL_CRITERIA_KEYS) {
    if (!activeKeys.has(k)) {
      form[k] = null;
      continue;
    }
    const val = existing[k];
    form[k] = val !== null && val !== undefined && Number(val) > 0 ? Number(val) : null;
  }
  ensureMinOneActiveCriterion();
  form.description = existing.description || '';
  reviewTab.value = 'write';
  submitError.value = '';
  editingRatingId.value = existing.id;
}

function cancelEditRating() {
  editingRatingId.value = '';
  submitError.value = '';
  resetFormDefaults();
  restoreRatingDraft();
  ensureMinOneActiveCriterion();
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
    const { data } = await api.get(`/items/${safePathSegment(itemId.value)}/already-rated`);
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
  coverLoaded.value = false;
  coverCandidateIdx.value = 0;
  coverRetryCount.value = 0;

  try {
    const encodedItemId = safePathSegment(itemId.value);
    const [itemRes, ratingsRes, ratedData] = await Promise.all([
      api.get(`/items/${encodedItemId}`),
      api.get(`/items/${encodedItemId}/ratings`),
      fetchAlreadyRatedSafe(),
    ]);
    if (isUnmounted || seq !== loadSeq) return;
    item.value = itemRes.data;
    ratings.value = Array.isArray(ratingsRes.data) ? ratingsRes.data : [];
    alreadyRated.value = ratedData;
    ensureMinOneActiveCriterion();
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
    const encodedItemId = safePathSegment(itemId.value);
    const [itemRes, ratingsRes, ratedData] = await Promise.all([
      api.get(`/items/${encodedItemId}`),
      api.get(`/items/${encodedItemId}/ratings`),
      fetchAlreadyRatedSafe(),
    ]);
    if (isUnmounted || seq !== loadSeq) return;
    item.value = itemRes.data;
    ratings.value = Array.isArray(ratingsRes.data) ? ratingsRes.data : [];
    alreadyRated.value = ratedData;
    ensureMinOneActiveCriterion();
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
          color: previous ? (dark ? '#F5F8FF' : '#0B1536') : colorStore.logoColor || (dark ? '#FF5C97' : '#FF4D8D'),
          boost: true,
        },
      })
    );
  }
  item.value.is_favorite = !previous;
  favLoading.value = true;
  try {
    const { data } = await api.post(`/items/${safePathSegment(item.value.id)}/favorite`);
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
  if (activeScoreCount.value <= 0) {
    submitError.value = t('rate.minOneCriterionRequired');
    return;
  }
  submittingRating.value = true;
  const isEditing = Boolean(editingRatingId.value);
  const submittedScore = previewScore.value;
  const submittedRankLabel = previewRankMeta.value.label;
  const submittedTierBg = previewRankMeta.value.bg;
  try {
    const payload = { ...activeScoresPayload.value };
    const trimmedReview = (form.description || '').trim();
    if (isEditing) {
      payload.description = trimmedReview;
    } else if (trimmedReview) {
      payload.description = trimmedReview;
    }

    const { data } = isEditing
      ? await api.patch(`/ratings/${safePathSegment(editingRatingId.value)}`, payload)
      : await api.post(`/items/${safePathSegment(itemId.value)}/ratings`, payload);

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

    if (isEditing) {
      editingRatingId.value = '';
      toast.success(t('rate.toastRatingUpdated'));
    } else {
      const kxpSuffix = data?.kxp_earned ? ` • +${data.kxp_earned} KXP` : '';
      toast.success(
        `${t('toast.ratingSubmitted', {
          rank: submittedRankLabel,
          score: formatScore(data?.result ?? submittedScore),
        })}${kxpSuffix}`
      );
      clearRatingDraft();
    }
    resetFormDefaults();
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
    await api.delete(`/ratings/${safePathSegment(ratingId)}`);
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
  editingRatingId.value = '';
  manualHintGroup.value = '';
  cancelNewChild();
  resetColors();
  resetReviewFilters();
  resetFormDefaults();
  restoreRatingDraft();
  loadAll();
});

watch(
  () => [
    form.idea,
    form.quality,
    form.emotion,
    form.structure,
    form.meaning,
    form.re_experience,
    form.impression,
    form.description,
  ],
  () => {
    if (!authStore.isAuth.value || alreadyRated.value?.already_rated || editingRatingId.value) return;
    try {
      const now = Date.now();
      localStorage.setItem(
        getDraftKey(),
        JSON.stringify({
          idea: form.idea,
          quality: form.quality,
          emotion: form.emotion,
          structure: form.structure,
          meaning: form.meaning,
          re_experience: form.re_experience,
          impression: form.impression,
          description: form.description,
          savedAt: now,
        })
      );
      draftSavedAt.value = now;
    } catch {
      // Ignore storage quota errors
    }
  }
);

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
  if (typeof window !== 'undefined') {
    window.addEventListener('keydown', onRateHotkeys);
  }
  restoreRatingDraft();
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
  if (typeof window !== 'undefined') {
    window.removeEventListener('keydown', onRateHotkeys);
  }
  resetColors();
});
</script>
