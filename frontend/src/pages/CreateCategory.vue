<template>
  <section class="mx-auto max-w-3xl px-4 py-12 sm:px-6">
    <nav
      class="flex items-center gap-2 font-mono text-xs font-bold uppercase text-[var(--tier-muted)]"
      :aria-label="t('nav.breadcrumb')"
    >
      <router-link to="/categories" class="hover:text-[var(--kr-crimson)] hover:underline">
        {{ t('nav.catalog') }}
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
        {{ t('catalog.newCategoryBadge') }}
      </span>
      <h1 class="mt-2 font-display text-3xl font-extrabold text-[var(--tier-ink)]">
        {{ t('catalog.createCategoryTitle') }}
      </h1>
      <p class="mt-1.5 text-sm font-medium text-[var(--tier-muted)]">
        {{ t('catalog.createCategoryDesc') }}
      </p>

      <form class="mt-6 space-y-6" novalidate @submit.prevent="handleSubmit">
        <!-- Category Name -->
        <div>
          <label for="cat-name" class="mb-1.5 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
            {{ t('catalog.categoryNameLabel') }}
          </label>
          <input
            id="cat-name"
            v-model.trim="name"
            type="text"
            maxlength="60"
            :placeholder="t('catalog.categoryNamePlaceholder')"
            class="input-street"
            required
          />
          <p v-if="fieldError" class="mt-1.5 font-mono text-xs font-bold text-[var(--kr-crimson)]">
            {{ fieldError }}
          </p>
        </div>

        <!-- Rubric Preset Cards -->
        <div>
          <div class="mb-2">
            <span class="block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
              {{ t('rubrics.presetsTitle') }}
            </span>
            <p class="mt-0.5 text-xs font-medium text-[var(--tier-muted)]">
              {{ t('rubrics.presetsHint') }}
            </p>
          </div>

          <div class="grid gap-3 sm:grid-cols-2" role="radiogroup" :aria-label="t('rubrics.presetsTitle')">
            <button
              v-for="preset in rubricPresets"
              :key="preset.id"
              type="button"
              role="radio"
              :aria-checked="rubricPreset === preset.id"
              class="flex min-w-0 cursor-pointer flex-col justify-between gap-2.5 rounded-[24px] border-2 border-[var(--kr-outline)] p-4 text-left transition-all duration-150"
              :class="
                rubricPreset === preset.id
                  ? 'bg-[var(--tier-accent-soft)] shadow-[4px_4px_0px_var(--kr-shadow)] -translate-y-0.5'
                  : 'bg-[var(--kr-surface-soft)] hover:bg-[var(--kr-surface-elevated)]'
              "
              @click="rubricPreset = preset.id"
            >
              <div class="min-w-0">
                <div class="flex items-center justify-between gap-2">
                  <span class="font-display text-base font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                    {{ preset.title }}
                  </span>
                  <span
                    class="shrink-0 rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase"
                    :class="
                      rubricPreset === preset.id
                        ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                        : 'bg-[var(--kr-surface)] text-[var(--tier-ink)]'
                    "
                  >
                    {{ preset.badge }}
                  </span>
                </div>
                <p class="mt-1 text-xs font-medium leading-snug text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                  {{ preset.desc }}
                </p>
              </div>

              <div class="flex flex-wrap gap-1.5 pt-1">
                <span
                  v-for="crit in preset.criteria"
                  :key="crit.key"
                  class="max-w-full truncate rounded-full border border-[var(--kr-outline)]/40 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold text-[var(--tier-ink)]"
                >
                  {{ crit.label }}
                </span>
              </div>
            </button>
          </div>
        </div>

        <!-- Collapsible Rename Criteria Block -->
        <div>
          <button
            type="button"
            class="btn-street bg-[var(--kr-surface-soft)] px-4 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
            :aria-expanded="showRenameCriteria"
            @click="showRenameCriteria = !showRenameCriteria"
          >
            <SlidersHorizontal class="h-3.5 w-3.5 shrink-0" />
            <span>{{ t('rubrics.renameCriteriaToggle') }}</span>
            <ChevronDown
              class="h-3.5 w-3.5 shrink-0 transition-transform duration-150"
              :class="showRenameCriteria ? 'rotate-180' : ''"
            />
          </button>

          <div
            v-if="showRenameCriteria"
            class="mt-3 space-y-3 rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-4 shadow-[3px_3px_0px_var(--kr-shadow)]"
          >
            <p class="text-xs font-medium text-[var(--tier-muted)]">
              {{ t('rubrics.renameCriteriaHint') }}
            </p>
            <div class="grid gap-3 sm:grid-cols-2">
              <div
                v-for="crit in activePresetCriteria"
                :key="crit.key"
                class="min-w-0"
              >
                <label
                  :for="`custom-crit-${crit.key}`"
                  class="mb-1 flex items-center justify-between gap-1 font-mono text-[11px] font-bold uppercase text-[var(--tier-ink)]"
                >
                  <span class="min-w-0 truncate">{{ crit.label }}</span>
                  <span class="shrink-0 text-[10px] text-[var(--tier-muted)]">×{{ crit.weight.toFixed(2) }}</span>
                </label>
                <input
                  :id="`custom-crit-${crit.key}`"
                  v-model="customCriteria[crit.key]"
                  type="text"
                  maxlength="40"
                  :placeholder="t('rubrics.customLabelPlaceholder', { default: crit.label })"
                  class="input-street py-2 text-sm"
                />
              </div>
            </div>
          </div>
        </div>

        <!-- Metadata Template Selector -->
        <div>
          <label for="cat-meta-template" class="mb-1 block font-mono text-xs font-bold uppercase tracking-wider text-[var(--tier-ink)]">
            {{ t('rubrics.metaTemplateLabel') }}
          </label>
          <p class="mb-2 text-xs font-medium text-[var(--tier-muted)]">
            {{ t('rubrics.metaTemplateHint') }}
          </p>
          <StreetSelect
            id="cat-meta-template"
            v-model="metaTemplate"
            :options="metaTemplateOptions"
            :aria-label="t('rubrics.metaTemplateLabel')"
          />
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
            <span>{{ submitting ? t('catalog.creating') : t('catalog.createCategoryBtn') }}</span>
          </button>

          <router-link
            to="/categories"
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
import { computed, reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { ChevronDown, Plus, SlidersHorizontal } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { toast } from '@/store/toastStore';
import { t } from '@/i18n';
import { getMetaTemplateOptions, getRubricPresets } from '@/utils/ranking';
import { safePathSegment } from '@/utils/urlSafety';
import StreetSelect from '@/components/StreetSelect.vue';

const router = useRouter();
const name = ref('');
const rubricPreset = ref('universal');
const metaTemplate = ref('none');
const showRenameCriteria = ref(false);
const customCriteria = reactive({
  quality: '',
  emotion: '',
  idea: '',
  structure: '',
  meaning: '',
  re_experience: '',
  impression: '',
});
const fieldError = ref('');
const serverError = ref('');
const submitting = ref(false);

const rubricPresets = computed(() => getRubricPresets());
const metaTemplateOptions = computed(() => getMetaTemplateOptions());
const activePresetCriteria = computed(() => {
  const found = rubricPresets.value.find((p) => p.id === rubricPreset.value);
  return found ? found.criteria : [];
});

async function handleSubmit() {
  fieldError.value = '';
  serverError.value = '';

  if (name.value.length < 2) {
    fieldError.value = t('catalog.categoryNameMinError');
    return;
  }

  const customPayload = {};
  for (const crit of activePresetCriteria.value) {
    const val = String(customCriteria[crit.key] || '').trim();
    if (val) {
      customPayload[crit.key] = val;
    }
  }

  submitting.value = true;
  try {
    const { data } = await api.post('/categories', {
      name: name.value,
      rubric_preset: rubricPreset.value,
      meta_template: metaTemplate.value,
      custom_criteria: Object.keys(customPayload).length > 0 ? customPayload : null,
    });
    toast.success(t('toast.categoryCreated', { name: data.name }));
    router.push(`/categories/${safePathSegment(data.id)}`);
  } catch (err) {
    serverError.value = extractApiError(err, t('errors.createCategory'));
  } finally {
    submitting.value = false;
  }
}
</script>
