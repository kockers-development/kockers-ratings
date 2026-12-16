<template>
  <section class="mx-auto max-w-2xl px-4 py-12 sm:px-6">
    <nav
      class="flex flex-wrap items-center gap-2 font-mono text-xs font-bold uppercase text-[var(--tier-muted)]"
      :aria-label="t('nav.breadcrumb')"
    >
      <router-link to="/categories" class="hover:text-[var(--kr-crimson)] hover:underline">
        {{ t('nav.catalog') }}
      </router-link>
      <span>/</span>
      <router-link :to="`/categories/${safePathSegment(categoryId)}`" class="max-w-full [overflow-wrap:anywhere] hover:text-[var(--kr-crimson)] hover:underline">
        {{ categoryName ? translateSeededName(categoryName) : t('catalog.categoryFallback') }}
      </router-link>
      <span>/</span>
      <span>{{ t('catalog.createCatBreadcrumb') }}</span>
    </nav>

    <div class="card-poster relative mt-4 overflow-visible p-6 sm:p-8">
      <div
        class="street-tape pointer-events-none absolute -top-2.5 right-8 z-20 h-5 w-20 rotate-2 rounded-full"
        aria-hidden="true"
      />

      <span class="inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase text-[var(--tier-contrast-ink)]">
        {{ t('catalog.newSubcategoryBadge') }}
      </span>
      <h1 class="mt-2 font-display text-3xl font-extrabold text-[var(--tier-ink)]">
        {{ t('catalog.createSubcategoryTitle') }}
      </h1>
      <p class="mt-1.5 text-sm font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
        {{ t('catalog.addingInside') }}
        <strong class="text-[var(--tier-ink)]">
          {{ categoryName ? translateSeededName(categoryName) : t('catalog.selectedCategory') }}
        </strong>.
      </p>

      <form class="mt-6 space-y-5" novalidate @submit.prevent="handleSubmit">
        <div>
          <label for="subcat-name" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
            {{ t('catalog.subcategoryNameLabel') }}
          </label>
          <input
            id="subcat-name"
            v-model.trim="name"
            type="text"
            maxlength="60"
            :placeholder="t('catalog.subcategoryNamePlaceholder')"
            class="input-street"
            required
          />
          <p v-if="fieldError" class="mt-1.5 font-mono text-xs font-bold text-[var(--kr-crimson)]">
            {{ fieldError }}
          </p>
        </div>

        <div
          v-if="serverError"
          class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-3.5 text-sm font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]"
        >
          {{ serverError }}
        </div>

        <div class="flex flex-wrap items-center gap-3 pt-2">
          <button
            type="submit"
            :disabled="submitting"
            class="btn-street bg-[var(--tier-accent)] px-6 py-3 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
          >
            <Plus class="h-4 w-4" />
            <span>{{ submitting ? t('catalog.creating') : t('catalog.createSubcategoryBtn') }}</span>
          </button>

          <router-link
            :to="`/categories/${safePathSegment(categoryId)}`"
            class="btn-street bg-[var(--kr-surface)] px-5 py-3 text-sm text-[var(--tier-ink)] hover:bg-[var(--kr-surface-soft)]"
          >
            {{ t('common.cancel') }}
          </router-link>
        </div>
      </form>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { Plus } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { toast } from '@/store/toastStore';
import { t, translateSeededName } from '@/i18n';
import { safePathSegment } from '@/utils/urlSafety';

const route = useRoute();
const router = useRouter();
const categoryId = computed(() => String(route.params.category_id ?? '').trim());

const categoryName = ref('');
const name = ref('');
const fieldError = ref('');
const serverError = ref('');
const submitting = ref(false);

onMounted(async () => {
  try {
    const { data } = await api.get(`/categories/${safePathSegment(categoryId.value)}`);
    categoryName.value = data?.name || '';
  } catch {
    categoryName.value = '';
  }
});

async function handleSubmit() {
  fieldError.value = '';
  serverError.value = '';

  if (name.value.length < 2) {
    fieldError.value = t('catalog.subcategoryNameMinError');
    return;
  }

  submitting.value = true;
  try {
    const { data } = await api.post('/subcategories', {
      name: name.value,
      category_id: categoryId.value,
    });
    toast.success(t('toast.subcategoryCreated', { name: data.name }));
    router.push(`/categories/${safePathSegment(categoryId.value)}/${safePathSegment(data.id)}`);
  } catch (err) {
    serverError.value = extractApiError(err, t('errors.createSubcategory'));
  } finally {
    submitting.value = false;
  }
}
</script>
