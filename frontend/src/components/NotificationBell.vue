<template>
  <div ref="rootRef" class="relative">
    <button
      type="button"
      class="btn-street relative h-9 w-9 bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
      :aria-label="t('modals.notifications.title')"
      @click="toggleOpen"
    >
      <Bell class="h-4 w-4" />
      <span
        v-if="unreadCount > 0"
        class="absolute -right-1 -top-1 flex h-4 min-w-[16px] items-center justify-center rounded-full border border-[var(--kr-outline)] bg-[var(--kr-crimson)] px-1 font-mono text-[10px] font-bold text-white"
      >
        {{ unreadCount > 9 ? '9+' : unreadCount }}
      </span>
    </button>

    <Teleport to="body">
      <Transition name="dropdown-pop">
        <div
          v-if="open"
          ref="panelRef"
          class="fixed right-4 top-[82px] z-[85] w-[min(92vw,380px)] rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-4 shadow-[6px_6px_0px_var(--kr-shadow)]"
        >
          <div class="mb-3 flex items-center justify-between gap-2 border-b-2 border-dashed border-[var(--kr-outline)]/30 pb-2.5">
            <span class="font-display text-sm font-extrabold uppercase text-[var(--tier-ink)]">
              {{ t('modals.notifications.title') }}
            </span>
            <button
              v-if="unreadCount > 0"
              type="button"
              class="cursor-pointer rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-2.5 py-0.5 font-mono text-[11px] font-bold text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
              @click="markAllRead"
            >
              {{ t('modals.notifications.markAllRead') }}
            </button>
          </div>

          <div v-if="loading" class="py-6 text-center font-mono text-xs text-[var(--tier-muted)]">
            {{ t('modals.notifications.loading') }}
          </div>
          <div
            v-else-if="items.length === 0"
            class="py-6 text-center text-sm font-medium text-[var(--tier-muted)]"
          >
            {{ t('modals.notifications.empty') }}
          </div>
          <div v-else class="max-h-[360px] space-y-2 overflow-y-auto pr-1">
            <button
              v-for="n in items"
              :key="n.id"
              type="button"
              class="flex w-full cursor-pointer items-start gap-2.5 rounded-[20px] border-2 border-[var(--kr-outline)] p-3 text-left transition-colors"
              :class="
                n.is_read
                  ? 'bg-[var(--kr-surface-soft)] opacity-80 hover:opacity-100'
                  : 'bg-[var(--tier-accent-soft)]'
              "
              @click="openNotification(n)"
            >
              <span
                class="mt-1.5 h-2.5 w-2.5 shrink-0 rounded-full border border-[var(--kr-outline)]"
                :class="n.is_read ? 'bg-[var(--tier-muted)]/40' : 'bg-[var(--tier-accent)]'"
              />
              <div class="min-w-0 flex-1">
                <p class="text-xs font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ n.title }}
                </p>
                <p class="mt-0.5 text-xs font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                  {{ n.body }}
                </p>
              </div>
            </button>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, ref, watch } from 'vue';
import { useRouter } from 'vue-router';
import { Bell } from 'lucide-vue-next';
import api from '@/api/client';
import { authStore } from '@/store/authStore';
import { t } from '@/i18n';
import { safePathSegment, sanitizeInternalRedirect } from '@/utils/urlSafety';

const router = useRouter();
const open = ref(false);
const loading = ref(false);
const unreadCount = ref(0);
const items = ref([]);
const rootRef = ref(null);
const panelRef = ref(null);
let pollTimer = null;

async function fetchNotifications(silent = false) {
  if (!authStore.isAuth.value) return;
  if (!silent) loading.value = true;
  try {
    const { data } = await api.get('/notifications');
    unreadCount.value = data.unread_count || 0;
    items.value = data.items || [];
  } catch {
    // Ignore transient network errors in header poll
  } finally {
    if (!silent) loading.value = false;
  }
}

function toggleOpen() {
  open.value = !open.value;
  if (open.value) fetchNotifications();
}

async function openNotification(n) {
  if (!n.is_read) {
    n.is_read = true;
    unreadCount.value = Math.max(0, unreadCount.value - 1);
    api.post(`/notifications/${safePathSegment(n.id)}/read`).catch(() => {});
  }
  open.value = false;
  if (n.link) {
    const safeLink = sanitizeInternalRedirect(n.link, '');
    if (safeLink) router.push(safeLink);
  }
}

async function markAllRead() {
  await api.post('/notifications/read-all').catch(() => {});
  items.value = items.value.map((n) => ({ ...n, is_read: true }));
  unreadCount.value = 0;
}

function onDocClick(e) {
  if (!open.value) return;
  if (rootRef.value?.contains(e.target) || panelRef.value?.contains(e.target)) return;
  open.value = false;
}

function onKeydown(e) {
  if (e.key === 'Escape' && open.value) open.value = false;
}

watch(
  () => authStore.isAuth.value,
  (isAuth) => {
    if (isAuth) fetchNotifications(true);
    else {
      unreadCount.value = 0;
      items.value = [];
    }
  },
  { immediate: true }
);

onMounted(() => {
  document.addEventListener('click', onDocClick);
  window.addEventListener('keydown', onKeydown);
  pollTimer = setInterval(() => fetchNotifications(true), 60000);
});

onUnmounted(() => {
  document.removeEventListener('click', onDocClick);
  window.removeEventListener('keydown', onKeydown);
  if (pollTimer) clearInterval(pollTimer);
});
</script>
