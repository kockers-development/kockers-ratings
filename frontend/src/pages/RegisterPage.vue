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
          class="street-tape pointer-events-none absolute -top-2.5 right-14 z-20 h-5 w-24 rotate-3 rounded-full"
          aria-hidden="true"
        />

        <div class="relative z-10 flex min-w-0 flex-1 flex-row overflow-hidden rounded-[22px]">
          <div class="relative min-w-0 flex-1 p-7 sm:p-9">
            <template v-if="pendingApproval">
              <span class="sticker-diecut-sm inline-flex items-center gap-1.5 rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)]">
                <Clock class="h-3.5 w-3.5 shrink-0" />
                <span>{{ t('auth.pendingApprovalBadge') }}</span>
              </span>
              <h1 class="mt-3 font-display text-3xl font-extrabold text-[var(--tier-ink)]">
                {{ t('auth.pendingApprovalTitle') }}
              </h1>
              <div class="mt-5 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] p-5 shadow-[3px_3px_0px_var(--kr-shadow)]">
                <div class="flex items-start gap-3">
                  <span class="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] text-[var(--tier-ink)]">
                    <MailCheck class="h-4 w-4" />
                  </span>
                  <p class="min-w-0 flex-1 text-sm font-semibold leading-relaxed text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                    {{ t('auth.pendingApprovalDesc', { email: pendingEmail }) }}
                  </p>
                </div>
              </div>
              <MagneticWrap class="mt-6 w-full">
                <router-link
                  to="/login"
                  class="btn-street w-full bg-[var(--tier-accent)] px-6 py-3.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                >
                  <ArrowRight class="h-4 w-4 shrink-0" />
                  <span>{{ t('auth.goToSignInBtn') }}</span>
                </router-link>
              </MagneticWrap>
            </template>

            <template v-else>
              <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)]">
                {{ t('auth.registerBadge') }}
              </span>
              <h1 class="mt-3 font-display text-3xl font-extrabold text-[var(--tier-ink)]">
                {{ t('auth.registerTitle') }}
              </h1>
              <p class="mt-2 text-sm font-medium leading-relaxed text-[var(--tier-muted)]">
                {{ t('auth.registerSubtitle') }}
              </p>

              <form class="mt-6 space-y-4" novalidate @submit.prevent="handleSubmit">
                <div>
                  <label for="reg-username" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                    {{ t('auth.usernameLabel') }}
                  </label>
                  <input
                    id="reg-username"
                    v-model.trim="username"
                    type="text"
                    autocomplete="username"
                    :placeholder="t('auth.usernamePlaceholder')"
                    class="input-street"
                    required
                  />
                  <p v-if="errors.username" class="mt-1 font-mono text-xs font-bold text-[var(--kr-crimson)]">
                    {{ errors.username }}
                  </p>
                </div>

                <div>
                  <label for="reg-email" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                    {{ t('auth.emailLabel') }}
                  </label>
                  <input
                    id="reg-email"
                    v-model.trim="email"
                    type="email"
                    autocomplete="email"
                    :placeholder="t('auth.emailPlaceholder')"
                    class="input-street"
                    required
                  />
                  <p v-if="errors.email" class="mt-1 font-mono text-xs font-bold text-[var(--kr-crimson)]">
                    {{ errors.email }}
                  </p>
                </div>

                <div>
                  <label for="reg-password" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                    {{ t('auth.passwordLabel') }}
                  </label>
                  <input
                    id="reg-password"
                    v-model="password"
                    type="password"
                    autocomplete="new-password"
                    :placeholder="t('auth.passwordPlaceholder')"
                    class="input-street"
                    required
                  />
                  <p v-if="errors.password" class="mt-1 font-mono text-xs font-bold text-[var(--kr-crimson)]">
                    {{ errors.password }}
                  </p>
                </div>

                <div>
                  <label for="reg-confirm" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                    {{ t('auth.confirmPasswordLabel') }}
                  </label>
                  <input
                    id="reg-confirm"
                    v-model="confirmPassword"
                    type="password"
                    autocomplete="new-password"
                    :placeholder="t('auth.confirmPasswordPlaceholder')"
                    class="input-street"
                    required
                  />
                  <p v-if="errors.confirmPassword" class="mt-1 font-mono text-xs font-bold text-[var(--kr-crimson)]">
                    {{ errors.confirmPassword }}
                  </p>
                </div>

                <div>
                  <div class="mb-1.5 flex flex-wrap items-baseline justify-between gap-2">
                    <label for="reg-reason" class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
                      {{ t('auth.registrationReasonLabel') }}
                    </label>
                    <span
                      class="font-mono text-[11px] font-bold tabular-nums"
                      :class="registrationReason.trim().length > 1000 ? 'text-[var(--kr-crimson)]' : 'text-[var(--tier-muted)]'"
                    >
                      {{ registrationReason.length }}/1000
                    </span>
                  </div>
                  <textarea
                    id="reg-reason"
                    v-model="registrationReason"
                    rows="4"
                    minlength="10"
                    maxlength="1000"
                    :placeholder="t('auth.registrationReasonPlaceholder')"
                    class="input-street min-h-[112px] resize-y rounded-[22px]"
                    required
                  />
                  <div class="mt-1 flex flex-wrap items-center justify-between gap-2">
                    <p v-if="errors.registrationReason" class="font-mono text-xs font-bold text-[var(--kr-crimson)]">
                      {{ errors.registrationReason }}
                    </p>
                    <p v-else class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                      {{ t('auth.registrationReasonHint') }}
                    </p>
                  </div>
                </div>

                <label class="flex cursor-pointer items-start gap-2.5 rounded-[20px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] p-3.5">
                  <input
                    v-model="agreed"
                    type="checkbox"
                    class="checkbox-street mt-0.5"
                  />
                  <span class="text-xs font-medium leading-snug text-[var(--tier-muted)]">
                    {{ t('auth.agreeLabel') }}
                  </span>
                </label>
                <p v-if="errors.agreed" class="font-mono text-xs font-bold text-[var(--kr-crimson)]">
                  {{ errors.agreed }}
                </p>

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
                    <UserPlus class="h-4 w-4" />
                    <span>{{ submitting ? t('auth.creatingAccount') : t('auth.signUpBtn') }}</span>
                  </button>
                </MagneticWrap>
              </form>

              <p class="mt-6 border-t-2 border-dashed border-[var(--kr-outline)]/30 pt-4 text-center text-sm font-medium text-[var(--tier-muted)]">
                {{ t('auth.alreadyHaveAccount') }}
                <router-link to="/login" class="font-bold text-[var(--kr-crimson)] hover:underline">
                  {{ t('auth.signInLink') }}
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
              {{ t('auth.registerSpine') }}
            </span>
          </div>
        </div>
      </SpotlightCard>
    </div>
  </section>
</template>

<script setup>
import { reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { ArrowRight, Clock, MailCheck, UserPlus } from 'lucide-vue-next';
import { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { t } from '@/i18n';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ShaderStreetCanvas from '@/components/fx/ShaderStreetCanvas.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';

const router = useRouter();

const username = ref('');
const email = ref('');
const password = ref('');
const confirmPassword = ref('');
const registrationReason = ref('');
const agreed = ref(true);
const submitting = ref(false);
const serverError = ref('');
const pendingApproval = ref(false);
const pendingEmail = ref('');

const errors = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  registrationReason: '',
  agreed: '',
});

async function handleSubmit() {
  errors.username = '';
  errors.email = '';
  errors.password = '';
  errors.confirmPassword = '';
  errors.registrationReason = '';
  errors.agreed = '';
  serverError.value = '';

  const trimmedReason = registrationReason.value.trim();

  if (username.value.length < 3) {
    errors.username = t('auth.usernameTooShort');
  }
  if (!email.value || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)) {
    errors.email = t('auth.invalidEmail');
  }
  if (password.value.length < 8) {
    errors.password = t('auth.passwordTooShort');
  }
  if (password.value !== confirmPassword.value) {
    errors.confirmPassword = t('auth.passwordsMismatch');
  }
  if (trimmedReason.length < 10) {
    errors.registrationReason = t('auth.registrationReasonTooShort');
  } else if (trimmedReason.length > 1000) {
    errors.registrationReason = t('auth.registrationReasonTooLong');
  }
  if (!agreed.value) {
    errors.agreed = t('auth.mustAgree');
  }

  if (
    errors.username ||
    errors.email ||
    errors.password ||
    errors.confirmPassword ||
    errors.registrationReason ||
    errors.agreed
  ) {
    return;
  }

  submitting.value = true;
  try {
    const data = await authStore.register(
      username.value,
      email.value,
      password.value,
      trimmedReason
    );
    if (data?.pendingApproval) {
      pendingEmail.value = data.email || email.value;
      pendingApproval.value = true;
      return;
    }
    toast.success(t('toast.welcomeJoined', { name: data.user?.username || username.value }));
    router.push('/');
  } catch (err) {
    serverError.value = extractApiError(err, t('errors.registerFailed'));
  } finally {
    submitting.value = false;
  }
}
</script>
