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
            <template v-if="mode === 'forgot'">
              <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)]">
                <KeyRound class="h-3.5 w-3.5 shrink-0" />
                <span>{{ t('auth.forgotPasswordBadge') }}</span>
              </span>
              <h1 class="mt-3 font-display text-3xl font-extrabold text-[var(--tier-ink)]">
                {{ t('auth.forgotPasswordTitle') }}
              </h1>
              <p class="mt-2 text-sm font-medium leading-relaxed text-[var(--tier-muted)]">
                {{ t('auth.forgotPasswordSubtitle') }}
              </p>

              <div v-if="forgotSent" class="mt-6 space-y-5">
                <div class="rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] p-5 shadow-[3px_3px_0px_var(--kr-shadow)]">
                  <div class="flex items-start gap-3">
                    <span class="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] text-[var(--tier-ink)]">
                      <MailCheck class="h-4 w-4" />
                    </span>
                    <p class="min-w-0 flex-1 text-sm font-semibold leading-relaxed text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                      {{ t('auth.forgotPasswordSent') }}
                    </p>
                  </div>
                </div>

                <MagneticWrap class="w-full">
                  <button
                    type="button"
                    class="btn-street w-full bg-[var(--tier-accent)] px-6 py-3.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                    @click="closeForgotMode"
                  >
                    <ArrowLeft class="h-4 w-4 shrink-0" />
                    <span>{{ t('auth.backToSignIn') }}</span>
                  </button>
                </MagneticWrap>
              </div>

              <form v-else class="mt-6 space-y-5" novalidate @submit.prevent="handleForgotSubmit">
                <div>
                  <label for="forgot-email" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                    {{ t('auth.emailLabel') }}
                  </label>
                  <input
                    id="forgot-email"
                    v-model.trim="forgotEmail"
                    type="email"
                    autocomplete="email"
                    :placeholder="t('auth.emailPlaceholder')"
                    class="input-street"
                    required
                  />
                  <p v-if="forgotFieldError" class="mt-1.5 font-mono text-xs font-bold text-[var(--kr-crimson)]">
                    {{ forgotFieldError }}
                  </p>
                </div>

                <div
                  v-if="forgotServerError"
                  class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-3.5 text-sm font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]"
                >
                  {{ forgotServerError }}
                </div>

                <MagneticWrap class="w-full">
                  <button
                    type="submit"
                    :disabled="forgotSubmitting"
                    class="btn-street w-full bg-[var(--tier-accent)] px-6 py-3.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                  >
                    <Mail class="h-4 w-4 shrink-0" />
                    <span>{{ forgotSubmitting ? t('auth.forgotPasswordSending') : t('auth.forgotPasswordBtn') }}</span>
                  </button>
                </MagneticWrap>

                <button
                  type="button"
                  class="btn-street w-full bg-[var(--kr-surface)] px-6 py-3 text-sm text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
                  @click="closeForgotMode"
                >
                  <ArrowLeft class="h-4 w-4 shrink-0" />
                  <span>{{ t('auth.backToSignIn') }}</span>
                </button>
              </form>
            </template>

            <template v-else>
              <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)]">
                {{ t('auth.loginBadge') }}
              </span>
              <h1 class="mt-3 font-display text-3xl font-extrabold text-[var(--tier-ink)]">
                {{ t('auth.loginTitle') }}
              </h1>
              <p class="mt-2 text-sm font-medium leading-relaxed text-[var(--tier-muted)]">
                {{ t('auth.loginSubtitle') }}
              </p>

              <form class="mt-6 space-y-5" novalidate @submit.prevent="handleSubmit">
                <div>
                  <label for="login-email" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                    {{ t('auth.emailLabel') }}
                  </label>
                  <input
                    id="login-email"
                    v-model.trim="email"
                    type="email"
                    autocomplete="email"
                    :placeholder="t('auth.emailPlaceholder')"
                    class="input-street"
                    required
                  />
                  <p v-if="errors.email" class="mt-1.5 font-mono text-xs font-bold text-[var(--kr-crimson)]">
                    {{ errors.email }}
                  </p>
                </div>

                <div>
                  <label for="login-password" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                    {{ t('auth.passwordLabel') }}
                  </label>
                  <input
                    id="login-password"
                    v-model="password"
                    type="password"
                    autocomplete="current-password"
                    :placeholder="t('auth.passwordPlaceholder')"
                    class="input-street"
                    required
                  />
                  <div class="mt-2 flex flex-wrap items-center justify-between gap-2">
                    <p v-if="errors.password" class="font-mono text-xs font-bold text-[var(--kr-crimson)]">
                      {{ errors.password }}
                    </p>
                    <span v-else />
                    <button
                      type="button"
                      class="rounded-full border border-transparent px-3 py-1 font-mono text-xs font-bold text-[var(--kr-crimson)] transition-colors hover:border-[var(--kr-outline)]/40 hover:bg-[var(--tier-accent-soft)] hover:underline"
                      @click="openForgotMode"
                    >
                      {{ t('auth.forgotPasswordLink') }}
                    </button>
                  </div>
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
                    <LogIn class="h-4 w-4" />
                    <span>{{ submitting ? t('auth.signingIn') : t('auth.signInBtn') }}</span>
                  </button>
                </MagneticWrap>
              </form>

              <p class="mt-6 border-t-2 border-dashed border-[var(--kr-outline)]/30 pt-4 text-center text-sm font-medium text-[var(--tier-muted)]">
                {{ t('auth.newHere') }}
                <router-link to="/registration" class="font-bold text-[var(--kr-crimson)] hover:underline">
                  {{ t('auth.createAccountLink') }}
                </router-link>
              </p>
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
              {{ t('auth.loginSpine') }}
            </span>
          </div>
        </div>
      </SpotlightCard>
    </div>
  </section>
</template>

<script setup>
import { reactive, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ArrowLeft, KeyRound, LogIn, Mail, MailCheck } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { t } from '@/i18n';
import { sanitizeInternalRedirect } from '@/utils/urlSafety';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ShaderStreetCanvas from '@/components/fx/ShaderStreetCanvas.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';

const route = useRoute();
const router = useRouter();

const mode = ref('login');
const email = ref('');
const password = ref('');
const submitting = ref(false);
const serverError = ref('');

const forgotEmail = ref('');
const forgotFieldError = ref('');
const forgotServerError = ref('');
const forgotSubmitting = ref(false);
const forgotSent = ref(false);

const errors = reactive({
  email: '',
  password: '',
});

function openForgotMode() {
  forgotEmail.value = email.value || '';
  forgotFieldError.value = '';
  forgotServerError.value = '';
  forgotSent.value = false;
  mode.value = 'forgot';
}

function closeForgotMode() {
  forgotFieldError.value = '';
  forgotServerError.value = '';
  forgotSent.value = false;
  mode.value = 'login';
}

async function handleForgotSubmit() {
  forgotFieldError.value = '';
  forgotServerError.value = '';

  if (!forgotEmail.value || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(forgotEmail.value)) {
    forgotFieldError.value = t('auth.invalidEmail');
    return;
  }

  forgotSubmitting.value = true;
  try {
    await api.post('/auth/forgot-password', { email: forgotEmail.value });
    forgotSent.value = true;
  } catch (err) {
    forgotServerError.value = extractApiError(err, t('errors.forgotPasswordFailed'));
  } finally {
    forgotSubmitting.value = false;
  }
}

async function handleSubmit() {
  errors.email = '';
  errors.password = '';
  serverError.value = '';

  if (!email.value || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)) {
    errors.email = t('auth.invalidEmail');
  }
  if (!password.value || password.value.length < 8) {
    errors.password = t('auth.passwordTooShort');
  }
  if (errors.email || errors.password) return;

  submitting.value = true;
  try {
    const data = await authStore.login(email.value, password.value);
    toast.success(t('toast.signedInWelcome', { name: data.user?.username || t('common.anonymous') }));
    const redirectTarget = sanitizeInternalRedirect(route.query.redirect, '/');
    router.push(redirectTarget);
  } catch (err) {
    serverError.value = extractApiError(err, t('errors.loginFailed'));
  } finally {
    submitting.value = false;
  }
}
</script>
