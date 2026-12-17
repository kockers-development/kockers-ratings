<template>
  <div>
    <!-- Split Street-Poster Hero -->
    <section class="poster-hero-bg relative -mt-[88px] flex min-h-[100svh] flex-col justify-center overflow-hidden border-b-2 border-[var(--kr-outline)] pt-[88px] transition-colors duration-300">
      <ShaderStreetCanvas
        ink-color="#FFFFFF"
        accent-color="#32E05B"
        secondary-color="#FF4D8D"
        :surface-dark="true"
        :intensity="0.95"
        :speed="0.42"
        class="z-0"
      />
      <!-- Coarse Halftone & Paper Distress Overlay -->
      <div class="poster-distress" aria-hidden="true" />
      <!-- Print Fold Lines & Corner Registration Crop Marks -->
      <div
        class="poster-fold-line left-1/2 hidden -translate-x-1/2 lg:block"
        aria-hidden="true"
      />
      <div
        class="poster-fold-line-h top-1/2 -translate-y-1/2"
        aria-hidden="true"
      />
      <div class="poster-crop-mark left-4 top-4" aria-hidden="true" />
      <div class="poster-crop-mark right-4 top-4" aria-hidden="true" />
      <div class="poster-crop-mark bottom-4 left-4" aria-hidden="true" />
      <div class="poster-crop-mark bottom-4 right-4" aria-hidden="true" />

      <!-- Far-Right Vertical Street Poster Spine Typography -->
      <div
        class="pointer-events-none absolute inset-y-0 right-3 z-10 hidden select-none flex-col items-center justify-center gap-4 xl:flex 2xl:right-5"
        aria-hidden="true"
      >
        <span class="h-14 w-[1.5px] bg-white/35" />
        <span class="poster-vertical-kockers text-[2rem] 2xl:text-[2.5rem]">
          KOCKERS
        </span>
        <span class="h-14 w-[1.5px] bg-white/35" />
      </div>

      <!-- Subtle Bottom-Left Zine Stencil Stamp -->
      <div
        class="pointer-events-none absolute bottom-5 left-10 z-10 hidden max-w-[calc(100%-5rem)] text-white opacity-40 lg:block"
        aria-hidden="true"
      >
        <GraffitiArt kind="stencil-stamp" />
      </div>

      <div class="relative z-10 mx-auto grid w-full max-w-7xl items-center gap-12 px-5 pb-14 pt-8 sm:px-8 sm:pb-16 sm:pt-10 lg:grid-cols-12 lg:gap-20 lg:px-10 lg:pb-16 lg:pt-10 xl:pr-20 2xl:px-10">
        <!-- Left Hero Copy -->
        <div class="relative z-10 lg:col-span-7">
          <h1 class="relative -mt-2 flex flex-col items-start sm:-mt-4">
            <span class="sr-only">RATE</span>
            <GraffitiArt
              kind="crown"
              class="-mb-2 ml-10 h-14 w-20 -rotate-6 sm:-mb-3 sm:ml-16 sm:h-16 sm:w-24 lg:-mb-4 lg:ml-20 lg:h-[78px] lg:w-[112px]"
            />
            <GraffitiArt
              kind="rate-tag"
              color="#FF4D8D"
              class="relative z-10 -ml-1 h-36 w-auto -rotate-2 sm:h-48 lg:h-56 xl:h-60"
            />
            <KineticText
              text="ME."
              tag="span"
              mode="stamp"
              split-by="chars"
              :delay="0.1"
              :stagger="0.065"
              class="mt-2 font-display text-7xl font-extrabold leading-[0.88] tracking-tight text-white drop-shadow-[4px_4px_0px_#08112B] sm:mt-3 sm:text-[6.5rem] lg:text-[7.75rem] xl:text-[8.75rem]"
            />
          </h1>

          <!-- Spray Arrow pointing toward #1 Top Rated Poster -->
          <div
            class="pointer-events-none absolute right-0 top-80 z-20 hidden w-40 translate-x-10 lg:block xl:top-[336px] xl:w-48 xl:translate-x-12"
            aria-hidden="true"
          >
            <GraffitiArt kind="arrow" />
          </div>

          <p class="mt-5 max-w-xl text-base font-medium leading-relaxed text-white/90 sm:mt-6 sm:text-xl">
            {{ t('home.heroSubtitlePrefix') }}
            <span class="inline-block rounded-full border-2 border-[#0B1536] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-sm font-bold leading-none text-[#0B1536] shadow-[2px_2px_0px_#08112B]">
              <ScrambleText text="25.00" trigger="mount" :duration="520" />
            </span>
            {{ t('home.heroSubtitleSuffix') }}
          </p>

          <!-- CTA Strip -->
          <div class="mt-7 flex flex-wrap items-center gap-4 sm:mt-8 sm:gap-5">
            <MagneticWrap :strength="0.22" :max-offset="7">
              <router-link
                to="/categories"
                class="btn-street border-[#0B1536] bg-[var(--tier-accent)] px-7 py-3.5 text-sm text-[#0B1536] shadow-[4px_4px_0px_#08112B] hover:bg-[var(--tier-accent-hover)]"
              >
                <span>{{ t('home.ctaExplore') }}</span>
                <ArrowRight class="h-4 w-4" />
              </router-link>
            </MagneticWrap>

            <MagneticWrap :strength="0.22" :max-offset="7">
              <router-link
                to="/search"
                class="btn-street border-[#0B1536] bg-white px-6 py-3.5 text-sm text-[#0B1536] shadow-[4px_4px_0px_#08112B] hover:bg-[#E6EEFF]"
              >
                <Search class="h-4 w-4" />
                <span>{{ t('home.ctaSearch') }}</span>
              </router-link>
            </MagneticWrap>

            <MagneticWrap :strength="0.22" :max-offset="7">
              <router-link
                :to="authStore.isAuth.value ? '/categories/create' : '/registration'"
                class="btn-street border-[#0B1536] bg-[#FF4D8D] px-6 py-3.5 text-sm text-[#0B1536] shadow-[4px_4px_0px_#08112B] hover:bg-[#FF337C]"
              >
                <Plus class="h-4 w-4" />
                <span>{{ authStore.isAuth.value ? t('home.ctaAddCategory') : t('home.ctaJoinRate') }}</span>
              </router-link>
            </MagneticWrap>
          </div>
        </div>

        <!-- Right Hero: Featured Popular Object Poster -->
        <div class="relative flex min-w-0 justify-center lg:col-span-5 lg:justify-end">
          <!-- Loading Skeleton (Two-Tone Capsule Pill Card) -->
          <div
            v-if="loading"
            class="relative z-10 w-full max-w-[340px] sm:max-w-[360px]"
          >
            <div
              class="flex animate-pulse flex-col overflow-hidden rounded-full border-2 border-[var(--kr-outline)]/40 bg-[var(--kr-surface)] shadow-[6px_6px_0px_var(--kr-shadow)]"
            >
              <div class="aspect-[1/0.96] w-full rounded-t-[9999px] border-b-2 border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)]" />
              <div class="relative z-10 -mt-11 flex justify-center px-6">
                <div class="h-[88px] w-[88px] rounded-full border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-skeleton)]" />
              </div>
              <div class="flex flex-col items-center space-y-3 px-7 pb-7 pt-3">
                <div class="flex items-center gap-2">
                  <div class="h-5 w-20 rounded-full bg-[var(--kr-skeleton)]" />
                  <div class="h-5 w-24 rounded-full bg-[var(--kr-skeleton)]" />
                </div>
                <div class="h-6 w-2/3 rounded-full bg-[var(--kr-skeleton)]" />
                <div class="h-10 w-36 rounded-full bg-[var(--kr-skeleton)]" />
              </div>
            </div>
          </div>

          <!-- Popular Item Two-Tone Capsule Pill Collectible -->
          <div v-else-if="popularItem" class="relative w-full max-w-[340px] sm:max-w-[360px]">
            <!-- Top-right Die-Cut Peel Sticker (anchored directly onto pill dome curve) -->
            <div
              class="pointer-events-none absolute right-0 top-7 z-30 hidden rotate-6 sm:block lg:-right-2 lg:top-8"
              aria-hidden="true"
            >
              <GraffitiArt
                kind="peel-sticker"
                label="KOCKERS"
                tag="★ 25.0 ★"
                sublabel="RAW SCORE"
              />
            </div>
            <TiltHoloCard
              :max-tilt="5.5"
              :scale="1.012"
              :tier="popularTierKey"
              class="rotate-1 transition-transform duration-300 hover:rotate-0"
            >
              <router-link
                :to="popularItemRoute"
                class="card-tier group relative z-10 flex min-w-0 flex-col overflow-visible rounded-full"
                :class="`card-tier-${popularTierKey}`"
              >
                <!-- Top Apex #1 Leader Crown Pill (Die-cut Sticker) -->
                <span class="sticker-diecut-sm absolute -top-3.5 left-1/2 z-30 inline-flex -translate-x-1/2 items-center gap-1.5 whitespace-nowrap rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3.5 py-1 font-mono text-[11px] font-bold uppercase tracking-wider text-[var(--tier-contrast-ink)]">
                  <Crown v-if="popularHasScore" class="h-3.5 w-3.5 shrink-0" />
                  <Sparkles v-else class="h-3.5 w-3.5 shrink-0" />
                  <ScrambleText
                    :text="popularHasScore ? t('home.topRatedBadge') : t('home.featuredBadge')"
                    trigger="mount"
                  />
                </span>

              <!-- Inner Clipped Tier Texture Layer -->
              <div
                class="pointer-events-none absolute inset-0 z-0 overflow-hidden rounded-[inherit]"
                aria-hidden="true"
              >
                <div
                  v-if="popularTierKey === 'diamond' || popularTierKey === 'platinum'"
                  class="foil-glitter-light h-full w-full opacity-35"
                />
                <div
                  v-else-if="popularTierKey === 'gold'"
                  class="foil-glitter-gold h-full w-full opacity-70"
                />
                <div
                  v-else-if="popularTierKey === 'dirt'"
                  class="bg-halftone h-full w-full opacity-45"
                />
                <div
                  v-else-if="popularTierKey === 'unrated'"
                  class="bg-halftone h-full w-full opacity-25"
                />
              </div>

              <!-- Inner Clipped Specular Foil Glare Layer -->
              <div
                class="pointer-events-none absolute inset-0 z-[15] overflow-hidden rounded-[inherit]"
                aria-hidden="true"
              >
                <div
                  class="card-foil-glare"
                  :class="`card-foil-glare-${popularTierKey}`"
                />
              </div>

              <!-- Top Half of Capsule: Full-Bleed Cover down to Horizontal Seam -->
              <div class="relative z-10 shrink-0">
                <div class="foil-sheen relative aspect-[1/0.96] w-full overflow-hidden rounded-t-[9999px] border-b-2 border-[var(--kr-outline)]">
                  <template v-if="popularCoverUrl && !heroImgError">
                    <div
                      v-if="!heroImgLoaded"
                      class="absolute inset-0 animate-pulse bg-[var(--kr-skeleton)]"
                      aria-hidden="true"
                    />
                    <img
                      :key="popularCoverUrl"
                      :src="popularCoverUrl"
                      :alt="popularItem.title"
                      fetchpriority="high"
                      decoding="async"
                      class="h-full w-full object-cover transition-all duration-500 ease-out group-hover:scale-[1.06]"
                      :class="heroImgLoaded ? 'opacity-100' : 'opacity-0'"
                      @load="heroImgLoaded = true"
                      @error="onHeroImgError"
                    />
                    <!-- Subtle bottom scrim ONLY when real photo exists -->
                    <div
                      class="pointer-events-none absolute inset-x-0 bottom-0 h-20 bg-gradient-to-t from-[#0B1536]/45 to-transparent"
                      aria-hidden="true"
                    />
                  </template>

                  <!-- Tier-Adaptive Vinyl No-Cover Placeholder (zero dark scrim) -->
                  <div
                    v-else
                    class="relative flex h-full w-full flex-col items-center justify-center p-6 text-center"
                    :class="popularIsDarkCard ? 'bg-[#0D1635]' : 'bg-[#E6EEFF]'"
                  >
                    <div
                      class="pointer-events-none absolute inset-0"
                      :class="popularIsDarkCard ? 'opacity-20' : 'bg-halftone opacity-85'"
                      :style="
                        popularIsDarkCard
                          ? {
                              backgroundImage: 'radial-gradient(rgba(255, 255, 255, 0.28) 1.2px, transparent 1.2px)',
                              backgroundSize: '12px 12px',
                            }
                          : undefined
                      "
                      aria-hidden="true"
                    />
                    <div
                      class="relative z-10 flex aspect-square w-[76%] flex-col items-center justify-center rounded-full border-2 border-dashed p-4"
                      :class="popularIsDarkCard ? 'border-white/20' : 'border-[#0B1536]/22'"
                    >
                      <span
                        class="font-display text-2xl font-extrabold tracking-tight sm:text-3xl"
                        :class="popularIsDarkCard ? 'text-white/30' : 'text-[#0B1536]/28'"
                      >
                        KOCKERS
                      </span>
                      <span
                        class="mt-2 rounded-full border px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-widest"
                        :class="
                          popularIsDarkCard
                            ? 'border-white/25 bg-white/10 text-white/75'
                            : 'border-[#0B1536]/35 bg-[#FFFFFF] text-[#33457A]'
                        "
                      >
                        {{ t('rate.editionNoCover') }}
                      </span>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Capsule Center Seam: Centered Larger 3D Spinning Medal (or Open-Vote Pill) -->
              <div
                class="relative z-20 flex items-center justify-center px-6"
                :class="popularHasScore ? '-mt-[52px] -mb-1 sm:-mt-[59px]' : '-mt-5'"
              >
                <!-- Signature Floating 3D Spinning Medal + Starburst -->
                <div
                  v-if="popularHasScore"
                  class="tilt-parallax-medal pointer-events-none flex h-[104px] w-[104px] shrink-0 items-center justify-center sm:h-[118px] sm:w-[118px]"
                >
                  <img
                    :src="popularRankMeta.svg"
                    alt=""
                    aria-hidden="true"
                    class="animate-spin-slow group-hover-spin-fast absolute inset-0 h-full w-full object-contain"
                    :class="
                      popularTierKey === 'platinum'
                        ? 'drop-shadow-[0_0_8px_rgba(185,214,248,0.65)]'
                        : 'drop-shadow-[3px_3px_0px_var(--kr-shadow)]'
                    "
                  />
                  <img
                    :src="popularRankMeta.gif"
                    :alt="popularRankMeta.label"
                    class="medal-gif medal-gif-hover relative z-10 h-[82px] w-[82px] object-contain sm:h-[92px] sm:w-[92px]"
                  />
                </div>
                <div
                  v-else
                  class="score-badge-pill bg-[var(--tier-accent)] text-xs uppercase tracking-wider text-[var(--tier-contrast-ink)]"
                >
                  {{ t('common.openVote') }}
                </div>
              </div>

              <!-- Bottom Half of Capsule: Centered Typography + Compact Pill CTA -->
              <div class="relative z-10 flex min-w-0 flex-col items-center gap-3 px-7 pb-7 pt-3 text-center">
                <div class="flex flex-wrap items-center justify-center gap-1.5">
                  <span
                    v-if="popularItem.subcategory?.name"
                    class="max-w-[min(100%,170px)] truncate rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
                    :class="
                      popularIsDarkCard
                        ? 'border-white/30 bg-white/10 text-[#E6F7FF]'
                        : 'border-[#0B1536] bg-[#FFFFFF]/90 text-[#33457A]'
                    "
                  >
                    {{ translateSeededName(popularItem.subcategory.name) }}
                  </span>
                  <span
                    class="inline-flex items-center gap-1 rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase tracking-wider"
                    :class="`foil-spine-${popularTierKey}`"
                  >
                    {{ popularHasScore ? t('home.leaderTag', { label: popularRankMeta.label }) : t('ranking.open') }}
                  </span>
                </div>

                <h2
                  class="line-clamp-2 w-full font-display text-xl font-extrabold leading-tight transition-colors [overflow-wrap:anywhere] sm:text-2xl"
                  :class="
                    popularIsDarkCard
                      ? 'text-[#F5F8FF] group-hover:text-[var(--tier-accent)]'
                      : 'text-[#0B1536] group-hover:text-[var(--kr-crimson-ink)]'
                  "
                >
                  {{ popularItem.title }}
                </h2>

                <!-- Compact Capsule Footer Pill: Votes + Arrow -->
                <div
                  class="mt-1 inline-flex items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] py-1 pl-3.5 pr-1 shadow-[2px_2px_0px_var(--kr-shadow)]"
                  :class="popularIsDarkCard ? 'bg-white/10 text-[#F5F8FF]' : 'bg-[var(--kr-surface)] text-[#0B1536]'"
                >
                  <span class="font-mono text-[10.5px] font-bold uppercase tracking-wider">
                    {{ popularVotesText }}
                  </span>
                  <span class="flex h-7 w-7 shrink-0 items-center justify-center overflow-hidden rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]">
                    <ArrowUpRight class="h-3.5 w-3.5 transition-transform duration-200 group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
                  </span>
                </div>
              </div>
            </router-link>
            </TiltHoloCard>
          </div>

          <!-- Graceful Empty Featured Poster -->
          <div v-else class="card-poster relative w-full max-w-sm -rotate-1 overflow-visible p-6 text-center">
            <div
              class="street-tape pointer-events-none absolute -top-2.5 left-1/2 z-20 h-5 w-24 -translate-x-1/2"
              aria-hidden="true"
            />
            <span class="mt-1 inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)]">
              {{ t('home.readyToStartBadge') }}
            </span>
            <h2 class="mt-3 font-display text-2xl font-extrabold text-[var(--tier-ink)]">
              {{ t('home.emptyHeroTitle') }}
            </h2>
            <p class="mt-2 text-sm text-[var(--tier-muted)]">
              {{ t('home.emptyHeroDesc') }}
            </p>
            <router-link
              to="/categories"
              class="btn-street mt-5 w-full bg-[var(--tier-accent)] px-4 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
            >
              {{ t('home.browseCategories') }}
            </router-link>
          </div>
        </div>
      </div>
    </section>

    <!-- Interactive Category Stamp Strip -->
    <section class="border-b-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] py-12 transition-colors duration-300 sm:py-14">
      <div class="mx-auto max-w-7xl px-5 sm:px-8 lg:px-10">
        <div class="flex flex-wrap items-center justify-between gap-4">
          <div class="flex items-center gap-2">
            <Layers class="h-4 w-4 text-[var(--kr-crimson-ink)]" />
            <span class="font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-ink)]">
              {{ t('catalog.categoriesTitle') }}
            </span>
          </div>
          <router-link
            to="/categories"
            class="inline-flex items-center gap-1 font-mono text-xs font-bold uppercase text-[var(--kr-crimson-ink)] hover:underline"
          >
            {{ t('home.allCategories') }}
            <ArrowRight class="h-3.5 w-3.5" />
          </router-link>
        </div>

        <div class="mt-6 flex flex-wrap gap-3.5 sm:mt-7 sm:gap-4">
          <button
            type="button"
            class="btn-street px-5 py-2 text-xs uppercase"
            :class="
              selectedCategoryId === ''
                ? themeStore.isDark.value
                  ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[3px_3px_0px_var(--kr-shadow)]'
                  : 'bg-[var(--kr-ink)] text-[var(--tier-accent)] shadow-[3px_3px_0px_var(--tier-accent)]'
                : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
            "
            @click="selectedCategoryId = ''"
          >
            {{ t('home.allFeatured') }}
          </button>

          <button
            v-for="cat in categories"
            :key="cat.id"
            type="button"
            class="btn-street max-w-full px-5 py-2 text-xs"
            :class="
              selectedCategoryId === cat.id
                ? themeStore.isDark.value
                  ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[3px_3px_0px_var(--kr-shadow)]'
                  : 'bg-[var(--kr-ink)] text-[var(--tier-accent)] shadow-[3px_3px_0px_var(--tier-accent)]'
                : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
            "
            @click="selectedCategoryId = selectedCategoryId === cat.id ? '' : cat.id"
          >
            <span class="min-w-0 truncate">{{ translateSeededName(cat.name) }}</span>
            <span
              class="shrink-0 rounded-full border px-2 py-0.5 font-mono text-[10px]"
              :class="
                selectedCategoryId === cat.id
                  ? themeStore.isDark.value
                    ? 'border-[var(--tier-contrast-ink)]/30 bg-[var(--kr-surface)] text-[var(--kr-ink)]'
                    : 'border-[var(--tier-accent)] bg-[var(--tier-accent)] text-[var(--kr-ink)]'
                  : 'border-[var(--kr-outline)]/40 bg-[var(--kr-surface-soft)] text-[var(--tier-ink)]'
              "
            >
              {{ cat.items_count ?? 0 }}
            </span>
          </button>
        </div>
      </div>
    </section>

    <!-- Popular Categories Showcase -->
    <section class="mx-auto max-w-7xl px-5 py-20 sm:px-8 sm:py-28 lg:px-10">
      <!-- Skeleton State -->
      <div v-if="loading" class="space-y-24">
        <div v-for="n in 2" :key="n">
          <div class="mb-10 h-8 w-56 animate-pulse rounded-full bg-[var(--kr-skeleton)]" />
          <div class="grid grid-cols-1 gap-8 sm:grid-cols-2 sm:gap-9 lg:grid-cols-4">
            <SkeletonCard v-for="k in 4" :key="k" />
          </div>
        </div>
      </div>

      <!-- Error Banner -->
      <div
        v-else-if="loadError"
        class="card-poster flex flex-col items-center gap-4 bg-[var(--kr-danger-bg)] p-10 text-center"
      >
        <p class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
          {{ t('home.errorConnectionTitle') }}
        </p>
        <p class="max-w-md text-sm font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">{{ loadError }}</p>
        <button
          type="button"
          class="btn-street bg-[var(--kr-surface)] px-6 py-2.5 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
          @click="fetchHomeData"
        >
          {{ t('common.retry') }}
        </button>
      </div>

      <!-- Category Sections -->
      <div v-else-if="visibleSections.length > 0" class="space-y-24 sm:space-y-28">
        <ScrollReveal
          v-for="(cat, idx) in visibleSections"
          :key="cat.id"
          :y="26"
          :delay="Math.min(idx * 0.05, 0.2)"
          class="relative"
        >
          <div class="mb-10 flex flex-wrap items-end justify-between gap-5 border-b-2 border-[var(--kr-outline)] pb-6 sm:mb-12">
            <div class="flex min-w-0 max-w-full items-center gap-4">
              <span
                class="sticker-diecut-sm flex h-11 w-11 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] font-mono text-sm font-bold text-[var(--tier-contrast-ink)]"
              >
                {{ String(idx + 1).padStart(2, '0') }}
              </span>
              <div class="min-w-0">
                <span class="font-mono text-[11px] font-bold uppercase tracking-widest text-[var(--tier-muted)]">
                  {{ t('home.popularTag') }}
                </span>
                <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere] sm:text-3xl">
                  {{ translateSeededName(cat.name) }}
                </h2>
              </div>
            </div>

            <router-link
              :to="`/categories/${cat.id}`"
              class="btn-street max-w-full bg-[var(--kr-surface)] px-5 py-2.5 text-xs font-bold text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
            >
              <span class="min-w-0 truncate">{{ t('home.openCategory', { name: translateSeededName(cat.name) }) }}</span>
              <ArrowUpRight class="h-4 w-4 shrink-0" />
            </router-link>
          </div>

          <div
            v-if="flattenCategoryItems(cat).length > 0"
            class="grid grid-cols-1 gap-8 sm:grid-cols-2 sm:gap-9 lg:grid-cols-4"
          >
            <ItemCard
              v-for="item in flattenCategoryItems(cat)"
              :key="item.id"
              :item="item"
              :category-id="cat.id"
            />
          </div>

          <div
            v-else
            class="bg-halftone rounded-[24px] border-2 border-dashed border-[var(--kr-outline)]/50 p-8 text-center"
          >
            <p class="font-mono text-sm font-bold text-[var(--tier-muted)] [overflow-wrap:anywhere]">
              {{ t('home.emptyCategoryItems', { name: translateSeededName(cat.name) }) }}
            </p>
            <router-link
              :to="`/categories/${cat.id}`"
              class="btn-street mt-4 bg-[var(--kr-surface-soft)] px-4 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
            >
              {{ t('home.exploreSubcategories') }}
            </router-link>
          </div>
        </ScrollReveal>
      </div>

      <!-- Empty State -->
      <div
        v-else
        class="card-poster bg-halftone flex flex-col items-center gap-4 p-12 text-center"
      >
        <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
          {{ t('catalog.nothingHereTitle') }}
        </h2>
        <p class="max-w-md text-sm text-[var(--tier-muted)]">
          {{ t('home.emptyShowcaseDesc') }}
        </p>
        <div class="flex flex-wrap gap-3">
          <button
            v-if="selectedCategoryId"
            type="button"
            class="btn-street bg-[var(--tier-accent)] px-5 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
            @click="selectedCategoryId = ''"
          >
            {{ t('home.showAllPopular') }}
          </button>
          <router-link
            to="/categories"
            class="btn-street bg-[var(--kr-surface)] px-5 py-2.5 text-sm text-[var(--tier-ink)] hover:bg-[var(--kr-surface-soft)]"
          >
            {{ t('home.openCatalog') }}
          </router-link>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { ArrowRight, ArrowUpRight, Crown, Layers, Plus, Search, Sparkles } from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { themeStore } from '@/store/themeStore';
import { t, tp, translateSeededName } from '@/i18n';
import { getRankMeta } from '@/utils/ranking';
import ItemCard from '@/components/ItemCard.vue';
import SkeletonCard from '@/components/SkeletonCard.vue';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import KineticText from '@/components/fx/KineticText.vue';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ScrambleText from '@/components/fx/ScrambleText.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';
import ShaderStreetCanvas from '@/components/fx/ShaderStreetCanvas.vue';
import TiltHoloCard from '@/components/fx/TiltHoloCard.vue';

const loading = ref(true);
const loadError = ref('');
const popularItem = ref(null);
const popularCategories = ref([]);
const categories = ref([]);
const selectedCategoryId = ref('');
const heroImgError = ref(false);
const heroImgLoaded = ref(false);
const heroCoverIdx = ref(0);

const popularCoverCandidates = computed(() => {
  const list = [
    resolveMediaUrl(popularItem.value?.photo?.url || ''),
    resolveMediaUrl(popularItem.value?.photo?.thumbnail_url || ''),
  ].filter(Boolean);
  return [...new Set(list)];
});

const popularCoverUrl = computed(
  () => popularCoverCandidates.value[heroCoverIdx.value] || ''
);

function onHeroImgError() {
  if (heroCoverIdx.value + 1 < popularCoverCandidates.value.length) {
    heroCoverIdx.value += 1;
    heroImgLoaded.value = false;
    return;
  }
  heroImgError.value = true;
}

const popularHasScore = computed(
  () =>
    popularItem.value?.avg_result !== null &&
    popularItem.value?.avg_result !== undefined &&
    Number(popularItem.value?.ratings_count || 0) > 0
);

const popularRankMeta = computed(() =>
  getRankMeta(popularItem.value?.icon || popularItem.value?.avg_result)
);

const popularTierKey = computed(() =>
  popularHasScore.value ? popularRankMeta.value.key : 'unrated'
);

const popularIsDarkCard = computed(
  () => themeStore.isDark.value || (popularHasScore.value && Boolean(popularRankMeta.value.isDarkCard))
);

const popularScorePercent = computed(() => {
  if (!popularHasScore.value) return 0;
  const val = Number(popularItem.value?.avg_result || 0);
  if (!Number.isFinite(val) || val <= 0) return 0;
  return Math.min(100, Math.max(4, Math.round((val / 25) * 100)));
});

const popularVotesText = computed(() => {
  const count = Number(popularItem.value?.ratings_count || 0);
  return tp('common.votes', count);
});

const popularItemRoute = computed(() => {
  const item = popularItem.value;
  if (!item) return '/categories';
  const catId = item.subcategory?.category_id || item.subcategory?.category?.id || 'archive';
  const subId = item.subcategory_id || item.subcategory?.id || 'general';
  return `/categories/${catId}/${subId}/${item.id}/rate`;
});

const visibleSections = computed(() => {
  if (!selectedCategoryId.value) return popularCategories.value;
  const matched = popularCategories.value.filter((c) => c.id === selectedCategoryId.value);
  return matched;
});

function flattenCategoryItems(category) {
  const seen = new Set();
  const list = [];
  for (const sub of category.subcategories || []) {
    for (const item of sub.items || []) {
      if (seen.has(item.id)) continue;
      seen.add(item.id);
      list.push({
        ...item,
        subcategory_id: item.subcategory_id || sub.id,
        subcategory: item.subcategory || {
          id: sub.id,
          name: sub.name,
          category_id: category.id,
        },
      });
    }
  }
  return list.slice(0, 8);
}

async function fetchHomeData() {
  loading.value = true;
  loadError.value = '';
  try {
    const [popItemRes, popCatsRes, catsRes] = await Promise.all([
      api.get('/items/popular'),
      api.get('/categories/popular'),
      api.get('/categories'),
    ]);
    popularItem.value = popItemRes.data || null;
    popularCategories.value = Array.isArray(popCatsRes.data) ? popCatsRes.data : [];
    categories.value = Array.isArray(catsRes.data) ? catsRes.data : [];
  } catch (err) {
    loadError.value = extractApiError(err, t('errors.loadFeed'));
  } finally {
    loading.value = false;
  }
}

onMounted(fetchHomeData);
</script>
