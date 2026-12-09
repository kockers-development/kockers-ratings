<template>
  <section class="mx-auto flex min-h-[78vh] max-w-xl items-center px-5 py-16 sm:px-8">
    <div class="card-zine-deck relative flex w-full flex-row overflow-visible">
      <div
        class="street-tape pointer-events-none absolute -top-2.5 left-10 z-20 h-5 w-24 -rotate-3 rounded-full"
        aria-hidden="true"
      />

      <div class="min-w-0 flex-1 p-7 sm:p-9">
        <span class="inline-block rounded-full border border-[#240A07] bg-[#A3D842] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[#240A07]">
          WELCOME BACK
        </span>
        <h1 class="mt-3 font-display text-3xl font-extrabold text-[#240A07]">Sign In</h1>
        <p class="mt-2 text-sm font-medium leading-relaxed text-[#4E140E]">
          Sign in to rate anything, save favorites, and add new items.
        </p>

        <!-- Subtle clickable demo-fill hint -->
        <button
          type="button"
          class="mt-5 flex w-full items-center justify-between gap-2 rounded-2xl border-2 border-dashed border-[#240A07]/45 bg-[#FAF3EE] px-4 py-2.5 text-left transition-colors hover:border-[#240A07] hover:bg-[#A3D842]/30"
          @click="fillDemoCredentials"
        >
          <div class="min-w-0">
            <span class="block font-mono text-[10px] font-bold uppercase tracking-wider text-[#A8362C]">
              QUICK DEMO ACCOUNT (CLICK TO FILL)
            </span>
            <span class="block truncate font-mono text-xs font-bold text-[#240A07]">
              demo@kockers.dev / password123
            </span>
          </div>
          <Sparkles class="h-4 w-4 shrink-0 text-[#240A07]" />
        </button>

        <form class="mt-6 space-y-5" novalidate @submit.prevent="handleSubmit">
          <div>
            <label for="login-email" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[#240A07]">
              Email Address
            </label>
            <input
              id="login-email"
              v-model.trim="email"
              type="email"
              autocomplete="email"
              placeholder="you@domain.com"
              class="input-street"
              required
            />
            <p v-if="errors.email" class="mt-1.5 font-mono text-xs font-bold text-[#A8362C]">
              {{ errors.email }}
            </p>
          </div>

          <div>
            <label for="login-password" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[#240A07]">
              Password
            </label>
            <input
              id="login-password"
              v-model="password"
              type="password"
              autocomplete="current-password"
              placeholder="Minimum 8 characters"
              class="input-street"
              required
            />
            <p v-if="errors.password" class="mt-1.5 font-mono text-xs font-bold text-[#A8362C]">
              {{ errors.password }}
            </p>
          </div>

          <div
            v-if="serverError"
            class="rounded-2xl border-2 border-[#240A07] bg-[#FBE2DF] p-3.5 text-sm font-bold text-[#240A07] [overflow-wrap:anywhere]"
          >
            {{ serverError }}
          </div>

          <button
            type="submit"
            :disabled="submitting"
            class="btn-street w-full bg-[#A3D842] px-6 py-3.5 text-sm text-[#240A07] hover:bg-[#8FC837]"
          >
            <LogIn class="h-4 w-4" />
            <span>{{ submitting ? 'Signing In...' : 'Sign In' }}</span>
          </button>
        </form>

        <p class="mt-6 border-t-2 border-dashed border-[#240A07]/20 pt-4 text-center text-sm font-medium text-[#4E140E]">
          New here?
          <router-link to="/registration" class="font-bold text-[#A8362C] hover:underline">
            Create Account
          </router-link>
        </p>
      </div>

      <!-- Vertical Right Foil Spine -->
      <div
        class="foil-sheen foil-spine-lime relative hidden w-9 shrink-0 flex-col items-center justify-between overflow-hidden rounded-r-[22px] border-l-2 border-[#240A07] py-6 select-none sm:flex"
        aria-hidden="true"
      >
        <span class="font-display text-xs font-extrabold leading-none">K</span>
        <span class="writing-vertical font-mono text-[10px] font-bold uppercase tracking-[0.24em]">
          SIGN // IN
        </span>
      </div>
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
    errors.email = 'Enter a valid email address.';
  }
  if (!password.value || password.value.length < 8) {
    errors.password = 'Password must be at least 8 characters.';
  }
  if (errors.email || errors.password) return;

  submitting.value = true;
  try {
    const data = await authStore.login(email.value, password.value);
    toast.success(`Welcome back, ${data.user?.username || 'critic'}!`);
    const redirectTarget = typeof route.query.redirect === 'string' ? route.query.redirect : '/';
    router.push(redirectTarget);
  } catch (err) {
    serverError.value = extractApiError(err, 'Invalid email or password.');
  } finally {
    submitting.value = false;
  }
}
</script>
