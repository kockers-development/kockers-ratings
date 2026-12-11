import { reactive } from 'vue';
import { t } from '@/i18n';

let counter = 0;

export const toastStore = reactive({
  items: [],
});

export function pushToast({ type = 'info', title = '', message = '', duration = 3800 }) {
  const id = ++counter;
  toastStore.items.push({ id, type, title, message });

  if (duration > 0) {
    setTimeout(() => {
      dismissToast(id);
    }, duration);
  }
  return id;
}

export function dismissToast(id) {
  const idx = toastStore.items.findIndex((item) => item.id === id);
  if (idx !== -1) {
    toastStore.items.splice(idx, 1);
  }
}

export const toast = {
  success: (message, title) =>
    pushToast({ type: 'success', title: title ?? t('toast.done'), message }),
  error: (message, title) =>
    pushToast({ type: 'error', title: title ?? t('toast.error'), message, duration: 4800 }),
  info: (message, title) =>
    pushToast({ type: 'info', title: title ?? t('toast.info'), message }),
};
