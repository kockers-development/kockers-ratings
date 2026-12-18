<template>
  <Teleport to="body">
    <Transition name="page-fade">
      <div
        v-if="open"
        class="fixed inset-0 z-[90] flex items-center justify-center bg-[#040818]/65 p-4 backdrop-blur-sm overscroll-contain"
        role="dialog"
        aria-modal="true"
        :aria-label="t('modals.addToCollection.title')"
        @click.self="emit('close')"
      >
        <div class="w-full max-w-md rounded-[26px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[8px_8px_0px_var(--kr-shadow)]">
          <div class="flex items-center justify-between gap-3">
            <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
              {{ t('modals.addToCollection.title') }}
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

          <div v-if="loading" class="py-6 text-center font-mono text-xs text-[var(--tier-muted)]">
            {{ t('modals.addToCollection.loading') }}
          </div>

          <div v-else class="mt-4 space-y-3">
            <div v-if="collections.length" class="max-h-56 space-y-2 overflow-y-auto pr-1">
              <button
                v-for="col in collections"
                :key="col.id"
                type="button"
                class="flex w-full cursor-pointer items-center justify-between gap-2 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-2.5 text-left text-sm font-bold text-[var(--tier-ink)] transition-colors hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                @click="addToExisting(col)"
              >
                <span class="min-w-0 truncate">{{ col.title }}</span>
                <span class="shrink-0 font-mono text-xs opacity-75">
                  {{ col.kind === 'tierlist' ? t('collections.kindTierlist') : t('collections.kindList') }} · {{ col.items_count }}
                </span>
              </button>
            </div>

            <div class="border-t-2 border-dashed border-[var(--kr-outline)]/30 pt-3">
              <p class="mb-2 font-mono text-xs font-bold uppercase text-[var(--tier-muted)]">
                {{ t('modals.addToCollection.createHeader') }}
              </p>
              <div class="flex gap-2">
                <input
                  v-model.trim="newTitle"
                  type="text"
                  maxlength="140"
                  :placeholder="t('modals.addToCollection.placeholder')"
                  class="input-street min-w-0 flex-1"
                  @keydown.enter.prevent="createAndAdd"
                />
                <button
                  type="button"
                  :disabled="!newTitle || creating"
                  class="btn-street bg-[var(--tier-accent)] px-4 py-2 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                  @click="createAndAdd"
                >
                  {{ t('modals.addToCollection.createBtn') }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { onMounted, onUnmounted, ref, watch } from 'vue';
import { X } from 'lucide-vue-next';
import api, { extractApiError } from '@/api/client';
import { toast } from '@/store/toastStore';
import { t } from '@/i18n';
import { safePathSegment } from '@/utils/urlSafety';
import { useScrollLock } from '@/composables/useScrollLock';

const props = defineProps({
  open: { type: Boolean, default: false },
  itemId: { type: String, required: true },
});
const emit = defineEmits(['close']);

useScrollLock(() => props.open);

const loading = ref(false);
const creating = ref(false);
const collections = ref([]);
const newTitle = ref('');

async function loadMine() {
  loading.value = true;
  try {
    const { data } = await api.get('/collections', { params: { mine: true } });
    collections.value = data || [];
  } catch {
    collections.value = [];
  } finally {
    loading.value = false;
  }
}

async function addToExisting(col) {
  try {
    await api.post(`/collections/${safePathSegment(col.id)}/items`, {
      item_id: props.itemId,
      tier_label: col.kind === 'tierlist' ? 'A' : null,
    });
    toast.success(t('toast.itemAddedToCollection', { title: col.title }));
    emit('close');
  } catch (err) {
    toast.error(extractApiError(err, t('modals.addToCollection.addError')));
  }
}

async function createAndAdd() {
  if (!newTitle.value) return;
  creating.value = true;
  try {
    const { data: col } = await api.post('/collections', {
      title: newTitle.value,
      is_public: true,
      kind: 'list',
    });
    await api.post(`/collections/${safePathSegment(col.id)}/items`, { item_id: props.itemId });
    toast.success(t('toast.collectionCreated'));
    newTitle.value = '';
    emit('close');
  } catch (err) {
    toast.error(extractApiError(err, t('modals.addToCollection.createError')));
  } finally {
    creating.value = false;
  }
}

function onKeydown(e) {
  if (e.key === 'Escape' && props.open) emit('close');
}

watch(
  () => props.open,
  (val) => {
    if (val) loadMine();
  }
);

onMounted(() => window.addEventListener('keydown', onKeydown));
onUnmounted(() => window.removeEventListener('keydown', onKeydown));
</script>
