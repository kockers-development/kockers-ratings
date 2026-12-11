import { computed, reactive } from 'vue';
import api, { setUnauthorizedHandler } from '@/api/client';

const state = reactive({
  user: null,
  token: localStorage.getItem('access_token') || null,
  initialized: false,
  loading: false,
});

let refreshTimer = null;

function scheduleRefresh() {
  if (refreshTimer) clearInterval(refreshTimer);
  if (!state.token) return;
  // Refresh token every 12 hours while session stays open
  refreshTimer = setInterval(async () => {
    if (!state.token) return;
    try {
      await refresh();
    } catch {
      // Ignore silent refresh failure; 401 handled cleanly when user acts
    }
  }, 12 * 60 * 60 * 1000);
}

function setSession(user, token) {
  state.user = user || null;
  state.token = token || null;
  if (token) {
    localStorage.setItem('access_token', token);
    scheduleRefresh();
  } else {
    localStorage.removeItem('access_token');
    if (refreshTimer) {
      clearInterval(refreshTimer);
      refreshTimer = null;
    }
  }
}

function setAuth(user, token) {
  setSession(user, token);
  state.initialized = true;
}

function updateUser(user) {
  state.user = user || null;
}

function clearSession() {
  setSession(null, null);
}

setUnauthorizedHandler(clearSession);

async function init() {
  if (state.initialized) return;
  if (!state.token) {
    state.initialized = true;
    return;
  }
  state.loading = true;
  try {
    const { data } = await api.get('/auth/me');
    state.user = data;
    scheduleRefresh();
  } catch {
    clearSession();
  } finally {
    state.loading = false;
    state.initialized = true;
  }
}

async function login(email, password) {
  state.loading = true;
  try {
    const { data } = await api.post('/auth/login', { email, password });
    setSession(data.user, data.token);
    state.initialized = true;
    return data;
  } finally {
    state.loading = false;
  }
}

async function register(username, email, password) {
  state.loading = true;
  try {
    const { data } = await api.post('/auth/register', { username, email, password });
    setSession(data.user, data.token);
    state.initialized = true;
    return data;
  } finally {
    state.loading = false;
  }
}

async function refresh() {
  if (!state.token) return null;
  const { data } = await api.post('/auth/refresh');
  setSession(data.user, data.token);
  return data;
}

async function logout() {
  try {
    if (state.token) {
      await api.post('/auth/logout');
    }
  } catch {
    // Even if server token already expired, always clean client session
  } finally {
    clearSession();
  }
}

export const authStore = {
  state,
  user: computed(() => state.user),
  token: computed(() => state.token),
  isAuth: computed(() => Boolean(state.token)),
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
