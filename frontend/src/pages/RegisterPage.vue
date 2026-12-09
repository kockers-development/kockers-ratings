<template>
  <section class="mx-auto flex min-h-[78vh] max-w-xl items-center px-5 py-16 sm:px-8">
    <div class="card-zine-deck relative flex w-full flex-row overflow-visible">
      <div
        class="street-tape pointer-events-none absolute -top-2.5 right-14 z-20 h-5 w-24 rotate-3 rounded-full"
        aria-hidden="true"
      />

      <div class="min-w-0 flex-1 p-7 sm:p-9">
        <span class="inline-block rounded-full border border-[#240A07] bg-[#A3D842] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[#240A07]">
          CREATE ACCOUNT
        </span>
        <h1 class="mt-3 font-display text-3xl font-extrabold text-[#240A07]">Sign Up</h1>
        <p class="mt-2 text-sm font-medium leading-relaxed text-[#4E140E]">
          Create your account to rate anything on the 7-criteria scale, add items, and save favorites.
        </p>

        <form class="mt-6 space-y-4" novalidate @submit.prevent="handleSubmit">
          <div>
            <label for="reg-username" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[#240A07]">
              Username
            </label>
            <input
              id="reg-username"
              v-model.trim="username"
              type="text"
              autocomplete="username"
              placeholder="your_username"
              class="input-street"
              required
            />
            <p v-if="errors.username" class="mt-1 font-mono text-xs font-bold text-[#A8362C]">
              {{ errors.username }}
            </p>
          </div>

          <div>
            <label for="reg-email" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[#240A07]">
              Email Address
            </label>
            <input
              id="reg-email"
              v-model.trim="email"
              type="email"
              autocomplete="email"
              placeholder="you@domain.com"
              class="input-street"
              required
            />
            <p v-if="errors.email" class="mt-1 font-mono text-xs font-bold text-[#A8362C]">
              {{ errors.email }}
            </p>
          </div>

          <div>
            <label for="reg-password" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[#240A07]">
              Password
            </label>
            <input
              id="reg-password"
              v-model="password"
              type="password"
              autocomplete="new-password"
              placeholder="At least 8 characters"
              class="input-street"
              required
            />
            <p v-if="errors.password" class="mt-1 font-mono text-xs font-bold text-[#A8362C]">
              {{ errors.password }}
            </p>
          </div>

          <div>
            <label for="reg-confirm" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[#240A07]">
              Confirm Password
            </label>
            <input
              id="reg-confirm"
              v-model="confirmPassword"
              type="password"
              autocomplete="new-password"
              placeholder="Repeat password"
              class="input-street"
              required
            />
            <p v-if="errors.confirmPassword" class="mt-1 font-mono text-xs font-bold text-[#A8362C]">
              {{ errors.confirmPassword }}
            </p>
          </div>

          <label class="flex cursor-pointer items-start gap-2.5 rounded-2xl border-2 border-[#240A07]/20 bg-[#FAF3EE] p-3.5">
            <input
              v-model="agreed"
              type="checkbox"
              class="checkbox-street mt-0.5"
            />
            <span class="text-xs font-medium leading-snug text-[#4E140E]">
              I agree to keep ratings honest and avoid duplicate or spam entries.
            </span>
          </label>
          <p v-if="errors.agreed" class="font-mono text-xs font-bold text-[#A8362C]">
            {{ errors.agreed }}
          </p>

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
            <UserPlus class="h-4 w-4" />
            <span>{{ submitting ? 'Creating Account...' : 'Create Account' }}</span>
          </button>
        </form>

        <p class="mt-6 border-t-2 border-dashed border-[#240A07]/20 pt-4 text-center text-sm font-medium text-[#4E140E]">
          Already have an account?
          <router-link to="/login" class="font-bold text-[#A8362C] hover:underline">
            Sign In
          </router-link>
        </p>
      </div>

      <!-- Vertical Right Foil Spine -->
      <div
        class="foil-sheen foil-spine-diamond relative hidden w-9 shrink-0 flex-col items-center justify-between overflow-hidden rounded-r-[22px] border-l-2 border-[#240A07] py-6 select-none sm:flex"
        aria-hidden="true"
      >
        <span class="font-display text-xs font-extrabold leading-none">K</span>
        <span class="writing-vertical font-mono text-[10px] font-bold uppercase tracking-[0.24em]">
          SIGN // UP
        </span>
      </div>
    </div>
  </section>
</template>

<script setup>
import { reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { UserPlus } from 'lucide-vue-next';
import { extractApiError } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';

const router = useRouter();

const username = ref('');
const email = ref('');
const password = ref('');
const confirmPassword = ref('');
const agreed = ref(true);
const submitting = ref(false);
const serverError = ref('');

const errors = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  agreed: '',
});

async function handleSubmit() {
  errors.username = '';
  errors.email = '';
  errors.password = '';
  errors.confirmPassword = '';
  errors.agreed = '';
  serverError.value = '';

  if (username.value.length < 3) {
    errors.username = 'Username must be at least 3 characters.';
  }
  if (!email.value || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value)) {
    errors.email = 'Enter a valid email address.';
  }
  if (password.value.length < 8) {
    errors.password = 'Password must be at least 8 characters.';
  }
  if (password.value !== confirmPassword.value) {
    errors.confirmPassword = 'Passwords do not match.';
  }
  if (!agreed.value) {
    errors.agreed = 'Please accept the community guideline checkbox.';
  }

  if (
    errors.username ||
    errors.email ||
    errors.password ||
    errors.confirmPassword ||
    errors.agreed
  ) {
    return;
  }

  submitting.value = true;
  try {
    const data = await authStore.register(username.value, email.value, password.value);
    toast.success(`Welcome to Kockers, ${data.user?.username || username.value}!`);
    router.push('/');
  } catch (err) {
    serverError.value = extractApiError(err, 'Registration failed.');
  } finally {
    submitting.value = false;
  }
}
</script>
