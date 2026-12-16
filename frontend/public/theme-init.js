(function () {
  try {
    var savedTheme = localStorage.getItem('kockers_theme');
    var prefersDark =
      typeof window.matchMedia === 'function' &&
      window.matchMedia('(prefers-color-scheme: dark)').matches;
    var theme =
      savedTheme === 'dark' || savedTheme === 'light'
        ? savedTheme
        : prefersDark
          ? 'dark'
          : 'light';
    var root = document.documentElement;
    root.dataset.theme = theme;
    root.classList.toggle('dark', theme === 'dark');
    root.style.colorScheme = theme;

    var savedLocale = localStorage.getItem('kockers_locale');
    var navLang = (navigator.language || '').toLowerCase();
    var locale =
      savedLocale === 'ru' || savedLocale === 'en'
        ? savedLocale
        : navLang.indexOf('ru') === 0
          ? 'ru'
          : 'en';
    root.lang = locale;
    if (localStorage.getItem('kockers_low_fx') === '1') {
      root.classList.add('low-fx');
    }
  } catch (e) {}
})();
