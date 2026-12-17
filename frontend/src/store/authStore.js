import { computed, reactive } from 'vue';
import api, {
  performSilentRefresh,
  setAccessToken,
  setTokenRefreshedHandler,
  setUnauthorizedHandler,
} from '@/api/client';
import { setLowFxMode } from '@/composables/usePerformanceTier';

const AUTH_SYNC_KEY = 'kockers_auth_sync';
const REFRESH_INTERVAL_MS = 20 * 60 * 1000;

const state = reactive({
  user: null,
  token: null,
  initialized: false,
  loading: false,
});

let refreshTimer = null;
let initPromise = null;

function broadcastAuthSync(type) {
  if (typeof window === 'undefined') return;
  try {
    window.localStorage.setItem(
      AUTH_SYNC_KEY,
      JSON.stringify({ type, ts: Date.now() })
    );
  } catch {
    // Ignore storage access errors (private mode / quota)
  }
}

function scheduleRefresh() {
  if (refreshTimer) clearInterval(refreshTimer);
  if (!state.token) return;
  // Refresh short-lived access token every 20 minutes while session stays open
  refreshTimer = setInterval(async () => {
    if (!state.token) return;
    try {
      await refresh();
    } catch {
      // Ignore silent refresh failure; 401 handled cleanly when user acts
    }
  }, REFRESH_INTERVAL_MS);
}

function setSession(user, token) {
  const cleanToken = token || null;
  state.user = user || null;
  state.token = cleanToken;
  setAccessToken(cleanToken);
  if (user && typeof user.low_fx_mode === 'boolean') {
    setLowFxMode(user.low_fx_mode);
  }
  if (cleanToken) {
    scheduleRefresh();
  } else if (refreshTimer) {
    clearInterval(refreshTimer);
    refreshTimer = null;
  }
}

function setAuth(user, token) {
  setSession(user, token);
  state.initialized = true;
}

function updateUser(user) {
  state.user = user || null;
  if (user && typeof user.low_fx_mode === 'boolean') {
    setLowFxMode(user.low_fx_mode);
  }
}

function clearSession({ broadcast = false } = {}) {
  setSession(null, null);
  if (broadcast) {
    broadcastAuthSync('logout');
  }
}

setUnauthorizedHandler(() => clearSession({ broadcast: false }));
setTokenRefreshedHandler((user, token) => {
  setSession(user, token);
  state.initialized = true;
});

async function init() {
  if (state.initialized) return;
  if (initPromise) return initPromise;

  initPromise = (async () => {
    if (typeof window !== 'undefined') {
      try {
        window.localStorage.removeItem('access_token');
      } catch {
        // Ignore storage access errors
      }
    }

    state.loading = true;
    try {
      const data = await performSilentRefresh();
      setSession(data.user, data.token);
    } catch {
      clearSession({ broadcast: false });
    } finally {
      state.loading = false;
      state.initialized = true;
      initPromise = null;
    }
  })();

  return initPromise;
}

async function login(email, password) {
  state.loading = true;
  try {
    const { data } = await api.post('/auth/login', { email, password });
    setSession(data.user, data.token);
    state.initialized = true;
    broadcastAuthSync('login');
    return data;
  } finally {
    state.loading = false;
  }
}

async function register(username, email, password, registrationReason) {
  state.loading = true;
  try {
    const response = await api.post('/auth/register', {
      username,
      email,
      password,
      registration_reason: registrationReason,
    });
    const data = response?.data || {};
    if (data?.status === 'pending_approval' || (response?.status === 202 && !data?.token) || !data?.token) {
      return {
        pendingApproval: true,
        message: data?.message || '',
        email: data?.email || email,
      };
    }
    setSession(data.user, data.token);
    state.initialized = true;
    broadcastAuthSync('login');
    return data;
  } finally {
    state.loading = false;
  }
}

async function refresh() {
  const data = await performSilentRefresh();
  setSession(data.user, data.token);
  state.initialized = true;
  return data;
}

async function logout() {
  try {
    await api.post('/auth/logout');
  } catch {
    // Even if server token already expired, always clean client session
  } finally {
    clearSession({ broadcast: true });
  }
}

function handleStorageSync(event) {
  if (event.key !== AUTH_SYNC_KEY || !event.newValue) return;
  try {
    const payload = JSON.parse(event.newValue);
    if (payload?.type === 'logout') {
      clearSession({ broadcast: false });
    } else if (payload?.type === 'login') {
      refresh().catch(() => {
        // Ignore silent cross-tab refresh failure
      });
    }
  } catch {
    // Ignore malformed sync payload
  }
}

if (typeof window !== 'undefined') {
  window.addEventListener('storage', handleStorageSync);
}

export const authStore = {
  state,
  user: computed(() => state.user),
  token: computed(() => state.token),
  isAuth: computed(() => Boolean(state.token)),
  isAuthenticated: computed(() => Boolean(state.token)),
  isAdminOrMod: computed(() => ['admin', 'moderator'].includes(String(state.user?.role || '').toLowerCase())),
  loading: computed(() => state.loading),
  init,
  login,
  register,
  refresh,
  logout,
  setAuth,
  updateUser,
  clearSession,
};
