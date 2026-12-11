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
            <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)]">
              {{ t('auth.loginBadge') }}
            </span>
            <h1 class="mt-3 font-display text-3xl font-extrabold text-[var(--tier-ink)]">
              {{ t('auth.loginTitle') }}
            </h1>
            <p class="mt-2 text-sm font-medium leading-relaxed text-[var(--tier-muted)]">
              {{ t('auth.loginSubtitle') }}
            </p>

            <!-- Subtle clickable demo-fill hint -->
            <button
              type="button"
              class="mt-5 flex w-full cursor-pointer items-center justify-between gap-2 rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/50 bg-[var(--kr-surface-soft)] px-4 py-2.5 text-left transition-colors hover:border-[var(--kr-outline)] hover:bg-[var(--tier-accent-soft)]"
              @click="fillDemoCredentials"
            >
              <div class="min-w-0">
                <span class="block font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--kr-crimson)]">
                  {{ t('auth.demoHintLabel') }}
                </span>
                <span class="block truncate font-mono text-xs font-bold text-[var(--tier-ink)]">
                  demo@kockers.dev / password123
                </span>
              </div>
              <Sparkles class="h-4 w-4 shrink-0 text-[var(--tier-ink)]" />
            </button>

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
                <p v-if="errors.password" class="mt-1.5 font-mono text-xs font-bold text-[var(--kr-crimson)]">
                  {{ errors.password }}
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
import { LogIn, Sparkles } from 'lucide-vue-next';
import { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { t } from '@/i18n';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ShaderStreetCanvas from '@/components/fx/ShaderStreetCanvas.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';

const route = useRoute();
const router = useRouter();

const email = ref('');
const password = ref('');
const submitting = ref(false);
const serverError = ref('');

const errors = reactive({
  email: '',
  password: '',
});

function fillDemoCredentials() {
  email.value = 'demo@kockers.dev';
  password.value = 'password123';
  errors.email = '';
  errors.password = '';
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
    const redirectTarget = typeof route.query.redirect === 'string' ? route.query.redirect : '/';
    router.push(redirectTarget);
  } catch (err) {
    serverError.value = extractApiError(err, t('errors.loginFailed'));
  } finally {
    submitting.value = false;
  }
}
</script>
