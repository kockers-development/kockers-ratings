<template>
  <Teleport to="body">
    <div
      v-if="open"
      class="fixed inset-0 z-[95] flex items-center justify-center bg-[#040818]/65 p-4 backdrop-blur-sm overscroll-contain"
      role="dialog"
      aria-modal="true"
      :aria-label="resolvedTitle"
      @click.self="handleCancel"
    >
      <div
        class="card-poster w-full max-w-md rounded-[24px] p-6 sm:p-7 shadow-[var(--kr-shadow)]"
        @click.stop
      >
        <div class="flex items-start gap-4">
          <div
            class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border-2 border-[var(--kr-outline)]"
            :class="
              danger
                ? 'bg-[var(--kr-danger-bg)] text-[var(--kr-crimson-ink)]'
                : 'bg-[var(--tier-accent-soft)] text-[var(--tier-ink)]'
            "
            aria-hidden="true"
          >
            <AlertTriangle v-if="danger" class="h-5 w-5" />
            <CheckCircle2 v-else class="h-5 w-5" />
          </div>

          <div class="min-w-0 flex-1">
            <h2
              class="font-display text-xl font-black tracking-tight text-[var(--tier-ink)]"
              style="overflow-wrap: anywhere"
            >
              {{ resolvedTitle }}
            </h2>
            <p
              v-if="message"
              class="mt-2 font-sans text-sm leading-relaxed text-[var(--tier-muted)]"
              style="overflow-wrap: anywhere"
            >
              {{ message }}
            </p>
          </div>
        </div>

        <div class="mt-6 flex flex-col-reverse gap-3 sm:flex-row sm:items-center sm:justify-end">
          <button
            type="button"
            class="btn-street rounded-full bg-[var(--kr-surface)] px-5 py-2.5 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
            :disabled="loading"
            @click="handleCancel"
          >
            {{ cancelLabel || t('common.cancel') }}
          </button>

          <button
            type="button"
            class="btn-street rounded-full px-5 py-2.5 text-xs"
            :class="
              danger
                ? 'bg-[var(--kr-crimson)] text-white hover:opacity-90'
                : 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]'
            "
            :disabled="loading"
            @click="emit('confirm')"
          >
            <Loader2 v-if="loading" class="h-3.5 w-3.5 animate-spin" />
            {{ loading ? t('common.loading') : (confirmLabel || t('common.confirm')) }}
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { computed, onMounted, onUnmounted } from 'vue'
import { AlertTriangle, CheckCircle2, Loader2 } from 'lucide-vue-next'
import { t } from '@/i18n'
import { useScrollLock } from '@/composables/useScrollLock'

const props = defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, default: '' },
  message: { type: String, default: '' },
  confirmLabel: { type: String, default: '' },
  cancelLabel: { type: String, default: '' },
  danger: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
})

const emit = defineEmits(['confirm', 'cancel'])

useScrollLock(() => props.open)

const resolvedTitle = computed(() => props.title || t('common.confirmTitle'))

function handleCancel() {
  if (props.loading) return
  emit('cancel')
}

function handleKeydown(event) {
  if (event.key === 'Escape' && props.open && !props.loading) {
    emit('cancel')
  }
}

onMounted(() => {
  window.addEventListener('keydown', handleKeydown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown)
})
</script>
