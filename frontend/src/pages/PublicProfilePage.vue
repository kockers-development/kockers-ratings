<template>
  <section class="mx-auto max-w-7xl px-5 py-10 sm:px-8 sm:py-14 lg:px-10">
    <!-- Loading Skeletons -->
    <div v-if="loading" class="space-y-8">
      <div class="h-64 animate-pulse rounded-[28px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)]" />
      <div class="grid gap-5 md:grid-cols-2">
        <div
          v-for="n in 4"
          :key="n"
          class="h-40 animate-pulse rounded-[24px] border-2 border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)]"
        />
      </div>
    </div>

    <!-- Error State -->
    <div
      v-else-if="errorMsg"
      class="card-poster mx-auto max-w-lg bg-[var(--kr-danger-bg)] p-10 text-center"
    >
      <p class="font-display text-2xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
        {{ errorMsg }}
      </p>
      <router-link
        to="/"
        class="btn-street mt-5 inline-flex bg-[var(--tier-accent)] px-6 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
      >
        {{ t('publicProfile.backHome') }}
      </router-link>
    </div>

    <div v-else-if="profile && targetUser" class="space-y-10">
      <!-- Collectible Customizable Public Hero Card -->
      <TiltHoloCard
        :max-tilt="4"
        :scale="1.006"
        :tier="cardTheme"
      >
        <div
          class="card-tier relative flex flex-row overflow-visible"
          :class="bannerMeta.id === 'default' ? `card-tier-${cardTheme}` : 'bg-[var(--kr-surface)]'"
        >
          <div
            class="street-tape pointer-events-none absolute -top-2.5 left-10 z-20 h-5 w-24 -rotate-2 rounded-full"
            aria-hidden="true"
          />

          <div
            class="relative flex min-w-0 flex-1 flex-row overflow-hidden rounded-[22px]"
            :style="bannerMeta.style || undefined"
          >
            <div class="relative min-w-0 flex-1 p-6 sm:p-9">
              <template v-if="bannerMeta.id === 'default'">
                <div
                  v-if="cardTheme === 'diamond' || cardTheme === 'platinum'"
                  class="foil-glitter-light pointer-events-none absolute inset-0 opacity-35"
                  aria-hidden="true"
                />
                <div
                  v-else-if="cardTheme === 'gold'"
                  class="foil-glitter-gold pointer-events-none absolute inset-0 opacity-70"
                  aria-hidden="true"
                />
                <div
                  v-else-if="cardTheme === 'dirt'"
                  class="bg-halftone pointer-events-none absolute inset-0 opacity-40"
                  aria-hidden="true"
                />
              </template>
              <div
                class="card-foil-glare"
                :class="`card-foil-glare-${cardTheme}`"
                aria-hidden="true"
              />
              <div
                class="poster-crop-mark left-3 top-3 z-10"
                :class="isDarkFoil ? '!text-white/45' : ''"
                aria-hidden="true"
              />
              <div
                class="poster-crop-mark bottom-3 right-3 z-10"
                :class="isDarkFoil ? '!text-white/45' : ''"
                aria-hidden="true"
              />

              <div class="relative z-10 flex flex-col gap-6 lg:flex-row lg:items-start lg:justify-between">
                <div class="flex min-w-0 flex-1 flex-col gap-5 sm:flex-row sm:items-start">
                  <!-- Framed Circular Avatar -->
                  <div class="relative shrink-0 self-start">
                    <div
                      class="rounded-full p-[5px]"
                      :style="{
                        background: frameMeta.ringStyle.replace(/^background:\s*/i, '').replace(/;$/, ''),
                        boxShadow: `${frameMeta.glowShadow}, 4px 4px 0px var(--kr-shadow)`,
                      }"
                    >
                      <img
                        :src="avatarUrl"
                        :alt="targetUser.username"
                        class="h-24 w-24 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] object-cover"
                        @error="avatarFailed = true"
                      />
                    </div>
                    <span
                      class="pointer-events-none absolute -bottom-1 -right-1 flex h-8 w-8 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] shadow-[2px_2px_0px_var(--kr-shadow)]"
                    >
                      <img
                        :src="skinRankMeta.gif"
                        :alt="skinRankMeta.label"
                        class="h-6 w-6 object-contain"
                      />
                    </span>
                  </div>

                  <div class="min-w-0 flex-1">
                    <div class="flex flex-wrap items-center gap-2">
                      <span
                        class="inline-flex max-w-full items-center gap-1 rounded-full border-2 border-[var(--kr-outline)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase shadow-[2px_2px_0px_var(--kr-shadow)]"
                        :style="{ backgroundColor: rankInfo.current.color, color: rankInfo.current.text }"
                      >
                        <Crown class="h-3.5 w-3.5 shrink-0" />
                        <span class="truncate">{{ isRu ? rankInfo.current.labelRu : rankInfo.current.labelEn }} · {{ rankInfo.kxp }} KXP</span>
                      </span>

                      <span
                        v-if="resolvedEquippedTitle"
                        class="max-w-full truncate rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]"
                      >
                        {{ resolvedEquippedTitle }}
                      </span>

                      <span
                        v-if="targetUser.streak_days > 0"
                        class="inline-flex items-center gap-1 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[var(--kr-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]"
                      >
                        <Flame class="h-3.5 w-3.5 shrink-0 text-[#FF5A36]" />
                        <span>{{ t('profile.streakLabel', { days: targetUser.streak_days }) }}</span>
                      </span>

                      <span
                        v-if="targetUser.role && targetUser.role !== 'user'"
                        class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-crimson)] px-3 py-0.5 font-mono text-[11px] font-bold uppercase text-[#0B1536] shadow-[2px_2px_0px_var(--kr-shadow)]"
                      >
                        {{ targetUser.role }}
                      </span>
                    </div>

                    <div class="mt-2.5 inline-flex max-w-full flex-col items-start">
                      <KineticText
                        :text="`@${targetUser.username}`"
                        tag="h1"
                        mode="rise"
                        class="max-w-full font-display text-3xl font-extrabold [overflow-wrap:anywhere] sm:text-4xl"
                        :class="isDarkFoil ? 'text-[#F5F8FF]' : 'text-[#0B1536]'"
                      />
                      <GraffitiArt
                        kind="underline"
                        color="var(--tier-accent)"
                        class="mt-1 h-3 w-full max-w-[200px]"
                      />
                    </div>

                    <p
                      v-if="targetUser.bio"
                      class="mt-3 max-w-2xl rounded-[20px] border px-4 py-2.5 text-sm font-medium leading-relaxed whitespace-pre-line [overflow-wrap:anywhere]"
                      :class="
                        isDarkFoil
                          ? 'border-white/20 bg-black/25 text-white/90'
                          : 'border-[#0B1536]/20 bg-[#FFFFFF]/80 text-[#0B1536]'
                      "
                    >
                      {{ targetUser.bio }}
                    </p>

                    <div class="mt-4 flex flex-wrap items-center gap-2.5 font-mono text-xs font-bold">
                      <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3.5 py-1 text-[var(--tier-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]">
                        {{ t('publicProfile.ratingsStat') }}: {{ profile.stats.ratings_count }}
                      </span>
                      <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3.5 py-1 text-[var(--tier-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]">
                        {{ t('publicProfile.avgScoreStat') }}: {{ Number(profile.stats.avg_score_given || 0).toFixed(2) }}
                      </span>
                      <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3.5 py-1 text-[var(--tier-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]">
                        {{ t('publicProfile.followersStat') }}: {{ profile.followers_count }}
                      </span>
                      <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3.5 py-1 text-[var(--tier-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]">
                        {{ t('publicProfile.followingStat') }}: {{ profile.following_count }}
                      </span>
                    </div>

                    <!-- Pinned Achievement Stickers -->
                    <div v-if="pinnedBadgeItems.length > 0" class="mt-4 flex flex-wrap gap-1.5">
                      <span
                        v-for="badge in pinnedBadgeItems"
                        :key="badge.key"
                        class="sticker-diecut-sm inline-flex max-w-full items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-1 font-mono text-[10px] font-bold uppercase text-[var(--kr-ink)]"
                      >
                        <component :is="getAchievementIcon(badge.icon)" class="h-3 w-3 shrink-0 text-[var(--tier-logo)]" />
                        <span class="truncate">{{ isRu ? badge.titleRu : badge.titleEn }}</span>
                      </span>
                    </div>
                  </div>
                </div>

                <!-- Actions -->
                <div class="flex flex-wrap items-center gap-2.5 self-start lg:justify-end">
                  <button
                    v-if="canFollow"
                    type="button"
                    :disabled="followLoading"
                    class="btn-street px-5 py-2.5 text-xs"
                    :class="
                      profile.is_following
                        ? 'bg-[var(--kr-surface)] text-[var(--tier-ink)]'
                        : 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]'
                    "
                    @click="toggleFollow"
                  >
                    <UserCheck v-if="profile.is_following" class="h-4 w-4" />
                    <UserPlus v-else class="h-4 w-4" />
                    <span>{{ profile.is_following ? t('publicProfile.followingBtn') : t('publicProfile.followBtn') }}</span>
                  </button>

                  <button
                    type="button"
                    class="btn-street bg-[var(--kr-surface)] px-4 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
                    @click="copyProfileLink"
                  >
                    <Share2 class="h-4 w-4" />
                    <span>{{ t('publicProfile.shareBtn') }}</span>
                  </button>

                  <button
                    v-if="authStore.isAuth.value && !isOwnProfile"
                    type="button"
                    class="btn-street bg-[var(--kr-surface)] px-3.5 py-2.5 text-xs text-[var(--kr-crimson)] hover:bg-[var(--kr-danger-bg)]"
                    :aria-label="t('publicProfile.reportBtn')"
                    @click="reportOpen = true"
                  >
                    <Flag class="h-4 w-4" />
                  </button>
                </div>
              </div>

              <!-- Pinned 3D Trophies Showcase -->
              <div v-if="pinnedTrophyItems.length > 0" class="relative z-10 mt-6">
                <p
                  class="mb-2 font-mono text-[10px] font-bold uppercase tracking-wider"
                  :class="isDarkFoil ? 'text-white/75' : 'text-[#33457A]'"
                >
                  {{ t('profile.pinnedTrophiesTitle') }}
                </p>
                <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
                  <button
                    v-for="tr in pinnedTrophyItems"
                    :key="`${tr.season_code}-${tr.tier}`"
                    type="button"
                    class="group flex min-w-0 cursor-pointer items-center gap-2.5 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-2.5 text-left shadow-[3px_3px_0px_var(--kr-shadow)] transition-transform hover:-translate-y-0.5"
                    @click="openTrophyInspector(tr)"
                  >
                    <div
                      class="flex h-14 w-14 shrink-0 items-center justify-center rounded-[20px] border border-[var(--kr-outline)] p-1"
                      :style="{ backgroundColor: getSeasonAsset(tr.season_code).palette.bgDark }"
                    >
                      <SeasonTrophy3D
                        :season-code="tr.season_code"
                        :tier="tr.tier"
                        mode="card"
                        size="sm"
                        class="!h-12 !w-12"
                      />
                    </div>
                    <div class="min-w-0 flex-1">
                      <span class="block truncate font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                        {{ getSeasonAsset(tr.season_code).stamp }}
                      </span>
                      <span class="block truncate font-display text-xs font-extrabold text-[var(--kr-ink)]">
                        {{ getSeasonTrophyName(getSeasonAsset(tr.season_code), isRu) }}
                      </span>
                    </div>
                  </button>
                </div>
              </div>
            </div>

            <div
              class="hidden w-[2px] shrink-0 bg-[var(--kr-outline)] sm:block"
              aria-hidden="true"
            />

            <div
              class="foil-sheen relative hidden w-10 shrink-0 flex-col items-center justify-between overflow-hidden py-6 select-none sm:flex"
              :class="`foil-spine-${cardTheme}`"
              aria-hidden="true"
            >
              <div class="flex flex-col items-center gap-3">
                <span class="font-display text-xs font-extrabold leading-none">K</span>
                <span class="writing-vertical font-mono text-[10px] font-bold uppercase tracking-[0.24em]">
                  {{ t('profile.cardSpine') }}
                </span>
              </div>
              <span class="writing-vertical font-mono text-[10px] font-bold uppercase">
                {{ skinRankMeta.tierCode }}
              </span>
            </div>
          </div>
        </div>
      </TiltHoloCard>

      <!-- Taste Compatibility -->
      <ScrollReveal v-if="profile.compatibility && profile.compatibility.shared_count > 0" :y="18">
        <div class="card-poster rounded-[26px] p-6">
          <div class="flex flex-wrap items-center justify-between gap-4">
            <div>
              <span class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                {{ t('publicProfile.compatibilityEyebrow') }}
              </span>
              <h2 class="mt-1 font-display text-2xl font-extrabold text-[var(--tier-ink)]">
                {{ t('publicProfile.compatibilityMatch', { pct: profile.compatibility.percentage }) }}
              </h2>
              <p class="mt-0.5 text-xs font-medium text-[var(--tier-muted)]">
                {{ tp('publicProfile.compatibilityShared', profile.compatibility.shared_count) }}
              </p>
            </div>
            <div class="h-4 w-full max-w-xs overflow-hidden rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)]">
              <div
                class="h-full rounded-full bg-[var(--tier-accent)] transition-all duration-500"
                :style="{ width: `${profile.compatibility.percentage}%` }"
              />
            </div>
          </div>

          <div class="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            <router-link
              v-for="item in profile.compatibility.shared_items"
              :key="item.item_id"
              :to="`/categories/${safePathSegment(item.category_id || 'archive')}/${safePathSegment(item.subcategory_id || 'general')}/${safePathSegment(item.item_id)}/rate`"
              class="flex items-center gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-2.5 transition-all hover:-translate-y-0.5 hover:bg-[var(--tier-accent-soft)]"
            >
              <div class="h-14 w-10 shrink-0 overflow-hidden rounded-[20px] border border-[var(--kr-outline)] bg-[var(--kr-surface)]">
                <img
                  v-if="item.thumbnail_url"
                  :src="resolveMediaUrl(item.thumbnail_url)"
                  :alt="item.title"
                  loading="lazy"
                  class="h-full w-full object-cover"
                />
                <div v-else class="bg-halftone flex h-full w-full items-center justify-center">
                  <span class="font-display text-[8px] font-extrabold text-[var(--tier-ink)]/50">K</span>
                </div>
              </div>
              <div class="min-w-0 flex-1">
                <p class="truncate text-xs font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ item.title }}
                </p>
                <p class="mt-0.5 font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                  {{ t('publicProfile.youShort') }}: {{ item.viewer_score.toFixed(1) }} · @{{ targetUser.username }}: {{ item.target_score.toFixed(1) }}
                </p>
              </div>
            </router-link>
          </div>
        </div>
      </ScrollReveal>

      <!-- Achievements (shows unlocked highlights + count) -->
      <ScrollReveal v-if="publicAchievements.length" :y="18">
        <div class="card-poster rounded-[26px] p-6">
          <div class="flex flex-wrap items-center justify-between gap-3">
            <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
              {{ t('publicProfile.achievementsTitle') }}
            </h2>
            <span class="rounded-full border-2 border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold tabular-nums text-[var(--tier-contrast-ink)]">
              {{ unlockedPublicCount }} / {{ publicAchievements.length }}
            </span>
          </div>
          <div class="mt-4 grid gap-3.5 sm:grid-cols-2 lg:grid-cols-4">
            <div
              v-for="ach in displayedPublicAchievements"
              :key="ach.key"
              class="rounded-[22px] border-2 border-[var(--kr-outline)] p-4 transition-opacity"
              :class="
                ach.unlocked
                  ? 'bg-[var(--tier-accent-soft)] shadow-[3px_3px_0px_var(--kr-shadow)]'
                  : 'bg-[var(--kr-surface-soft)] opacity-60'
              "
            >
              <div class="flex items-center justify-between gap-2">
                <span class="font-display text-sm font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ achievementTitle(ach) }}
                </span>
                <span class="shrink-0 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold">
                  {{ ach.progress }}/{{ ach.target }}
                </span>
              </div>
              <p class="mt-1.5 text-xs font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                {{ achievementDesc(ach) }}
              </p>
            </div>
          </div>
        </div>
      </ScrollReveal>

      <!-- Public Collections -->
      <ScrollReveal v-if="profile.public_collections?.length" :y="18" class="space-y-4">
        <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
          {{ t('publicProfile.collectionsTitle') }}
        </h2>
        <div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          <SpotlightCard
            v-for="col in profile.public_collections"
            :key="col.id"
            clip-class="rounded-[24px]"
            class="card-poster rounded-[24px] p-5"
          >
            <router-link :to="`/collections/${safePathSegment(col.id)}`" class="block space-y-3">
              <div class="flex items-center justify-between gap-2">
                <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)]">
                  {{ col.kind === 'tierlist' ? t('collections.kindTierlist') : t('collections.kindList') }}
                </span>
                <span class="font-mono text-xs font-bold text-[var(--tier-muted)]">
                  {{ tp('common.items', col.items_count) }}
                </span>
              </div>
              <h3 class="font-display text-lg font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                {{ col.title }}
              </h3>
              <p
                v-if="col.description"
                class="line-clamp-2 text-xs font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]"
              >
                {{ col.description }}
              </p>
              <div v-if="col.cover_urls?.length" class="grid grid-cols-4 gap-2 pt-1">
                <img
                  v-for="(src, cIdx) in col.cover_urls"
                  :key="cIdx"
                  :src="resolveMediaUrl(src)"
                  alt=""
                  loading="lazy"
                  class="aspect-[3/4] w-full rounded-[20px] border border-[var(--kr-outline)] object-cover"
                />
              </div>
            </router-link>
          </SpotlightCard>
        </div>
      </ScrollReveal>

      <!-- Latest Ratings with Posters & 3D Medals -->
      <div class="space-y-4">
        <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
          {{ t('publicProfile.latestRatingsTitle') }}
        </h2>
        <div
          v-if="!profile.ratings.length"
          class="card-poster bg-halftone rounded-[24px] p-8 text-center text-sm font-medium text-[var(--tier-muted)]"
        >
          {{ t('publicProfile.noRatings') }}
        </div>
        <div v-else class="grid gap-5 md:grid-cols-2">
          <ScrollReveal
            v-for="(r, idx) in profile.ratings"
            :key="r.id"
            :y="16"
            :delay="Math.min(idx * 0.03, 0.2)"
            class="min-w-0"
          >
            <SpotlightCard
              clip-class="rounded-[24px]"
              class="card-poster group flex h-full min-w-0 gap-4 rounded-[24px] p-4 sm:p-5"
            >
              <router-link
                v-if="r.item"
                :to="itemRoute(r.item)"
                class="h-28 w-20 shrink-0 overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] shadow-[2px_2px_0px_var(--kr-shadow)]"
              >
                <img
                  v-if="itemPoster(r.item) && !brokenCovers[r.id]"
                  :src="itemPoster(r.item)"
                  :alt="r.item.title"
                  loading="lazy"
                  class="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
                  @error="brokenCovers[r.id] = true"
                />
                <div v-else class="bg-halftone flex h-full w-full items-center justify-center p-1 text-center">
                  <span class="font-display text-[9px] font-extrabold text-[var(--tier-ink)]/55">KOCKERS</span>
                </div>
              </router-link>

              <div class="flex min-w-0 flex-1 flex-col justify-between gap-2.5">
                <div class="space-y-2">
                  <div class="flex flex-wrap items-start justify-between gap-2">
                    <router-link
                      v-if="r.item"
                      :to="itemRoute(r.item)"
                      class="min-w-0 flex-1 font-display text-lg font-extrabold leading-snug text-[var(--tier-ink)] [overflow-wrap:anywhere] hover:text-[var(--kr-crimson)]"
                    >
                      {{ r.item.title }}
                    </router-link>

                    <div class="flex shrink-0 items-center gap-1.5">
                      <img
                        :src="rankMetaFor(r).gif"
                        :alt="rankMetaFor(r).label"
                        class="medal-gif h-8 w-8 shrink-0 object-contain"
                      />
                      <span
                        class="rounded-full border-2 border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-xs font-extrabold tabular-nums shadow-[2px_2px_0px_var(--kr-shadow)]"
                        :style="{ backgroundColor: rankMetaFor(r).bg, color: rankMetaFor(r).text }"
                      >
                        {{ formatScore(r.result) }}
                      </span>
                    </div>
                  </div>

                  <p
                    v-if="previewText(r.description)"
                    class="line-clamp-3 text-sm font-medium leading-relaxed text-[var(--tier-muted)] [overflow-wrap:anywhere]"
                  >
                    {{ previewText(r.description) }}
                  </p>
                </div>

                <div class="flex items-center justify-between gap-2 pt-1">
                  <span class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                    {{ formatDate(r.created_at) }}
                  </span>
                  <router-link
                    :to="`/share/rating/${safePathSegment(r.id)}`"
                    class="inline-flex items-center gap-1 font-mono text-xs font-bold text-[var(--tier-ink)] hover:underline"
                  >
                    <span>{{ t('publicProfile.openCard') }}</span>
                    <ArrowUpRight class="h-3.5 w-3.5" />
                  </router-link>
                </div>
              </div>
            </SpotlightCard>
          </ScrollReveal>
        </div>
      </div>
    </div>

    <ReportModal
      v-if="profile"
      :open="reportOpen"
      target-type="user"
      :target-id="profile.user.id"
      :target-label="`@${profile.user.username}`"
      @close="reportOpen = false"
    />

    <TrophyInspectorModal
      :open="inspector.open"
      :season-code="inspector.code"
      :initial-tier="inspector.tier"
      @close="inspector.open = false"
    />
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { ArrowUpRight, Crown, Flag, Flame, Share2, UserCheck, UserPlus } from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { themeStore } from '@/store/themeStore';
import { toast } from '@/store/toastStore';
import { formatDate, localeStore, t, tp } from '@/i18n';
import { formatScore, getRankMeta } from '@/utils/ranking';
import { markdownToPreviewText } from '@/utils/markdown';
import { safePathSegment } from '@/utils/urlSafety';
import { getSeasonAsset, getSeasonTrophyName } from '@/data/seasonAssets';
import {
  ACHIEVEMENTS_CATALOG,
  getAchievementIcon,
  getAvatarFrameMeta,
  getBannerThemeMeta,
  getUserRankInfo,
  mergeAchievements,
  resolveEquippedTitle,
} from '@/data/profileAssets';
import defaultAvatar from '@/assets/default-profile.png';
import ReportModal from '@/components/ReportModal.vue';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import KineticText from '@/components/fx/KineticText.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';
import TiltHoloCard from '@/components/fx/TiltHoloCard.vue';
import SeasonTrophy3D from '@/components/seasons/SeasonTrophy3D.vue';
import TrophyInspectorModal from '@/components/seasons/TrophyInspectorModal.vue';

const ALLOWED_THEMES = ['diamond', 'platinum', 'gold', 'silver', 'bronze', 'dirt'];

const route = useRoute();
const isRu = computed(() => localeStore.isRu.value);
const loading = ref(true);
const errorMsg = ref('');
const profile = ref(null);
const followLoading = ref(false);
const reportOpen = ref(false);
const avatarFailed = ref(false);
const brokenCovers = reactive({});
const inspector = reactive({ open: false, code: 'WINTER_2027', tier: 'SEASON_CHAMPION' });

const targetUser = computed(() => profile.value?.user || null);

const cardTheme = computed(() => {
  const raw = String(targetUser.value?.card_theme || 'diamond').toLowerCase();
  return ALLOWED_THEMES.includes(raw) ? raw : 'diamond';
});

const bannerMeta = computed(() => getBannerThemeMeta(targetUser.value?.profile_banner_theme));
const frameMeta = computed(() => getAvatarFrameMeta(targetUser.value?.avatar_frame));
const skinRankMeta = computed(() => getRankMeta(cardTheme.value));
const rankInfo = computed(() =>
  getUserRankInfo(targetUser.value?.total_kxp ?? 0, targetUser.value?.user_rank || '')
);

const isDarkFoil = computed(() => {
  if (bannerMeta.value.id !== 'default' && typeof bannerMeta.value.isDark === 'boolean') {
    return bannerMeta.value.isDark;
  }
  return (
    themeStore.isDark.value ||
    cardTheme.value === 'diamond' ||
    cardTheme.value === 'platinum'
  );
});

const resolvedEquippedTitle = computed(() =>
  resolveEquippedTitle(targetUser.value?.equipped_title, publicAchievements.value, isRu.value)
);

const pinnedBadgeItems = computed(() => {
  const keys = Array.isArray(targetUser.value?.pinned_badges)
    ? targetUser.value.pinned_badges
    : [];
  return keys
    .slice(0, 6)
    .map(
      (k) =>
        publicAchievements.value.find((a) => a.reward?.id === k || a.key === k) ||
        ACHIEVEMENTS_CATALOG.find((a) => a.reward?.id === k || a.key === k)
    )
    .filter(Boolean);
});

const pinnedTrophyItems = computed(() => {
  const pinned = Array.isArray(targetUser.value?.pinned_trophies)
    ? targetUser.value.pinned_trophies
    : [];
  const trophies = profile.value?.trophies || [];
  return pinned.slice(0, 4).map((entry) => {
    if (typeof entry === 'string') {
      const matched = trophies.find(
        (tr) => tr.id === entry || `${tr.season_code}:${tr.tier}` === entry || tr.season_code === entry
      );
      if (matched) return matched;
      const [code, tier] = entry.includes(':') ? entry.split(':') : [entry, 'SEASON_CHAMPION'];
      return {
        season_code: code,
        tier: tier || 'SEASON_CHAMPION',
      };
    }
    return {
      season_code: entry?.season_code || 'WINTER_2027',
      tier: entry?.tier || 'SEASON_CHAMPION',
    };
  });
});

const publicAchievements = computed(() =>
  mergeAchievements(profile.value?.achievements || [], {
    ...profile.value,
    collections: profile.value?.public_collections || [],
  })
);
const unlockedPublicCount = computed(
  () => publicAchievements.value.filter((a) => a.unlocked).length
);
const displayedPublicAchievements = computed(() => {
  const sorted = [...publicAchievements.value].sort(
    (a, b) => Number(b.unlocked) - Number(a.unlocked)
  );
  return sorted.slice(0, 12);
});

const isOwnProfile = computed(
  () =>
    authStore.isAuth.value &&
    profile.value &&
    authStore.user.value?.id === profile.value.user.id
);

const canFollow = computed(() => authStore.isAuth.value && !isOwnProfile.value);

const avatarUrl = computed(() => {
  const raw = targetUser.value?.avatar_url;
  if (!avatarFailed.value && raw) {
    return resolveMediaUrl(raw) || defaultAvatar;
  }
  return defaultAvatar;
});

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

function achievementTitle(ach) {
  return isRu.value ? ach.titleRu : ach.titleEn;
}

function achievementDesc(ach) {
  return isRu.value ? ach.descRu : ach.descEn;
}

function openTrophyInspector(tr) {
  inspector.code = tr?.season_code || 'WINTER_2027';
  inspector.tier = tr?.tier || 'SEASON_CHAMPION';
  inspector.open = true;
}

async function loadProfile() {
  loading.value = true;
  errorMsg.value = '';
  avatarFailed.value = false;
  try {
    const { data } = await api.get(`/users/${safePathSegment(route.params.username)}`);
    profile.value = data;
  } catch (err) {
    errorMsg.value = extractApiError(err, t('publicProfile.notFound'));
    profile.value = null;
  } finally {
    loading.value = false;
  }
}

async function toggleFollow() {
  if (!profile.value) return;
  followLoading.value = true;
  try {
    const { data } = await api.post(`/users/${safePathSegment(profile.value.user.username)}/follow`);
    profile.value.is_following = data.is_following;
    profile.value.followers_count = data.followers_count;
    toast.success(data.is_following ? t('toast.followAdded') : t('toast.followRemoved'));
  } catch (err) {
    toast.error(extractApiError(err, t('toast.followFailed')));
  } finally {
    followLoading.value = false;
  }
}

async function copyProfileLink() {
  const url = `${window.location.origin}/u/${safePathSegment(profile.value.user.username)}`;
  try {
    await navigator.clipboard.writeText(url);
    toast.success(t('toast.profileShareCopied'));
  } catch {
    toast.info(url);
  }
}

watch(() => route.params.username, loadProfile);
onMounted(loadProfile);
</script>
