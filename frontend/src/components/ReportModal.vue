<template>
  <Teleport to="body">
    <Transition name="page-fade">
      <div
        v-if="open"
        class="fixed inset-0 z-[90] flex items-center justify-center bg-[#040818]/65 p-4 backdrop-blur-sm overscroll-contain"
        role="dialog"
        aria-modal="true"
        :aria-label="t('modals.report.title')"
        @click.self="emit('close')"
      >
        <div class="w-full max-w-md rounded-[26px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[8px_8px_0px_var(--kr-shadow)]">
          <div class="flex items-center justify-between gap-3">
            <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
              {{ t('modals.report.title') }}
            </h3>
            <button
              type="button"
              class="btn-street h-9 w-9 shrink-0 bg-[var(--kr-surface-soft)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
              :aria-label="t('common.close')"
              @click="emit('close')"
            >
              <X class="h-4 w-4" />
            </button>
          </div>

          <p v-if="targetLabel" class="mt-1.5 font-mono text-xs font-bold text-[var(--tier-muted)] [overflow-wrap:anywhere]">
            {{ targetLabel }}
          </p>

          <form class="mt-4 space-y-4" @submit.prevent="submitReport">
            <div>
              <label class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                {{ t('modals.report.reasonLabel') }}
              </label>
              <StreetSelect v-model="reason" :options="reasonOptions" :aria-label="t('modals.report.reasonLabel')" />
            </div>

            <div>
              <label class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                {{ t('modals.report.detailsLabel') }}
              </label>
              <textarea
                v-model.trim="details"
                rows="3"
                maxlength="1000"
                :placeholder="t('modals.report.detailsPlaceholder')"
                class="input-street min-h-[96px] rounded-[22px] py-3"
              />
            </div>

            <div class="flex items-center justify-end gap-2.5 pt-2">
              <button
                type="button"
                class="btn-street bg-[var(--kr-surface-soft)] px-4 py-2 text-xs text-[var(--tier-ink)]"
                @click="emit('close')"
              >
                {{ t('modals.report.cancelBtn') }}
              </button>
              <button
                type="submit"
                :disabled="submitting"
                class="btn-street bg-[var(--kr-crimson)] px-5 py-2 text-xs text-white"
              >
                {{ submitting ? t('modals.report.submittingBtn') : t('modals.report.submitBtn') }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue';
import { X } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { toast } from '@/store/toastStore';
import { t } from '@/i18n';
import StreetSelect from '@/components/StreetSelect.vue';
import { useScrollLock } from '@/composables/useScrollLock';

const props = defineProps({
  open: { type: Boolean, default: false },
  targetType: { type: String, required: true },
  targetId: { type: String, required: true },
  targetLabel: { type: String, default: '' },
});

const emit = defineEmits(['close', 'submitted']);

useScrollLock(() => props.open);

const reason = ref('duplicate');
const details = ref('');
const submitting = ref(false);

const reasonOptions = computed(() => [
  { value: 'duplicate', label: t('modals.report.reasons.duplicate') },
  { value: 'broken_cover', label: t('modals.report.reasons.broken_cover') },
  { value: 'spam', label: t('modals.report.reasons.spam') },
  { value: 'abuse', label: t('modals.report.reasons.abuse') },
  { value: 'nsfw', label: t('modals.report.reasons.nsfw') },
  { value: 'other', label: t('modals.report.reasons.other') },
]);

async function submitReport() {
  submitting.value = true;
  try {
    await api.post('/reports', {
      target_type: props.targetType,
      target_id: props.targetId,
      reason: reason.value,
      details: details.value || null,
    });
    toast.success(t('toast.reportSent'));
    details.value = '';
    emit('submitted');
    emit('close');
  } catch (err) {
    toast.error(extractApiError(err, t('modals.report.error')));
  } finally {
    submitting.value = false;
  }
}

function onKeydown(e) {
  if (e.key === 'Escape' && props.open) emit('close');
}

onMounted(() => window.addEventListener('keydown', onKeydown));
onUnmounted(() => window.removeEventListener('keydown', onKeydown));
</script>
