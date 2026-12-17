import { createApp } from 'vue';
import '@fontsource/syne/700.css';
import '@fontsource/syne/800.css';
import '@fontsource/unbounded/700.css';
import '@fontsource/unbounded/800.css';
import '@fontsource/space-grotesk/400.css';
import '@fontsource/space-grotesk/500.css';
import '@fontsource/space-grotesk/700.css';
import '@fontsource/space-mono/400.css';
import '@fontsource/space-mono/700.css';
import './style.css';

import App from './App.vue';
import router from './router';
import {
  isChunkLoadError,
  reportNonFatalError,
  shouldIgnoreGlobalError,
  triggerCrash,
} from './store/crashStore';

const app = createApp(App);

const RENDER_LIFECYCLE_RE = /(render|setup|mount|update|template)/i;

app.config.errorHandler = (err, instance, info) => {
  if (shouldIgnoreGlobalError(err)) return;
  console.error('[kockers] Vue error:', err, info);
  const component = instance?.$options?.name || instance?.$options?.__name || '';
  if (RENDER_LIFECYCLE_RE.test(String(info || '')) || isChunkLoadError(err)) {
    triggerCrash(err, { source: 'vue', component, info });
    return;
  }
  reportNonFatalError(err, { source: 'vue', component, info });
};

router.onError((err) => {
  if (shouldIgnoreGlobalError(err)) return;
  if (isChunkLoadError(err)) {
    triggerCrash(err, { source: 'router' });
    return;
  }
  reportNonFatalError(err, { source: 'router' });
});

if (typeof window !== 'undefined') {
  window.addEventListener('error', (event) => {
    const err = event?.error || (event?.message ? new Error(event.message) : null);
    if (!err || shouldIgnoreGlobalError(err)) return;
    if (isChunkLoadError(err)) {
      triggerCrash(err, { source: 'window.error' });
      return;
    }
    reportNonFatalError(err, { source: 'window.error' });
  });

  window.addEventListener('unhandledrejection', (event) => {
    const reason = event?.reason;
    if (shouldIgnoreGlobalError(reason)) return;
    if (isChunkLoadError(reason)) {
      triggerCrash(reason, { source: 'unhandledrejection' });
      return;
    }
    reportNonFatalError(reason, { source: 'unhandledrejection' });
  });
}

app.use(router);
app.mount('#app');

if ('serviceWorker' in navigator && import.meta.env.PROD) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(() => {});
  });
}
