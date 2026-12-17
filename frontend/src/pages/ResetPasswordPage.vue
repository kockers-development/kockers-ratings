<template>
  <section class="relative overflow-hidden">
    <ShaderStreetCanvas
      :intensity="0.72"
      :speed="0.38"
      class="z-0"
    />
    <div class="poster-crop-mark left-4 top-4 z-10" aria-hidden="true" />
    <div class="poster-crop-mark bottom-4 right-4 z-10" aria-hidden="true" />
    <div class="relative z-10 mx-auto flex min-h-[78vh] max-w-xl items-center px-5 py-16 sm:px-8">
      <SpotlightCard
        clip-class="rounded-[24px]"
        class="card-zine-deck relative flex w-full flex-row overflow-visible"
      >
        <div
          class="street-tape pointer-events-none absolute -top-2.5 left-10 z-20 h-5 w-24 -rotate-3 rounded-full"
          aria-hidden="true"
        />

        <div class="relative z-10 flex min-w-0 flex-1 flex-row overflow-hidden rounded-[22px]">
          <div class="relative min-w-0 flex-1 p-7 sm:p-9">
            <template v-if="succeeded">
              <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)]">
                <CheckCircle2 class="h-3.5 w-3.5 shrink-0" />
                <span>{{ t('auth.resetPasswordBadge') }}</span>
              </span>
              <h1 class="mt-3 font-display text-3xl font-extrabold text-[var(--tier-ink)]">
                {{ t('auth.resetPasswordSuccessTitle') }}
              </h1>
              <div class="mt-5 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] p-5 shadow-[3px_3px_0px_var(--kr-shadow)]">
                <p class="text-sm font-semibold leading-relaxed text-[var(--tier-ink)]">
                  {{ t('auth.resetPasswordSuccessDesc') }}
                </p>
              </div>
              <MagneticWrap class="mt-6 w-full">
                <router-link
                  to="/login"
                  class="btn-street w-full bg-[var(--tier-accent)] px-6 py-3.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                >
                  <LogIn class="h-4 w-4 shrink-0" />
                  <span>{{ t('auth.signInWithNewPasswordBtn') }}</span>
                </router-link>
              </MagneticWrap>
            </template>

            <template v-else>
              <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)]">
                <KeyRound class="h-3.5 w-3.5 shrink-0" />
                <span>{{ t('auth.resetPasswordBadge') }}</span>
              </span>
              <h1 class="mt-3 font-display text-3xl font-extrabold text-[var(--tier-ink)]">
                {{ t('auth.resetPasswordTitle') }}
              </h1>
              <p class="mt-2 text-sm font-medium leading-relaxed text-[var(--tier-muted)]">
                {{ t('auth.resetPasswordSubtitle') }}
              </p>

              <div v-if="!resetToken" class="mt-6 space-y-5">
                <div class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-4 text-sm font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ t('auth.resetTokenMissing') }}
                </div>
                <router-link
                  to="/login"
                  class="btn-street w-full bg-[var(--tier-accent)] px-6 py-3.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                >
                  <ArrowLeft class="h-4 w-4 shrink-0" />
                  <span>{{ t('auth.goToSignInBtn') }}</span>
                </router-link>
              </div>

              <form v-else class="mt-6 space-y-5" novalidate @submit.prevent="handleSubmit">
                <div>
                  <label for="reset-new-password" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                    {{ t('auth.newPasswordLabel') }}
                  </label>
                  <div class="relative">
                    <input
                      id="reset-new-password"
                      v-model="newPassword"
                      :type="showNewPass ? 'text' : 'password'"
                      autocomplete="new-password"
                      :placeholder="t('auth.newPasswordPlaceholder')"
                      class="input-street pr-12"
                      required
                    />
                    <button
                      type="button"
                      class="absolute right-3 top-1/2 flex h-8 w-8 -translate-y-1/2 items-center justify-center rounded-full text-[var(--tier-muted)] transition-colors hover:bg-[var(--tier-accent-soft)] hover:text-[var(--tier-ink)]"
                      :aria-label="t('auth.newPasswordLabel')"
                      @click="showNewPass = !showNewPass"
                    >
                      <EyeOff v-if="showNewPass" class="h-4 w-4" />
                      <Eye v-else class="h-4 w-4" />
                    </button>
                  </div>
                  <p v-if="errors.newPassword" class="mt-1.5 font-mono text-xs font-bold text-[var(--kr-crimson)]">
                    {{ errors.newPassword }}
                  </p>
                </div>

                <div>
                  <label for="reset-repeat-password" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                    {{ t('auth.repeatPasswordLabel') }}
                  </label>
                  <div class="relative">
                    <input
                      id="reset-repeat-password"
                      v-model="confirmPassword"
                      :type="showConfirmPass ? 'text' : 'password'"
                      autocomplete="new-password"
                      :placeholder="t('auth.repeatPasswordPlaceholder')"
                      class="input-street pr-12"
                      required
                    />
                    <button
                      type="button"
                      class="absolute right-3 top-1/2 flex h-8 w-8 -translate-y-1/2 items-center justify-center rounded-full text-[var(--tier-muted)] transition-colors hover:bg-[var(--tier-accent-soft)] hover:text-[var(--tier-ink)]"
                      :aria-label="t('auth.repeatPasswordLabel')"
                      @click="showConfirmPass = !showConfirmPass"
                    >
                      <EyeOff v-if="showConfirmPass" class="h-4 w-4" />
                      <Eye v-else class="h-4 w-4" />
                    </button>
                  </div>
                  <p v-if="errors.confirmPassword" class="mt-1.5 font-mono text-xs font-bold text-[var(--kr-crimson)]">
                    {{ errors.confirmPassword }}
                  </p>
                </div>

                <div
                  v-if="serverError"
                  class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-3.5 text-sm font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]"
                >
                  {{ serverError }}
                </div>

                <MagneticWrap class="w-full">
                  <button
                    type="submit"
                    :disabled="submitting"
                    class="btn-street w-full bg-[var(--tier-accent)] px-6 py-3.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                  >
                    <KeyRound class="h-4 w-4 shrink-0" />
                    <span>{{ submitting ? t('auth.resettingPassword') : t('auth.resetPasswordBtn') }}</span>
                  </button>
                </MagneticWrap>
              </form>
            </template>
          </div>

          <!-- Hairline Divider (separate from rounded container) -->
          <div
            class="hidden w-[2px] shrink-0 bg-[var(--kr-outline)] sm:block"
            aria-hidden="true"
          />

          <!-- Vertical Right Foil Spine -->
          <div
            class="foil-sheen foil-spine-lime relative hidden w-9 shrink-0 flex-col items-center justify-between overflow-hidden py-6 select-none sm:flex"
            aria-hidden="true"
          >
            <span class="font-display text-xs font-extrabold leading-none">K</span>
            <span class="writing-vertical font-mono text-[10px] font-bold uppercase tracking-[0.24em]">
              {{ t('auth.resetSpine') }}
            </span>
          </div>
        </div>
      </SpotlightCard>
    </div>
  </section>
</template>

<script setup>
import { computed, reactive, ref } from 'vue';
import { useRoute } from 'vue-router';
import { ArrowLeft, CheckCircle2, Eye, EyeOff, KeyRound, LogIn } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { t } from '@/i18n';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ShaderStreetCanvas from '@/components/fx/ShaderStreetCanvas.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';

const route = useRoute();

const resetToken = computed(() => {
  const raw = route.query.token;
  const val = Array.isArray(raw) ? raw[0] : raw;
  return typeof val === 'string' ? val.trim() : '';
});

const newPassword = ref('');
const confirmPassword = ref('');
const showNewPass = ref(false);
const showConfirmPass = ref(false);
const submitting = ref(false);
const serverError = ref('');
const succeeded = ref(false);

const errors = reactive({
  newPassword: '',
  confirmPassword: '',
});

async function handleSubmit() {
  errors.newPassword = '';
  errors.confirmPassword = '';
  serverError.value = '';

  if (newPassword.value.length < 8) {
    errors.newPassword = t('auth.passwordTooShort');
  }
  if (newPassword.value !== confirmPassword.value) {
    errors.confirmPassword = t('auth.passwordsMismatch');
  }
  if (errors.newPassword || errors.confirmPassword) return;

  submitting.value = true;
  try {
    await api.post('/auth/reset-password', {
      token: resetToken.value,
      new_password: newPassword.value,
    });
    if (authStore.isAuth.value) {
      authStore.clearSession({ broadcast: true });
    }
    succeeded.value = true;
  } catch (err) {
    serverError.value = extractApiError(err, t('errors.resetPasswordFailed'));
  } finally {
    submitting.value = false;
  }
}
</script>
