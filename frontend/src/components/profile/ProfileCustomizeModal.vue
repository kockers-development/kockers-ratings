<template>
  <Teleport to="body">
    <Transition name="page-fade">
      <div
        v-if="open"
        class="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 overscroll-contain"
        role="dialog"
        aria-modal="true"
        :aria-label="modalTitle"
        @mousedown="onBackdropMouseDown"
        @mouseup="onBackdropMouseUp"
      >
        <div
          class="pointer-events-none fixed inset-0 bg-[#040818]/75 backdrop-blur-sm"
          aria-hidden="true"
        />

        <div
          class="relative z-10 flex max-h-[92vh] w-full max-w-3xl flex-col overflow-hidden rounded-[28px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] shadow-[8px_8px_0px_var(--kr-shadow)]"
          @mousedown.stop
        >
          <!-- Modal Header & 3 Pill Tabs -->
          <div class="border-b-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-5 py-4 sm:px-7 sm:py-5">
            <div class="flex items-center justify-between gap-4">
              <div class="min-w-0">
                <span class="inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
                  {{ t('profile.memberBadge') }}
                </span>
                <h2 class="mt-1.5 font-display text-2xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ modalTitle }}
                </h2>
              </div>

              <button
                type="button"
                class="btn-street h-10 w-10 shrink-0 bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                :aria-label="t('common.close')"
                @click="emit('close')"
              >
                <X class="h-5 w-5" />
              </button>
            </div>

            <!-- 3 Pill Tabs -->
            <div class="mt-4 flex flex-wrap gap-2" role="tablist">
              <button
                v-for="tab in tabs"
                :key="tab.key"
                type="button"
                role="tab"
                :aria-selected="activeTab === tab.key"
                class="inline-flex cursor-pointer items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] px-4 py-2 font-mono text-xs font-bold uppercase tracking-wider transition-all"
                :class="
                  activeTab === tab.key
                    ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[3px_3px_0px_var(--kr-shadow)]'
                    : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                "
                @click="activeTab = tab.key"
              >
                <component :is="tab.icon" class="h-3.5 w-3.5 shrink-0" />
                <span>{{ tab.label }}</span>
              </button>
            </div>
          </div>

          <!-- Scrollable Content -->
          <div class="flex-1 overflow-y-auto px-5 py-5 sm:px-7 sm:py-6">
            <!-- =========================================================
                 TAB 1: STYLE & SHOWCASE
                 ========================================================= -->
            <div v-if="activeTab === 'style'" class="space-y-6">
              <!-- Live Header Preview -->
              <div
                class="card-tier relative overflow-hidden rounded-[24px] p-5"
                :class="previewBanner.id === 'default' ? `card-tier-${form.card_theme}` : ''"
                :style="previewBanner.style || undefined"
              >
                <div class="relative z-10 flex flex-wrap items-center justify-between gap-4">
                  <div class="flex min-w-0 items-center gap-4">
                    <div
                      class="shrink-0 rounded-full p-1"
                      :style="{
                        background: previewFrame.ringStyle.replace(/^background:\s*/i, '').replace(/;$/, ''),
                        boxShadow: previewFrame.glowShadow,
                      }"
                    >
                      <img
                        :src="avatarSrc"
                        :alt="user?.username || 'Avatar'"
                        class="h-14 w-14 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] object-cover"
                      />
                    </div>
                    <div class="min-w-0">
                      <div class="flex flex-wrap items-center gap-1.5">
                        <span
                          v-if="form.equipped_title"
                          class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-contrast-ink)]"
                        >
                          {{ resolveEquippedTitle(form.equipped_title, achievements, isRu) }}
                        </span>
                        <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--kr-ink)]">
                          {{ getRankMeta(form.card_theme).label }}
                        </span>
                      </div>
                      <p
                        class="mt-1 truncate font-display text-xl font-extrabold"
                        :class="previewIsDark ? 'text-white' : 'text-[#0B1536]'"
                      >
                        {{ form.username.trim() || user?.username }}
                      </p>
                    </div>
                  </div>
                  <div class="flex flex-wrap items-center gap-1.5">
                    <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-1 font-mono text-[10px] font-bold text-[var(--kr-ink)]">
                      {{ isRu ? 'Кубки' : 'Trophies' }}: {{ form.pinned_trophies.length }}/4
                    </span>
                    <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-1 font-mono text-[10px] font-bold text-[var(--kr-ink)]">
                      {{ isRu ? 'Стикеры' : 'Badges' }}: {{ form.pinned_badges.length }}/6
                    </span>
                  </div>
                </div>
              </div>

              <!-- 1. Banner Theme (10 options) -->
              <div>
                <p class="mb-2.5 font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                  {{ isRu ? `Тема баннера (${PROFILE_BANNER_THEMES.length})` : `Banner Theme (${PROFILE_BANNER_THEMES.length})` }}
                </p>
                <div class="grid gap-2.5 sm:grid-cols-2">
                  <button
                    v-for="banner in PROFILE_BANNER_THEMES"
                    :key="banner.id"
                    type="button"
                    :disabled="!isBannerUnlocked(banner)"
                    class="flex min-w-0 items-center gap-3 rounded-[22px] border-2 p-2.5 text-left transition-all"
                    :class="[
                      form.profile_banner_theme === banner.id
                        ? 'border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] shadow-[3px_3px_0px_var(--kr-shadow)]'
                        : 'border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)]',
                      isBannerUnlocked(banner) ? 'cursor-pointer hover:border-[var(--kr-outline)]' : 'cursor-not-allowed opacity-60',
                    ]"
                    @click="isBannerUnlocked(banner) && (form.profile_banner_theme = banner.id)"
                  >
                    <span
                      class="h-10 w-10 shrink-0 rounded-full border-2 border-[var(--kr-outline)]"
                      :style="{ background: banner.previewBg }"
                    />
                    <div class="min-w-0 flex-1">
                      <p class="truncate font-display text-sm font-extrabold text-[var(--tier-ink)]">
                        {{ isRu ? banner.nameRu : banner.nameEn }}
                      </p>
                      <p class="truncate font-mono text-[10px] font-bold text-[var(--tier-muted)]">
                        {{
                          isBannerUnlocked(banner)
                            ? (isRu ? banner.descRu : banner.descEn)
                            : unlockHintText(banner.requiredAchievement)
                        }}
                      </p>
                    </div>
                    <Check v-if="form.profile_banner_theme === banner.id" class="h-4 w-4 shrink-0 text-[var(--tier-ink)]" />
                    <Lock v-else-if="!isBannerUnlocked(banner)" class="h-4 w-4 shrink-0 text-[var(--tier-muted)]" />
                  </button>
                </div>
              </div>

              <!-- 2. Avatar Frame (12 circular frames) -->
              <div>
                <p class="mb-2.5 font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                  {{ isRu ? `Рамка аватара (${AVATAR_FRAMES.length})` : `Avatar Frame (${AVATAR_FRAMES.length})` }}
                </p>
                <div class="grid grid-cols-2 gap-2.5 sm:grid-cols-3">
                  <button
                    v-for="frame in AVATAR_FRAMES"
                    :key="frame.id"
                    type="button"
                    :disabled="!isFrameUnlocked(frame)"
                    class="flex min-w-0 items-center gap-2.5 rounded-full border-2 p-2 text-left transition-all"
                    :class="[
                      form.avatar_frame === frame.id
                        ? 'border-[var(--kr-outline)] bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[3px_3px_0px_var(--kr-shadow)]'
                        : 'border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] text-[var(--tier-ink)]',
                      isFrameUnlocked(frame) ? 'cursor-pointer hover:border-[var(--kr-outline)]' : 'cursor-not-allowed opacity-60',
                    ]"
                    @click="isFrameUnlocked(frame) && (form.avatar_frame = frame.id)"
                  >
                    <span
                      class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full p-[3px]"
                      :style="{
                        background: frame.ringStyle.replace(/^background:\s*/i, '').replace(/;$/, ''),
                      }"
                    >
                      <span class="h-full w-full rounded-full bg-[var(--kr-surface)]" />
                    </span>
                    <div class="min-w-0 flex-1">
                      <span class="block truncate font-mono text-[11px] font-bold">
                        {{ isRu ? frame.nameRu : frame.nameEn }}
                      </span>
                      <span
                        v-if="!isFrameUnlocked(frame)"
                        class="block truncate font-mono text-[9px] opacity-80"
                      >
                        {{ unlockHintText(frame.requiredAchievement) }}
                      </span>
                    </div>
                  </button>
                </div>
              </div>

              <!-- 3. Card Skin (6 Tiers) -->
              <div>
                <p class="mb-2.5 font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                  {{ t('profile.cardSkinLabel') }}
                </p>
                <div class="flex flex-wrap gap-2">
                  <button
                    v-for="tier in skinOptions"
                    :key="tier.key"
                    type="button"
                    class="inline-flex cursor-pointer items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-2 font-mono text-xs font-bold uppercase transition-all"
                    :class="
                      form.card_theme === tier.key
                        ? '-translate-y-0.5 shadow-[3px_3px_0px_var(--kr-shadow)]'
                        : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                    "
                    :style="
                      form.card_theme === tier.key
                        ? { backgroundColor: tier.bg, color: tier.text }
                        : undefined
                    "
                    @click="selectTheme(tier.key)"
                  >
                    <img :src="tier.gif" :alt="tier.label" class="h-5 w-5 shrink-0 object-contain" />
                    <span>{{ tier.label }}</span>
                    <Check v-if="form.card_theme === tier.key" class="h-3.5 w-3.5 shrink-0" />
                  </button>
                </div>
              </div>

              <!-- 4. Equipped Title -->
              <div>
                <p class="mb-2.5 font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                  {{ isRu ? 'Титул в шапке' : 'Profile Title' }}
                </p>
                <div class="flex flex-wrap gap-2">
                  <button
                    type="button"
                    class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-1.5 font-mono text-xs font-bold transition-all"
                    :class="
                      !form.equipped_title
                        ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                        : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)]'
                    "
                    @click="form.equipped_title = null"
                  >
                    {{ isRu ? 'Без титула' : 'No title' }}
                  </button>
                  <button
                    v-for="item in EQUIPPED_TITLES"
                    :key="item.id"
                    type="button"
                    :disabled="!isTitleUnlocked(item)"
                    class="inline-flex items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-1.5 font-mono text-xs font-bold transition-all"
                    :class="[
                      form.equipped_title === item.id
                        ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                        : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)]',
                      isTitleUnlocked(item) ? 'cursor-pointer hover:bg-[var(--tier-accent-soft)]' : 'cursor-not-allowed opacity-55',
                    ]"
                    :title="!isTitleUnlocked(item) ? unlockHintText(item.requiredAchievement) : ''"
                    @click="isTitleUnlocked(item) && (form.equipped_title = item.id)"
                  >
                    <Lock v-if="!isTitleUnlocked(item)" class="h-3 w-3 shrink-0" />
                    <span>{{ isRu ? item.labelRu : item.labelEn }}</span>
                  </button>
                </div>
              </div>

              <!-- 5. Pinned 3D Trophies (up to 4) -->
              <div>
                <div class="mb-2 flex items-center justify-between gap-2">
                  <p class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                    {{ isRu ? 'Закрепить 3D-кубки (до 4)' : 'Pin 3D Trophies (up to 4)' }}
                  </p>
                  <span class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                    {{ form.pinned_trophies.length }} / 4
                  </span>
                </div>
                <div v-if="trophies.length > 0" class="flex flex-wrap gap-2">
                  <button
                    v-for="tr in trophies"
                    :key="trophyKey(tr)"
                    type="button"
                    class="inline-flex cursor-pointer items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] px-3 py-1.5 font-mono text-xs font-bold transition-all"
                    :class="
                      isTrophyPinned(tr)
                        ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                        : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)]'
                    "
                    @click="togglePinnedTrophy(tr)"
                  >
                    <Trophy class="h-3.5 w-3.5 shrink-0" />
                    <span>{{ getSeasonAsset(tr.season_code).stamp }}</span>
                  </button>
                </div>
                <p v-else class="rounded-[20px] border border-dashed border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] px-4 py-3 text-xs font-medium text-[var(--tier-muted)]">
                  {{ isRu ? 'Сезонных кубков пока нет — участвуй в сезоне, чтобы открыть трофеи.' : 'No seasonal trophies earned yet — join the active season to earn one.' }}
                </p>
              </div>

              <!-- 6. Pinned Achievement Badges (up to 6) -->
              <div>
                <div class="mb-2 flex items-center justify-between gap-2">
                  <p class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                    {{ isRu ? 'Закрепить стикеры-достижения (до 6)' : 'Pin Achievement Stickers (up to 6)' }}
                  </p>
                  <span class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                    {{ form.pinned_badges.length }} / 6
                  </span>
                </div>
                <div v-if="unlockedStickerAchievements.length > 0" class="flex flex-wrap gap-2">
                  <button
                    v-for="ach in unlockedStickerAchievements"
                    :key="ach.reward?.id || ach.key"
                    type="button"
                    class="inline-flex cursor-pointer items-center gap-1.5 rounded-full border-2 border-[var(--kr-outline)] px-3 py-1.5 font-mono text-[11px] font-bold transition-all"
                    :class="
                      form.pinned_badges.includes(ach.reward?.id)
                        ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                        : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)]'
                    "
                    @click="togglePinnedBadge(ach.reward?.id)"
                  >
                    <component :is="getAchievementIcon(ach.icon)" class="h-3.5 w-3.5 shrink-0" />
                    <span>{{ isRu ? (ach.reward?.labelRu || ach.titleRu) : (ach.reward?.labelEn || ach.titleEn) }}</span>
                  </button>
                </div>
                <p v-else class="rounded-[20px] border border-dashed border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] px-4 py-3 text-xs font-medium text-[var(--tier-muted)]">
                  {{ isRu ? 'Открой первое достижение, чтобы закрепить стикер в шапке.' : 'Unlock your first achievement to pin stickers here.' }}
                </p>
              </div>
            </div>

            <!-- =========================================================
                 TAB 2: WIDGET LAYOUT BUILDER
                 ========================================================= -->
            <div v-else-if="activeTab === 'layout'" class="space-y-4">
              <p class="text-sm font-medium text-[var(--tier-muted)]">
                {{
                  isRu
                    ? 'Включай нужные блоки на вкладке «Обзор» и меняй их порядок кнопками вверх и вниз.'
                    : 'Toggle widgets on your Overview tab and reorder them with the up/down controls.'
                }}
              </p>

              <div class="space-y-3">
                <div
                  v-for="(widgetId, idx) in form.profile_layout.order"
                  :key="widgetId"
                  class="flex flex-wrap items-center justify-between gap-3 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-3.5"
                >
                  <label class="flex min-w-0 flex-1 cursor-pointer items-center gap-3">
                    <input
                      type="checkbox"
                      class="checkbox-street shrink-0"
                      :checked="form.profile_layout[widgetToggleKey(widgetId)]"
                      @change="form.profile_layout[widgetToggleKey(widgetId)] = $event.target.checked"
                    />
                    <div class="min-w-0">
                      <p class="font-display text-sm font-extrabold text-[var(--tier-ink)]">
                        {{ widgetLabel(widgetId).title }}
                      </p>
                      <p class="text-xs font-medium text-[var(--tier-muted)]">
                        {{ widgetLabel(widgetId).desc }}
                      </p>
                    </div>
                  </label>

                  <div class="flex shrink-0 items-center gap-1.5">
                    <button
                      type="button"
                      :disabled="idx === 0"
                      class="btn-street h-9 w-9 bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                      :aria-label="isRu ? 'Выше' : 'Move up'"
                      @click="moveWidget(idx, -1)"
                    >
                      <ArrowUp class="h-4 w-4" />
                    </button>
                    <button
                      type="button"
                      :disabled="idx === form.profile_layout.order.length - 1"
                      class="btn-street h-9 w-9 bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                      :aria-label="isRu ? 'Ниже' : 'Move down'"
                      @click="moveWidget(idx, 1)"
                    >
                      <ArrowDown class="h-4 w-4" />
                    </button>
                  </div>
                </div>
              </div>
            </div>

            <!-- =========================================================
                 TAB 3: ACCOUNT & SECURITY
                 ========================================================= -->
            <div v-else class="space-y-6">
              <!-- Avatar Upload & Dropzone -->
              <div>
                <p class="mb-2.5 font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                  {{ t('profile.avatarLabel') }}
                </p>

                <div
                  v-if="isAvatarLocked"
                  class="mb-3 flex items-start gap-2.5 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-3.5 text-xs text-[var(--tier-ink)]"
                >
                  <Lock class="mt-0.5 h-4 w-4 shrink-0 text-[var(--kr-crimson-ink)]" />
                  <div class="min-w-0 flex-1 space-y-0.5">
                    <p class="font-extrabold text-[var(--kr-crimson-ink)]">
                      {{ t('profile.avatarLockedTitle') }}
                    </p>
                    <p class="font-medium text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                      {{
                        user?.avatar_lock_reason
                          ? t('profile.lockReasonPrefix', { reason: user.avatar_lock_reason })
                          : t('profile.avatarLockedFallback')
                      }}
                    </p>
                  </div>
                </div>

                <div
                  class="flex flex-col items-start gap-4 rounded-[20px] border-2 border-dashed p-4 transition-colors sm:flex-row sm:items-center"
                  :class="
                    isAvatarLocked
                      ? 'border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] opacity-75'
                      : isDraggingAvatar
                        ? 'border-[var(--kr-outline)] bg-[var(--tier-accent-soft)]'
                        : 'border-[var(--kr-outline)]/40 bg-[var(--kr-surface-soft)]'
                  "
                  @dragenter.prevent="!isAvatarLocked && (isDraggingAvatar = true)"
                  @dragover.prevent="!isAvatarLocked && (isDraggingAvatar = true)"
                  @dragleave.prevent="isDraggingAvatar = false"
                  @drop.prevent="onAvatarDrop"
                >
                  <img
                    :src="avatarSrc"
                    :alt="user?.username || t('nav.profile')"
                    class="h-20 w-20 shrink-0 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] object-cover shadow-[3px_3px_0px_var(--kr-shadow)]"
                    @error="avatarFailed = true"
                  />

                  <div class="min-w-0 flex-1">
                    <p class="text-sm font-semibold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                      {{ isRu ? 'Перетащи фото сюда или выбери файл' : 'Drop an image here or pick a file' }}
                    </p>
                    <p class="mt-0.5 font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                      {{ t('profile.avatarHint') }}
                    </p>

                    <div class="mt-3 flex flex-wrap items-center gap-2.5">
                      <input
                        ref="modalAvatarInputRef"
                        type="file"
                        accept="image/jpeg,image/png,image/webp"
                        class="sr-only"
                        :disabled="isAvatarLocked"
                        @change="onAvatarInputChange"
                      />
                      <button
                        type="button"
                        :disabled="avatarBusy || isAvatarLocked"
                        class="btn-street bg-[var(--kr-surface)] px-3.5 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)] disabled:cursor-not-allowed disabled:opacity-55"
                        @click="!isAvatarLocked && modalAvatarInputRef?.click()"
                      >
                        <Loader2 v-if="avatarBusy" class="h-3.5 w-3.5 animate-spin" />
                        <Upload v-else class="h-3.5 w-3.5 shrink-0" />
                        <span>{{ user?.avatar_url ? t('profile.changeAvatar') : t('profile.uploadAvatar') }}</span>
                      </button>

                      <button
                        v-if="user?.avatar_url"
                        type="button"
                        :disabled="avatarBusy || isAvatarLocked"
                        class="btn-street bg-[var(--kr-danger-bg)] px-3.5 py-2 text-xs text-[var(--kr-crimson-ink)] hover:bg-[var(--kr-crimson)] hover:text-[#0B1536] disabled:cursor-not-allowed disabled:opacity-55"
                        @click="removeAvatar"
                      >
                        <Trash2 class="h-3.5 w-3.5 shrink-0" />
                        <span>{{ t('profile.removeAvatar') }}</span>
                      </button>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Username -->
              <div>
                <div class="mb-2 flex items-baseline justify-between gap-2">
                  <label
                    for="profile-custom-username"
                    class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]"
                  >
                    {{ t('profile.usernameLabel') }}
                  </label>
                  <span class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                    {{ t('profile.usernameHint') }}
                  </span>
                </div>
                <input
                  id="profile-custom-username"
                  v-model="form.username"
                  type="text"
                  maxlength="64"
                  required
                  class="input-street"
                />
              </div>

              <!-- Bio -->
              <div>
                <div class="mb-2 flex items-baseline justify-between gap-2">
                  <label
                    for="profile-custom-bio"
                    class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]"
                  >
                    {{ t('profile.bioLabel') }}
                  </label>
                  <span
                    class="font-mono text-[11px] font-bold tabular-nums"
                    :class="form.bio.length >= 265 ? 'text-[var(--kr-crimson)]' : 'text-[var(--tier-muted)]'"
                  >
                    {{ form.bio.length }}/280
                  </span>
                </div>

                <div
                  v-if="isBioLocked"
                  class="mb-2.5 flex items-start gap-2.5 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-3 text-xs text-[var(--tier-ink)]"
                >
                  <Lock class="mt-0.5 h-4 w-4 shrink-0 text-[var(--kr-crimson-ink)]" />
                  <div class="min-w-0 flex-1 space-y-0.5">
                    <p class="font-extrabold text-[var(--kr-crimson-ink)]">
                      {{ t('profile.bioLockedTitle') }}
                    </p>
                    <p class="font-medium text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                      {{
                        user?.bio_lock_reason
                          ? t('profile.lockReasonPrefix', { reason: user.bio_lock_reason })
                          : t('profile.bioLockedFallback')
                      }}
                    </p>
                  </div>
                </div>

                <textarea
                  id="profile-custom-bio"
                  v-model="form.bio"
                  rows="3"
                  maxlength="280"
                  :disabled="isBioLocked"
                  :placeholder="t('profile.bioPlaceholder')"
                  class="input-street resize-none rounded-[20px]"
                  :class="isBioLocked ? 'cursor-not-allowed opacity-60' : ''"
                />
              </div>

              <!-- Low FX Mode -->
              <label class="flex cursor-pointer items-center justify-between gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-3">
                <div class="min-w-0">
                  <p class="text-sm font-extrabold text-[var(--tier-ink)]">
                    {{ t('recap.lowFxTitle') }}
                  </p>
                  <p class="text-xs font-medium text-[var(--tier-muted)]">
                    {{ t('recap.lowFxDesc') }}
                  </p>
                </div>
                <input
                  v-model="form.low_fx_mode"
                  type="checkbox"
                  class="checkbox-street shrink-0"
                />
              </label>

              <!-- Data Export & Public Profile -->
              <div class="space-y-3 rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-5">
                <div>
                  <span class="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                    {{ t('recap.settingsEyebrow') }}
                  </span>
                  <h3 class="font-display text-base font-extrabold text-[var(--tier-ink)]">
                    {{ t('profile.exportSectionTitle') }}
                  </h3>
                </div>

                <div class="grid gap-2.5 sm:grid-cols-2">
                  <button
                    type="button"
                    :disabled="Boolean(exportingFormat)"
                    class="btn-street w-full bg-[var(--kr-surface)] px-4 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                    @click="downloadExport('json')"
                  >
                    <Loader2 v-if="exportingFormat === 'json'" class="h-3.5 w-3.5 animate-spin shrink-0" />
                    <Download v-else class="h-3.5 w-3.5 shrink-0" />
                    <span>{{ t('recap.exportJson') }}</span>
                  </button>
                  <button
                    type="button"
                    :disabled="Boolean(exportingFormat)"
                    class="btn-street w-full bg-[var(--kr-surface)] px-4 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                    @click="downloadExport('csv')"
                  >
                    <Loader2 v-if="exportingFormat === 'csv'" class="h-3.5 w-3.5 animate-spin shrink-0" />
                    <Download v-else class="h-3.5 w-3.5 shrink-0" />
                    <span>{{ t('recap.exportCsv') }}</span>
                  </button>
                </div>

                <router-link
                  v-if="publicUsername"
                  :to="`/u/${safePathSegment(publicUsername)}`"
                  class="btn-street w-full bg-[var(--kr-surface)] px-4 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
                  @click="emit('close')"
                >
                  <ExternalLink class="h-3.5 w-3.5 shrink-0" />
                  <span class="truncate">{{ t('recap.openPublicProfile', { username: publicUsername }) }}</span>
                </router-link>
              </div>

              <!-- Password Change Subform -->
              <div class="space-y-4 rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-5">
                <h3 class="font-display text-lg font-extrabold text-[var(--tier-ink)]">
                  {{ t('profile.securityTitle') }}
                </h3>
                <div class="grid gap-3 sm:grid-cols-3">
                  <input
                    v-model="securityForm.currentPassword"
                    type="password"
                    autocomplete="current-password"
                    :placeholder="t('profile.currentPassword')"
                    class="input-street text-sm"
                  />
                  <input
                    v-model="securityForm.newPassword"
                    type="password"
                    autocomplete="new-password"
                    :placeholder="t('profile.newPassword')"
                    class="input-street text-sm"
                  />
                  <input
                    v-model="securityForm.confirmPassword"
                    type="password"
                    autocomplete="new-password"
                    :placeholder="t('profile.confirmNewPassword')"
                    class="input-street text-sm"
                  />
                </div>
                <div
                  v-if="securityError"
                  class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] px-4 py-2.5 text-xs font-semibold text-[var(--kr-crimson)]"
                >
                  {{ securityError }}
                </div>
                <div class="flex justify-end">
                  <button
                    type="button"
                    :disabled="savingPassword"
                    class="btn-street bg-[var(--kr-surface)] px-4 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                    @click="submitPassword"
                  >
                    <Loader2 v-if="savingPassword" class="h-3.5 w-3.5 animate-spin" />
                    <span>{{ savingPassword ? t('profile.updatingPassword') : t('profile.updatePassword') }}</span>
                  </button>
                </div>

                <div class="border-t-2 border-dashed border-[var(--kr-outline)]/25 pt-4 space-y-3">
                  <p class="text-xs font-medium text-[var(--tier-muted)]">
                    {{ t('profile.resetLinkHint') }}
                  </p>
                  <button
                    type="button"
                    :disabled="requestingReset"
                    class="btn-street bg-[var(--kr-surface)] px-4 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                    @click="requestPasswordResetEmail"
                  >
                    <Loader2 v-if="requestingReset" class="h-3.5 w-3.5 animate-spin" />
                    <Mail v-else class="h-3.5 w-3.5 shrink-0" />
                    <span>{{ requestingReset ? t('profile.sendingResetLink') : t('profile.sendResetLinkBtn') }}</span>
                  </button>
                  <div
                    v-if="resetLinkSentMsg"
                    class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-4 py-2.5 text-xs font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]"
                  >
                    {{ resetLinkSentMsg }}
                  </div>
                </div>
              </div>
            </div>

            <!-- Save Error Banner -->
            <div
              v-if="profileError"
              class="mt-5 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] px-4 py-3 text-sm font-semibold text-[var(--kr-crimson)] [overflow-wrap:anywhere]"
              role="alert"
            >
              {{ profileError }}
            </div>
          </div>

          <!-- Modal Sticky Footer -->
          <div class="flex flex-wrap items-center justify-end gap-3 border-t-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-5 py-4 sm:px-7">
            <button
              type="button"
              class="btn-street bg-[var(--kr-surface)] px-5 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--kr-surface-elevated)]"
              @click="emit('close')"
            >
              {{ t('profile.cancelEdit') }}
            </button>

            <button
              type="button"
              :disabled="savingProfile"
              class="btn-street bg-[var(--tier-accent)] px-6 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
              @click="submitProfile"
            >
              <Loader2 v-if="savingProfile" class="h-4 w-4 animate-spin" />
              <span>{{ savingProfile ? t('profile.savingProfile') : t('profile.saveProfile') }}</span>
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, onUnmounted, reactive, ref, watch } from 'vue';
import {
  ArrowDown,
  ArrowUp,
  Check,
  Download,
  ExternalLink,
  LayoutGrid,
  Loader2,
  Lock,
  Mail,
  Palette,
  Settings2,
  Trash2,
  Trophy,
  Upload,
  X,
} from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { themeStore } from '@/store/themeStore';
import { toast } from '@/store/toastStore';
import { localeStore, t } from '@/i18n';
import { getRankMeta, getRankTiers } from '@/utils/ranking';
import { isWrappedAvailable } from '@/utils/wrappedAvailability';
import { setLowFxMode } from '@/composables/usePerformanceTier';
import { useScrollLock } from '@/composables/useScrollLock';
import { safePathSegment } from '@/utils/urlSafety';
import { getSeasonAsset } from '@/data/seasonAssets';
import {
  ACHIEVEMENTS_CATALOG,
  AVATAR_FRAMES,
  EQUIPPED_TITLES,
  getAchievementIcon,
  getAvatarFrameMeta,
  getBannerThemeMeta,
  mergeUserCustomization,
  normalizeProfileLayout,
  PROFILE_BANNER_THEMES,
  resolveEquippedTitle,
  saveLocalProfilePrefs,
} from '@/data/profileAssets';
import defaultAvatar from '@/assets/default-profile.png';

const ALLOWED_MIME_TYPES = new Set(['image/jpeg', 'image/png', 'image/webp']);
const MAX_AVATAR_BYTES = 5 * 1024 * 1024;
const ALLOWED_THEMES = ['diamond', 'platinum', 'gold', 'silver', 'bronze', 'dirt'];

const props = defineProps({
  open: { type: Boolean, default: false },
  user: { type: Object, default: null },
  achievements: { type: Array, default: () => [] },
  trophies: { type: Array, default: () => [] },
  initialTab: { type: String, default: 'style' },
});

const emit = defineEmits(['close', 'user-updated', 'preview-theme']);

useScrollLock(() => props.open);

const exportingFormat = ref('');
const publicUsername = computed(
  () => String(props.user?.username || authStore.user.value?.username || '').trim()
);

const isRu = computed(() => localeStore.isRu.value);
const activeTab = ref('style');
const modalAvatarInputRef = ref(null);
const avatarFailed = ref(false);
const isDraggingAvatar = ref(false);
const avatarBusy = ref(false);
const savingProfile = ref(false);
const savingPassword = ref(false);
const requestingReset = ref(false);
const profileError = ref('');
const securityError = ref('');
const resetLinkSentMsg = ref('');
const backdropPressed = ref(false);

const form = reactive({
  username: '',
  bio: '',
  card_theme: 'diamond',
  low_fx_mode: false,
  profile_banner_theme: 'default',
  avatar_frame: 'none',
  equipped_title: null,
  pinned_trophies: [],
  pinned_badges: [],
  profile_layout: normalizeProfileLayout(),
});

const securityForm = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: '',
});

const tabs = computed(() => [
  { key: 'style', label: isRu.value ? 'Стиль и витрина' : 'Style & Showcase', icon: Palette },
  { key: 'layout', label: isRu.value ? 'Конструктор модулей' : 'Widget Layout', icon: LayoutGrid },
  { key: 'account', label: isRu.value ? 'Аккаунт и защита' : 'Account & Security', icon: Settings2 },
]);

const modalTitle = computed(() => t('profile.customizeBtn'));

const skinOptions = computed(() => getRankTiers());
const previewBanner = computed(() => getBannerThemeMeta(form.profile_banner_theme));
const previewFrame = computed(() => getAvatarFrameMeta(form.avatar_frame));
const previewIsDark = computed(() => {
  if (previewBanner.value.id !== 'default' && typeof previewBanner.value.isDark === 'boolean') {
    return previewBanner.value.isDark;
  }
  return themeStore.isDark.value || form.card_theme === 'diamond' || form.card_theme === 'platinum';
});

const avatarSrc = computed(() => {
  const raw = props.user?.avatar_url;
  if (!avatarFailed.value && raw) {
    return resolveMediaUrl(raw) || defaultAvatar;
  }
  return defaultAvatar;
});

const unlockedKeys = computed(() => {
  const set = new Set();
  for (const a of props.achievements || []) {
    if (a?.unlocked && a?.key) set.add(a.key);
  }
  return set;
});

const unlockedStickerAchievements = computed(() =>
  (props.achievements || []).filter((a) => a.unlocked && a.reward?.type === 'sticker' && a.reward?.id)
);

function isBannerUnlocked(banner) {
  return banner.isFree || !banner.requiredAchievement || unlockedKeys.value.has(banner.requiredAchievement);
}

function isFrameUnlocked(frame) {
  return frame.isFree || !frame.requiredAchievement || unlockedKeys.value.has(frame.requiredAchievement);
}

function isTitleUnlocked(item) {
  return item.isFree || !item.requiredAchievement || unlockedKeys.value.has(item.requiredAchievement);
}

function unlockHintText(achKey) {
  const found = ACHIEVEMENTS_CATALOG.find((a) => a.key === achKey);
  if (!found) return isRu.value ? 'Закрыто' : 'Locked';
  return isRu.value ? `Откроет «${found.titleRu}»` : `Unlock: ${found.titleEn}`;
}

function trophyKey(tr) {
  return typeof tr === 'string' ? tr : `${tr.season_code}_${tr.tier || 'FINISHER'}`;
}

function isTrophyPinned(tr) {
  const key = tr.id || `${tr.season_code}:${tr.tier}`;
  const composite = `${tr.season_code}:${tr.tier}`;
  return form.pinned_trophies.some((p) =>
    typeof p === 'string'
      ? p === key || p === composite || p === tr.season_code
      : p?.season_code === tr.season_code
  );
}

function togglePinnedTrophy(tr) {
  const key = tr.id || `${tr.season_code}:${tr.tier}`;
  const composite = `${tr.season_code}:${tr.tier}`;
  const idx = form.pinned_trophies.findIndex((p) =>
    typeof p === 'string'
      ? p === key || p === composite || p === tr.season_code
      : p?.season_code === tr.season_code
  );
  if (idx >= 0) {
    form.pinned_trophies.splice(idx, 1);
  } else if (form.pinned_trophies.length < 4) {
    form.pinned_trophies.push(key);
  } else {
    toast.info(isRu.value ? 'Можно закрепить не больше 4 кубков' : 'You can pin up to 4 trophies');
  }
}

function togglePinnedBadge(key) {
  const idx = form.pinned_badges.indexOf(key);
  if (idx >= 0) {
    form.pinned_badges.splice(idx, 1);
  } else if (form.pinned_badges.length < 6) {
    form.pinned_badges.push(key);
  } else {
    toast.info(isRu.value ? 'Можно закрепить не больше 6 стикеров' : 'You can pin up to 6 badges');
  }
}

function widgetToggleKey(widgetId) {
  return `show_${widgetId}`;
}

function widgetLabel(widgetId) {
  const map = {
    radar: {
      title: isRu.value ? '7-осевой радар вкуса' : '7-Axis Taste Radar',
      desc: isRu.value ? 'Визуальный почерк твоих оценок по критериям' : 'Visual footprint across all 7 scoring axes',
    },
    tiers: {
      title: isRu.value ? 'Пирамида рангов' : 'Tier Breakdown',
      desc: isRu.value ? 'Распределение твоих оценок от Грязи до Алмаза' : 'Distribution of verdicts from Dirt to Diamond',
    },
    season: {
      title: isRu.value ? 'Прогресс текущего сезона' : 'Active Season Progress',
      desc: isRu.value ? 'Твой Season KXP и текущий ранг в ладдере' : 'Your Season KXP and current ladder rank',
    },
    recap: {
      title: isWrappedAvailable()
        ? (isRu.value ? 'Личные итоги и Wrapped 2027' : 'Personal Recap & Wrapped 2027')
        : (isRu.value ? 'Личные итоги' : 'Personal Recap'),
      desc: isWrappedAvailable()
        ? (isRu.value ? 'Сводка за месяц/год, экспорт и кнопка в Wrapped' : 'Monthly/annual summary, exports, and Wrapped CTA')
        : (isRu.value ? 'Сводка оценок за месяц/год и экспорт данных' : 'Monthly/annual rating summary and data exports'),
    },
    recent_verdicts: {
      title: isRu.value ? 'Свежие вердикты' : 'Recent Verdicts',
      desc: isRu.value ? 'Четыре последние оценки на главном экране обзора' : 'Your 4 latest verdicts on the overview tab',
    },
  };
  return map[widgetId] || { title: widgetId, desc: '' };
}

function moveWidget(idx, delta) {
  const arr = [...form.profile_layout.order];
  const target = idx + delta;
  if (target < 0 || target >= arr.length) return;
  [arr[idx], arr[target]] = [arr[target], arr[idx]];
  form.profile_layout.order = arr;
}

function selectTheme(themeKey) {
  form.card_theme = themeKey;
  emit('preview-theme', themeKey);
}

function syncFromUser() {
  const merged = mergeUserCustomization(props.user || {});
  form.username = merged.username || '';
  form.bio = merged.bio || '';
  const theme = String(merged.card_theme || 'diamond').toLowerCase();
  form.card_theme = ALLOWED_THEMES.includes(theme) ? theme : 'diamond';
  form.low_fx_mode = Boolean(merged.low_fx_mode);
  form.profile_banner_theme = merged.profile_banner_theme || 'default';
  form.avatar_frame = merged.avatar_frame || 'none';
  form.equipped_title = merged.equipped_title || null;
  form.pinned_trophies = [...(merged.pinned_trophies || [])];
  const validStickerIds = new Set(unlockedStickerAchievements.value.map((a) => a.reward.id));
  form.pinned_badges = (merged.pinned_badges || []).filter((b) => validStickerIds.has(b));
  form.profile_layout = normalizeProfileLayout(merged.profile_layout);

  profileError.value = '';
  securityError.value = '';
  resetLinkSentMsg.value = '';
  securityForm.currentPassword = '';
  securityForm.newPassword = '';
  securityForm.confirmPassword = '';
  avatarFailed.value = false;
}

function validateImageFile(file) {
  const extOk = /\.(jpe?g|png|webp)$/i.test(file.name || '');
  if (!ALLOWED_MIME_TYPES.has(file.type) || !extOk) {
    return isRu.value ? 'Поддерживаются только JPEG, PNG и WEBP' : 'Only JPEG, PNG, and WEBP are supported';
  }
  if (file.size > MAX_AVATAR_BYTES) {
    return isRu.value ? 'Файл больше лимита в 5 МБ' : 'Image exceeds maximum size of 5 MB';
  }
  return '';
}

const isAvatarLocked = computed(() => Boolean(props.user?.avatar_locked));
const isBioLocked = computed(() => Boolean(props.user?.bio_locked));

async function uploadAvatarFile(file) {
  if (!file || avatarBusy.value || isAvatarLocked.value) return;
  const errMsg = validateImageFile(file);
  if (errMsg) {
    profileError.value = errMsg;
    return;
  }

  avatarBusy.value = true;
  profileError.value = '';
  try {
    const formData = new FormData();
    formData.append('file', file);
    const { data } = await api.post('/auth/profile/avatar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    const merged = mergeUserCustomization(data);
    authStore.updateUser(merged);
    emit('user-updated', merged);
    toast.success(t('toast.avatarUpdated'));
  } catch (err) {
    profileError.value = extractApiError(err, t('errors.updateProfile'));
  } finally {
    avatarBusy.value = false;
  }
}

function onAvatarInputChange(event) {
  const input = event.target;
  const file = input?.files?.[0];
  if (input) input.value = '';
  if (file) uploadAvatarFile(file);
}

function onAvatarDrop(event) {
  isDraggingAvatar.value = false;
  if (isAvatarLocked.value) return;
  const file = event.dataTransfer?.files?.[0];
  if (file) uploadAvatarFile(file);
}

async function removeAvatar() {
  if (avatarBusy.value || isAvatarLocked.value) return;
  avatarBusy.value = true;
  profileError.value = '';
  try {
    const { data } = await api.delete('/auth/profile/avatar');
    const merged = mergeUserCustomization(data);
    authStore.updateUser(merged);
    emit('user-updated', merged);
    toast.info(isRu.value ? 'Фото профиля удалено' : 'Avatar removed');
  } catch (err) {
    profileError.value = extractApiError(err, t('errors.updateProfile'));
  } finally {
    avatarBusy.value = false;
  }
}

async function submitProfile() {
  if (savingProfile.value) return;
  const cleanName = form.username.trim();
  if (cleanName.length < 2 || cleanName.length > 64) {
    profileError.value = isRu.value
      ? 'В имени от 2 до 64 символов'
      : 'Username must be between 2 and 64 characters';
    activeTab.value = 'account';
    return;
  }

  const cleanBio = form.bio.trim();
  if (!isBioLocked.value && cleanBio.length > 280) {
    profileError.value = isRu.value
      ? 'В описании максимум 280 символов'
      : 'Bio must be at most 280 characters';
    activeTab.value = 'account';
    return;
  }

  savingProfile.value = true;
  profileError.value = '';

  const customPayload = {
    profile_banner_theme: form.profile_banner_theme,
    avatar_frame: form.avatar_frame,
    equipped_title: form.equipped_title,
    pinned_trophies: [...form.pinned_trophies],
    pinned_badges: [...form.pinned_badges],
    profile_layout: { ...form.profile_layout, order: [...form.profile_layout.order] },
  };

  try {
    setLowFxMode(form.low_fx_mode);
    const requestPayload = {
      username: cleanName,
      card_theme: form.card_theme,
      low_fx_mode: form.low_fx_mode,
      ...customPayload,
    };
    if (!isBioLocked.value) {
      requestPayload.bio = cleanBio || null;
    }
    const { data } = await api.patch('/auth/profile', requestPayload);
    saveLocalProfilePrefs(data?.id || props.user?.id, customPayload);
    const merged = mergeUserCustomization({ ...data, ...customPayload });
    authStore.updateUser(merged);
    emit('user-updated', merged);
    toast.success(t('toast.profileUpdated'));
    emit('close');
  } catch (err) {
    profileError.value = extractApiError(err, t('errors.updateProfile'));
  } finally {
    savingProfile.value = false;
  }
}

async function submitPassword() {
  if (savingPassword.value) return;
  const { currentPassword, newPassword, confirmPassword } = securityForm;

  if (!currentPassword) {
    securityError.value = isRu.value ? 'Введи текущий пароль' : 'Enter your current password';
    return;
  }
  if (newPassword.length < 8) {
    securityError.value = isRu.value
      ? 'В новом пароле минимум 8 символов'
      : 'New password must be at least 8 characters';
    return;
  }
  if (newPassword === currentPassword) {
    securityError.value = isRu.value
      ? 'Новый пароль совпадает со старым — выбери другой'
      : 'New password must be different from the current password';
    return;
  }
  if (newPassword !== confirmPassword) {
    securityError.value = isRu.value ? 'Пароли не совпадают' : 'Passwords do not match';
    return;
  }

  savingPassword.value = true;
  securityError.value = '';
  try {
    const { data } = await api.post('/auth/change-password', {
      current_password: currentPassword,
      new_password: newPassword,
    });
    const merged = mergeUserCustomization(data.user);
    authStore.setAuth(merged, data.token);
    emit('user-updated', merged);
    toast.success(t('toast.passwordChanged'));
    securityForm.currentPassword = '';
    securityForm.newPassword = '';
    securityForm.confirmPassword = '';
  } catch (err) {
    securityError.value = extractApiError(err, t('errors.changePassword'));
  } finally {
    savingPassword.value = false;
  }
}

async function downloadExport(format) {
  if (exportingFormat.value) return;
  exportingFormat.value = format;
  try {
    const response = await api.get('/auth/profile/export', {
      params: { format },
      responseType: 'blob',
    });
    const url = URL.createObjectURL(response.data);
    const a = document.createElement('a');
    a.href = url;
    a.download = `kockers-ratings-export.${format}`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    toast.success(t('toast.recapExported', { format: format.toUpperCase() }));
  } catch (err) {
    toast.error(extractApiError(err, t('recap.exportFailed')));
  } finally {
    exportingFormat.value = '';
  }
}

async function requestPasswordResetEmail() {
  if (requestingReset.value) return;
  requestingReset.value = true;
  securityError.value = '';
  resetLinkSentMsg.value = '';
  try {
    await api.post('/auth/request-password-reset');
    const targetEmail = props.user?.email || authStore.user.value?.email || '';
    const msg = targetEmail
      ? t('profile.resetLinkSent', { email: targetEmail })
      : t('profile.resetLinkSentFallback');
    resetLinkSentMsg.value = msg;
    toast.success(msg);
  } catch (err) {
    securityError.value = extractApiError(err, t('errors.requestPasswordReset'));
  } finally {
    requestingReset.value = false;
  }
}

function onBackdropMouseDown(e) {
  backdropPressed.value = e.target === e.currentTarget;
}

function onBackdropMouseUp(e) {
  if (backdropPressed.value && e.target === e.currentTarget) {
    emit('close');
  }
  backdropPressed.value = false;
}

function onKeydown(e) {
  if (e.key === 'Escape' && props.open) emit('close');
}

watch(
  () => props.open,
  (isOpen) => {
    if (typeof window !== 'undefined') {
      if (isOpen) {
        activeTab.value = ['style', 'layout', 'account'].includes(props.initialTab)
          ? props.initialTab
          : 'style';
        syncFromUser();
        window.addEventListener('keydown', onKeydown);
      } else {
        window.removeEventListener('keydown', onKeydown);
      }
    }
  }
);

onUnmounted(() => {
  if (typeof window !== 'undefined') {
    window.removeEventListener('keydown', onKeydown);
  }
});
</script>
