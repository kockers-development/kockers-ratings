import { reactive } from 'vue';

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
  const idx = toastStore.items.findIndex((t) => t.id === id);
  if (idx !== -1) {
    toastStore.items.splice(idx, 1);
  }
}

export const toast = {
  success: (message, title = 'DONE') => pushToast({ type: 'success', title, message }),
  error: (message, title = 'ERROR') => pushToast({ type: 'error', title, message, duration: 4800 }),
  info: (message, title = 'INFO') => pushToast({ type: 'info', title, message }),
};
