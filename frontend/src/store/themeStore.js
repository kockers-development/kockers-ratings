import { computed, ref } from 'vue';
import { refreshActiveTheme } from '@/store/colorStore';

const THEME_STORAGE_KEY = 'kockers_theme';

function detectInitialTheme() {
  if (typeof window === 'undefined') return 'light';
  try {
    const saved = localStorage.getItem(THEME_STORAGE_KEY);
    if (saved === 'dark' || saved === 'light') {
      return saved;
    }
  } catch {
    // Ignore storage access errors
  }

  const prefersDark =
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(prefers-color-scheme: dark)').matches;
  return prefersDark ? 'dark' : 'light';
}

function applyThemeToDom(mode) {
  if (typeof document === 'undefined') return;
  const root = document.documentElement;
  root.dataset.theme = mode;
  root.classList.toggle('dark', mode === 'dark');
  root.style.colorScheme = mode;
}

const theme = ref(detectInitialTheme());
applyThemeToDom(theme.value);
refreshActiveTheme();

function setTheme(mode) {
  const next = mode === 'dark' ? 'dark' : 'light';
  theme.value = next;
  if (typeof window !== 'undefined') {
    try {
      localStorage.setItem(THEME_STORAGE_KEY, next);
    } catch {
      // Ignore storage access errors
    }
  }
  applyThemeToDom(next);
  refreshActiveTheme();
}

function toggleTheme() {
  setTheme(theme.value === 'dark' ? 'light' : 'dark');
}

export const themeStore = {
  theme,
  isDark: computed(() => theme.value === 'dark'),
  setTheme,
  toggleTheme,
};
