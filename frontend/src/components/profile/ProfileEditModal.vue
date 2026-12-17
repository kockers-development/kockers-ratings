<template>
  <Teleport to="body">
    <Transition name="page-fade">
      <div
        v-if="open"
        class="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6"
        role="dialog"
        aria-modal="true"
        :aria-label="t('profile.editProfile')"
        @mousedown="onBackdropMouseDown"
        @mouseup="onBackdropMouseUp"
      >
        <!-- Backdrop -->
        <div
          class="pointer-events-none fixed inset-0 bg-[#040818]/75 backdrop-blur-sm"
          aria-hidden="true"
        />

        <!-- Modal Card -->
        <div
          class="relative z-10 flex max-h-[90vh] w-full max-w-2xl flex-col overflow-hidden rounded-[26px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] shadow-[8px_8px_0px_var(--kr-shadow)]"
          @mousedown.stop
        >
          <!-- Modal Header & Pill Tabs -->
          <div class="border-b-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-5 py-4 sm:px-7 sm:py-5">
            <div class="flex items-center justify-between gap-4">
              <div class="min-w-0">
                <span class="inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
                  {{ t('profile.memberBadge') }}
                </span>
                <h2 class="mt-1.5 font-display text-2xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ activeTab === 'profile' ? t('profile.editProfile') : t('profile.securityTitle') }}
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

            <!-- 2 Pill Tabs -->
            <div class="mt-4 flex flex-wrap gap-2" role="tablist">
              <button
                type="button"
                role="tab"
                :aria-selected="activeTab === 'profile'"
                class="inline-flex cursor-pointer items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] px-4 py-2 font-mono text-xs font-bold uppercase tracking-wider transition-all"
                :class="
                  activeTab === 'profile'
                    ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[3px_3px_0px_var(--kr-shadow)]'
                    : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                "
                @click="switchTab('profile')"
              >
                <User class="h-3.5 w-3.5 shrink-0" />
                <span>{{ profileTabLabel }}</span>
              </button>

              <button
                type="button"
                role="tab"
                :aria-selected="activeTab === 'security'"
                class="inline-flex cursor-pointer items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] px-4 py-2 font-mono text-xs font-bold uppercase tracking-wider transition-all"
                :class="
                  activeTab === 'security'
                    ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[3px_3px_0px_var(--kr-shadow)]'
                    : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
                "
                @click="switchTab('security')"
              >
                <Lock class="h-3.5 w-3.5 shrink-0" />
                <span>{{ securityTabLabel }}</span>
              </button>
            </div>
          </div>

          <!-- Scrollable Content -->
          <div class="flex-1 overflow-y-auto px-5 py-5 sm:px-7 sm:py-6">
            <!-- TAB 1: PROFILE -->
            <form
              v-if="activeTab === 'profile'"
              class="space-y-6"
              @submit.prevent="submitProfile"
            >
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
                      {{ avatarDropHint }}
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
                    for="profile-edit-username"
                    class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]"
                  >
                    {{ t('profile.usernameLabel') }}
                  </label>
                  <span class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                    {{ t('profile.usernameHint') }}
                  </span>
                </div>
                <input
                  id="profile-edit-username"
                  v-model="profileForm.username"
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
                    for="profile-edit-bio"
                    class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]"
                  >
                    {{ t('profile.bioLabel') }}
                  </label>
                  <span
                    class="font-mono text-[11px] font-bold tabular-nums"
                    :class="profileForm.bio.length >= 265 ? 'text-[var(--kr-crimson)]' : 'text-[var(--tier-muted)]'"
                  >
                    {{ profileForm.bio.length }}/280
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
                  id="profile-edit-bio"
                  v-model="profileForm.bio"
                  rows="3"
                  maxlength="280"
                  :disabled="isBioLocked"
                  :placeholder="t('profile.bioPlaceholder')"
                  class="input-street resize-none rounded-[20px]"
                  :class="isBioLocked ? 'cursor-not-allowed opacity-60' : ''"
                />
              </div>

              <!-- Card Skin Picker (6 Tier Mini-Pills) -->
              <div>
                <div class="mb-2.5 flex items-baseline justify-between gap-2">
                  <span class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                    {{ t('profile.cardSkinLabel') }}
                  </span>
                  <span class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                    {{ t('profile.selectSkin') }}
                  </span>
                </div>

                <div class="flex flex-wrap gap-2">
                  <button
                    v-for="tier in skinOptions"
                    :key="tier.key"
                    type="button"
                    class="inline-flex cursor-pointer items-center gap-2 rounded-full border-2 border-[var(--kr-outline)] px-3.5 py-2 font-mono text-xs font-bold uppercase tracking-wider transition-all duration-150"
                    :class="
                      profileForm.card_theme === tier.key
                        ? '-translate-y-0.5 shadow-[3px_3px_0px_var(--kr-shadow)]'
                        : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:-translate-y-0.5 hover:bg-[var(--tier-accent-soft)]'
                    "
                    :style="
                      profileForm.card_theme === tier.key
                        ? { backgroundColor: tier.bg, color: tier.text }
                        : undefined
                    "
                    :aria-pressed="profileForm.card_theme === tier.key"
                    @click="selectTheme(tier.key)"
                  >
                    <img
                      :src="tier.gif"
                      :alt="tier.label"
                      class="h-5 w-5 shrink-0 object-contain"
                    />
                    <span>{{ tier.label }}</span>
                    <Check
                      v-if="profileForm.card_theme === tier.key"
                      class="h-3.5 w-3.5 shrink-0"
                    />
                  </button>
                </div>

                <!-- Live Mini Skin Preview Strip -->
                <div
                  class="card-tier relative mt-3.5 overflow-hidden rounded-[20px] p-4"
                  :class="`card-tier-${profileForm.card_theme}`"
                >
                  <div class="relative z-10 flex items-center justify-between gap-3">
                    <div class="min-w-0">
                      <p
                        class="font-mono text-[10px] font-bold uppercase tracking-widest opacity-80"
                        :class="previewIsDark ? 'text-white/80' : 'text-[#33457A]'"
                      >
                        {{ previewLabel }}
                      </p>
                      <p
                        class="mt-0.5 truncate font-display text-base font-extrabold"
                        :class="previewIsDark ? 'text-[#F5F8FF]' : 'text-[#0B1536]'"
                      >
                        {{ profileForm.username.trim() || user?.username }}
                      </p>
                    </div>
                    <span
                      class="shrink-0 rounded-full border border-[var(--kr-outline)] px-3 py-1 font-mono text-[10px] font-bold uppercase"
                      :class="`foil-spine-${profileForm.card_theme}`"
                    >
                      {{ activeSkinMeta.label }} · {{ activeSkinMeta.edition }}
                    </span>
                  </div>
                </div>
              </div>

              <!-- Profile Error Banner -->
              <div
                v-if="profileError"
                class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] px-4 py-3 text-sm font-semibold text-[var(--kr-crimson)] [overflow-wrap:anywhere]"
                role="alert"
              >
                {{ profileError }}
              </div>

              <!-- Profile Footer Actions -->
              <div class="flex flex-wrap items-center justify-end gap-3 border-t-2 border-dashed border-[var(--kr-outline)]/25 pt-4">
                <button
                  type="button"
                  class="btn-street bg-[var(--kr-surface-soft)] px-5 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--kr-surface-elevated)]"
                  @click="emit('close')"
                >
                  {{ t('profile.cancelEdit') }}
                </button>

                <button
                  type="submit"
                  :disabled="savingProfile"
                  class="btn-street bg-[var(--tier-accent)] px-6 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                >
                  <Loader2 v-if="savingProfile" class="h-4 w-4 animate-spin" />
                  <span>{{ savingProfile ? t('profile.savingProfile') : t('profile.saveProfile') }}</span>
                </button>
              </div>
            </form>

            <!-- TAB 2: SECURITY -->
            <form
              v-else
              class="space-y-5"
              @submit.prevent="submitPassword"
            >
              <!-- Current Password -->
              <div>
                <label
                  for="security-current-pass"
                  class="mb-2 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]"
                >
                  {{ t('profile.currentPassword') }}
                </label>
                <div class="relative">
                  <input
                    id="security-current-pass"
                    v-model="securityForm.currentPassword"
                    :type="showCurrentPass ? 'text' : 'password'"
                    autocomplete="current-password"
                    required
                    class="input-street pr-12"
                  />
                  <button
                    type="button"
                    class="absolute right-3 top-1/2 flex h-8 w-8 -translate-y-1/2 cursor-pointer items-center justify-center rounded-full text-[var(--tier-muted)] transition-colors hover:bg-[var(--tier-accent-soft)] hover:text-[var(--tier-ink)]"
                    :aria-label="togglePasswordAria"
                    @click="showCurrentPass = !showCurrentPass"
                  >
                    <EyeOff v-if="showCurrentPass" class="h-4 w-4" />
                    <Eye v-else class="h-4 w-4" />
                  </button>
                </div>
              </div>

              <!-- New Password -->
              <div>
                <div class="mb-2 flex items-baseline justify-between gap-2">
                  <label
                    for="security-new-pass"
                    class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]"
                  >
                    {{ t('profile.newPassword') }}
                  </label>
                  <span class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                    {{ minCharsHint }}
                  </span>
                </div>
                <div class="relative">
                  <input
                    id="security-new-pass"
                    v-model="securityForm.newPassword"
                    :type="showNewPass ? 'text' : 'password'"
                    autocomplete="new-password"
                    required
                    class="input-street pr-12"
                  />
                  <button
                    type="button"
                    class="absolute right-3 top-1/2 flex h-8 w-8 -translate-y-1/2 cursor-pointer items-center justify-center rounded-full text-[var(--tier-muted)] transition-colors hover:bg-[var(--tier-accent-soft)] hover:text-[var(--tier-ink)]"
                    :aria-label="togglePasswordAria"
                    @click="showNewPass = !showNewPass"
                  >
                    <EyeOff v-if="showNewPass" class="h-4 w-4" />
                    <Eye v-else class="h-4 w-4" />
                  </button>
                </div>
              </div>

              <!-- Confirm New Password -->
              <div>
                <label
                  for="security-confirm-pass"
                  class="mb-2 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]"
                >
                  {{ t('profile.confirmNewPassword') }}
                </label>
                <div class="relative">
                  <input
                    id="security-confirm-pass"
                    v-model="securityForm.confirmPassword"
                    :type="showConfirmPass ? 'text' : 'password'"
                    autocomplete="new-password"
                    required
                    class="input-street pr-12"
                  />
                  <button
                    type="button"
                    class="absolute right-3 top-1/2 flex h-8 w-8 -translate-y-1/2 cursor-pointer items-center justify-center rounded-full text-[var(--tier-muted)] transition-colors hover:bg-[var(--tier-accent-soft)] hover:text-[var(--tier-ink)]"
                    :aria-label="togglePasswordAria"
                    @click="showConfirmPass = !showConfirmPass"
                  >
                    <EyeOff v-if="showConfirmPass" class="h-4 w-4" />
                    <Eye v-else class="h-4 w-4" />
                  </button>
                </div>
              </div>

              <!-- Security Error Banner -->
              <div
                v-if="securityError"
                class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] px-4 py-3 text-sm font-semibold text-[var(--kr-crimson)] [overflow-wrap:anywhere]"
                role="alert"
              >
                {{ securityError }}
              </div>

              <!-- Email Password Reset Option -->
              <div class="space-y-3 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-4">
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

              <!-- Security Footer Actions -->
              <div class="flex flex-wrap items-center justify-end gap-3 border-t-2 border-dashed border-[var(--kr-outline)]/25 pt-4">
                <button
                  type="button"
                  class="btn-street bg-[var(--kr-surface-soft)] px-5 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--kr-surface-elevated)]"
                  @click="emit('close')"
                >
                  {{ t('profile.cancelEdit') }}
                </button>

                <button
                  type="submit"
                  :disabled="savingPassword"
                  class="btn-street bg-[var(--tier-accent)] px-6 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                >
                  <Loader2 v-if="savingPassword" class="h-4 w-4 animate-spin" />
                  <span>{{ savingPassword ? t('profile.updatingPassword') : t('profile.updatePassword') }}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, onUnmounted, reactive, ref, watch } from 'vue';
import {
  Check,
  Eye,
  EyeOff,
  Loader2,
  Lock,
  Mail,
  Trash2,
  Upload,
  User,
  X,
} from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { themeStore } from '@/store/themeStore';
import { toast } from '@/store/toastStore';
import { localeStore, t } from '@/i18n';
import { getRankMeta, getRankTiers } from '@/utils/ranking';
import defaultAvatar from '@/assets/default-profile.png';

const ALLOWED_MIME_TYPES = new Set(['image/jpeg', 'image/png', 'image/webp']);
const MAX_AVATAR_BYTES = 5 * 1024 * 1024;
const ALLOWED_THEMES = ['diamond', 'platinum', 'gold', 'silver', 'bronze', 'dirt'];

const props = defineProps({
  open: {
    type: Boolean,
    default: false,
  },
  user: {
    type: Object,
    default: null,
  },
  initialTab: {
    type: String,
    default: 'profile',
  },
});

const emit = defineEmits(['close', 'user-updated', 'preview-theme']);

const activeTab = ref('profile');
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

const showCurrentPass = ref(false);
const showNewPass = ref(false);
const showConfirmPass = ref(false);

const backdropPressed = ref(false);

const profileForm = reactive({
  username: '',
  bio: '',
  card_theme: 'diamond',
});

const securityForm = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: '',
});

const skinOptions = computed(() => getRankTiers());
const activeSkinMeta = computed(() => getRankMeta(profileForm.card_theme));
const previewIsDark = computed(
  () =>
    themeStore.isDark.value ||
    profileForm.card_theme === 'diamond' ||
    profileForm.card_theme === 'platinum'
);

const avatarSrc = computed(() => {
  const raw = props.user?.avatar_url;
  if (!avatarFailed.value && raw) {
    return resolveMediaUrl(raw) || defaultAvatar;
  }
  return defaultAvatar;
});

const profileTabLabel = computed(() => (localeStore.isRu.value ? 'Профиль' : 'Profile'));
const securityTabLabel = computed(() => (localeStore.isRu.value ? 'Безопасность' : 'Security'));
const avatarDropHint = computed(() =>
  localeStore.isRu.value
    ? 'Перетащи фото сюда или выбери файл'
    : 'Drop an image here or pick a file'
);
const previewLabel = computed(() =>
  localeStore.isRu.value ? 'Превью пасса' : 'Pass Preview'
);
const minCharsHint = computed(() =>
  localeStore.isRu.value ? 'Минимум 8 символов' : 'Min 8 characters'
);
const togglePasswordAria = computed(() =>
  localeStore.isRu.value ? 'Показать или скрыть пароль' : 'Toggle password visibility'
);

function syncFromUser() {
  profileForm.username = props.user?.username || '';
  profileForm.bio = props.user?.bio || '';
  const theme = String(props.user?.card_theme || 'diamond').toLowerCase();
  profileForm.card_theme = ALLOWED_THEMES.includes(theme) ? theme : 'diamond';
  profileError.value = '';
  securityError.value = '';
  resetLinkSentMsg.value = '';
  securityForm.currentPassword = '';
  securityForm.newPassword = '';
  securityForm.confirmPassword = '';
  showCurrentPass.value = false;
  showNewPass.value = false;
  showConfirmPass.value = false;
  avatarFailed.value = false;
}

function switchTab(tab) {
  activeTab.value = tab;
  profileError.value = '';
  securityError.value = '';
}

function selectTheme(themeKey) {
  profileForm.card_theme = themeKey;
  emit('preview-theme', themeKey);
}

function validateImageFile(file) {
  const ru = localeStore.isRu.value;
  const extOk = /\.(jpe?g|png|webp)$/i.test(file.name || '');
  if (!ALLOWED_MIME_TYPES.has(file.type) || !extOk) {
    return ru
      ? 'Поддерживаются только JPEG, PNG и WEBP'
      : 'Only JPEG, PNG, and WEBP formats are supported';
  }
  if (file.size > MAX_AVATAR_BYTES) {
    return ru ? 'Файл больше лимита в 5 МБ' : 'Image exceeds maximum size of 5 MB';
  }
  return '';
}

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
    authStore.updateUser(data);
    emit('user-updated', data);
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
    authStore.updateUser(data);
    emit('user-updated', data);
    toast.info(
      localeStore.isRu.value ? 'Фото профиля удалено' : 'Avatar removed'
    );
  } catch (err) {
    profileError.value = extractApiError(err, t('errors.updateProfile'));
  } finally {
    avatarBusy.value = false;
  }
}

const isAvatarLocked = computed(() => Boolean(props.user?.avatar_locked));
const isBioLocked = computed(() => Boolean(props.user?.bio_locked));

async function submitProfile() {
  if (savingProfile.value) return;
  const ru = localeStore.isRu.value;
  const cleanName = profileForm.username.trim();
  if (cleanName.length < 2 || cleanName.length > 64) {
    profileError.value = ru
      ? 'В имени от 2 до 64 символов'
      : 'Username must be between 2 and 64 characters';
    return;
  }

  const cleanBio = profileForm.bio.trim();
  if (!isBioLocked.value && cleanBio.length > 280) {
    profileError.value = ru
      ? 'В описании максимум 280 символов'
      : 'Bio must be at most 280 characters';
    return;
  }

  savingProfile.value = true;
  profileError.value = '';
  try {
    const payload = {
      username: cleanName,
      card_theme: profileForm.card_theme,
    };
    if (!isBioLocked.value) {
      payload.bio = cleanBio || null;
    }
    const { data } = await api.patch('/auth/profile', payload);
    authStore.updateUser(data);
    emit('user-updated', data);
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
  const ru = localeStore.isRu.value;
  const { currentPassword, newPassword, confirmPassword } = securityForm;

  if (!currentPassword) {
    securityError.value = ru ? 'Введи текущий пароль' : 'Enter your current password';
    return;
  }
  if (newPassword.length < 8) {
    securityError.value = ru
      ? 'В новом пароле минимум 8 символов'
      : 'New password must be at least 8 characters';
    return;
  }
  if (newPassword === currentPassword) {
    securityError.value = ru
      ? 'Новый пароль совпадает со старым — выбери другой'
      : 'New password must be different from the current password';
    return;
  }
  if (newPassword !== confirmPassword) {
    securityError.value = ru ? 'Пароли не совпадают' : 'Passwords do not match';
    return;
  }

  savingPassword.value = true;
  securityError.value = '';
  try {
    const { data } = await api.post('/auth/change-password', {
      current_password: currentPassword,
      new_password: newPassword,
    });
    authStore.setAuth(data.user, data.token);
    emit('user-updated', data.user);
    toast.success(t('toast.passwordChanged'));
    emit('close');
  } catch (err) {
    securityError.value = extractApiError(err, t('errors.changePassword'));
  } finally {
    savingPassword.value = false;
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
  if (e.key === 'Escape' && props.open) {
    emit('close');
  }
}

watch(
  () => props.open,
  (isOpen) => {
    if (typeof window !== 'undefined') {
      if (isOpen) {
        activeTab.value = props.initialTab === 'security' ? 'security' : 'profile';
        syncFromUser();
        document.body.style.overflow = 'hidden';
        window.addEventListener('keydown', onKeydown);
      } else {
        document.body.style.overflow = '';
        window.removeEventListener('keydown', onKeydown);
      }
    }
  }
);

watch(
  () => props.user?.avatar_url,
  () => {
    avatarFailed.value = false;
  }
);

onUnmounted(() => {
  if (typeof window !== 'undefined') {
    document.body.style.overflow = '';
    window.removeEventListener('keydown', onKeydown);
  }
});
</script>
