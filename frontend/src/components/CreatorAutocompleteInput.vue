<template>
  <div ref="rootRef" class="relative w-full">
    <input
      :id="id || undefined"
      ref="inputRef"
      :value="modelValue"
      type="text"
      :maxlength="maxlength"
      :placeholder="placeholder"
      :aria-label="ariaLabel || placeholder || undefined"
      :aria-expanded="isOpen && suggestions.length > 0"
      aria-autocomplete="list"
      :aria-controls="listboxId"
      autocomplete="off"
      class="input-street pr-10"
      @input="onInput"
      @focus="onFocus"
      @keydown="onKeydown"
    />

    <button
      v-if="modelValue"
      type="button"
      class="absolute right-3 top-1/2 flex h-7 w-7 -translate-y-1/2 cursor-pointer items-center justify-center rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
      :aria-label="t('common.clear')"
      @mousedown.prevent
      @click="clearValue"
    >
      <X class="h-3.5 w-3.5" />
    </button>

    <Teleport to="body">
      <Transition name="dropdown-pop">
        <div
          v-if="isOpen && suggestions.length > 0"
          ref="menuRef"
          :style="menuStyle"
          class="fixed z-[200] flex flex-col overflow-hidden rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-2 shadow-[5px_5px_0px_var(--kr-shadow)]"
        >
          <ul
            :id="listboxId"
            role="listbox"
            class="max-h-56 space-y-1 overflow-y-auto"
          >
            <li
              v-for="(creator, idx) in suggestions"
              :key="creator.id"
              role="option"
              :aria-selected="activeIndex === idx"
              class="flex w-full cursor-pointer select-none items-center justify-between gap-2 rounded-full border-2 px-4 py-2 text-sm font-medium transition-colors"
              :class="
                activeIndex === idx
                  ? 'border-[var(--kr-outline)] bg-[var(--tier-accent)] font-bold text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                  : 'border-transparent text-[var(--kr-ink)] hover:bg-[var(--tier-accent-soft)]'
              "
              @mouseenter="activeIndex = idx"
              @mousedown.prevent
              @click="selectSuggestion(creator)"
            >
              <span class="min-w-0 truncate">{{ creator.name }}</span>
              <span
                v-if="creator.kind"
                class="shrink-0 rounded-full border border-[var(--kr-outline)]/40 bg-[var(--kr-surface-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--kr-ink)]"
              >
                {{ kindLabel(creator.kind) }}
              </span>
            </li>
          </ul>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { nextTick, onBeforeUnmount, ref, useId, watch } from 'vue';
import { X } from 'lucide-vue-next';
import api from '@/api/client';
import { t } from '@/i18n';

const props = defineProps({
  modelValue: {
    type: String,
    default: '',
  },
  id: {
    type: String,
    default: '',
  },
  placeholder: {
    type: String,
    default: '',
  },
  ariaLabel: {
    type: String,
    default: '',
  },
  kind: {
    type: String,
    default: '',
  },
  maxlength: {
    type: Number,
    default: 120,
  },
});

const emit = defineEmits(['update:modelValue', 'select', 'clear']);

const listboxId = `creator-ac-${useId()}`;
const rootRef = ref(null);
const inputRef = ref(null);
const menuRef = ref(null);
const suggestions = ref([]);
const isOpen = ref(false);
const activeIndex = ref(-1);
const menuStyle = ref({});

let debounceTimer = null;
let reqSeq = 0;

function kindLabel(rawKind) {
  const key = String(rawKind || 'creator').toLowerCase();
  const translated = t(`creator.kinds.${key}`);
  return translated.startsWith('creator.kinds.') ? key : translated;
}

function updatePosition() {
  const el = inputRef.value;
  if (!el || typeof window === 'undefined') return;
  const rect = el.getBoundingClientRect();
  const gap = 8;
  const edgePadding = 8;
  const width = Math.min(rect.width, window.innerWidth - edgePadding * 2);
  const left = Math.max(edgePadding, Math.min(rect.left, window.innerWidth - width - edgePadding));
  const spaceBelow = window.innerHeight - rect.bottom;
  const spaceAbove = rect.top;
  const openAbove = spaceBelow < 200 && spaceAbove > spaceBelow;

  if (openAbove) {
    menuStyle.value = {
      left: `${left}px`,
      width: `${width}px`,
      bottom: `${window.innerHeight - rect.top + gap}px`,
      top: 'auto',
      maxHeight: `${Math.min(240, Math.max(120, spaceAbove - gap - edgePadding))}px`,
      transformOrigin: 'bottom center',
    };
  } else {
    menuStyle.value = {
      left: `${left}px`,
      width: `${width}px`,
      top: `${rect.bottom + gap}px`,
      bottom: 'auto',
      maxHeight: `${Math.min(240, Math.max(120, spaceBelow - gap - edgePadding))}px`,
      transformOrigin: 'top center',
    };
  }
}

async function fetchSuggestions(query) {
  const trimmed = String(query || '').trim();
  if (!trimmed) {
    suggestions.value = [];
    isOpen.value = false;
    activeIndex.value = -1;
    return;
  }

  const seq = ++reqSeq;
  try {
    const params = { q: trimmed, limit: 20 };
    if (props.kind) params.kind = props.kind;
    const { data } = await api.get('/creators', { params });
    if (seq !== reqSeq) return;
    suggestions.value = Array.isArray(data) ? data : [];
    activeIndex.value = -1;
    isOpen.value = suggestions.value.length > 0;
    if (isOpen.value) {
      updatePosition();
      nextTick(updatePosition);
    }
  } catch {
    if (seq === reqSeq) {
      suggestions.value = [];
      isOpen.value = false;
    }
  }
}

function scheduleFetch(val) {
  if (debounceTimer) clearTimeout(debounceTimer);
  const trimmed = String(val || '').trim();
  if (!trimmed) {
    reqSeq += 1;
    suggestions.value = [];
    isOpen.value = false;
    activeIndex.value = -1;
    return;
  }
  debounceTimer = setTimeout(() => {
    fetchSuggestions(trimmed);
  }, 250);
}

function onInput(e) {
  const val = e.target?.value ?? '';
  emit('update:modelValue', val);
  scheduleFetch(val);
}

function onFocus() {
  if (String(props.modelValue || '').trim()) {
    if (suggestions.value.length > 0) {
      isOpen.value = true;
      updatePosition();
    } else {
      scheduleFetch(props.modelValue);
    }
  }
}

function clearValue() {
  emit('update:modelValue', '');
  emit('clear');
  suggestions.value = [];
  isOpen.value = false;
  activeIndex.value = -1;
  nextTick(() => inputRef.value?.focus());
}

function selectSuggestion(creator) {
  if (!creator?.name) return;
  reqSeq += 1;
  emit('update:modelValue', creator.name);
  emit('select', creator);
  suggestions.value = [];
  isOpen.value = false;
  activeIndex.value = -1;
}

function closeMenu() {
  isOpen.value = false;
  activeIndex.value = -1;
}

function onKeydown(e) {
  if (!isOpen.value || !suggestions.value.length) return;
  if (e.key === 'ArrowDown') {
    e.preventDefault();
    activeIndex.value = (activeIndex.value + 1) % suggestions.value.length;
  } else if (e.key === 'ArrowUp') {
    e.preventDefault();
    activeIndex.value =
      activeIndex.value <= 0 ? suggestions.value.length - 1 : activeIndex.value - 1;
  } else if (e.key === 'Enter' && activeIndex.value >= 0 && suggestions.value[activeIndex.value]) {
    e.preventDefault();
    selectSuggestion(suggestions.value[activeIndex.value]);
  } else if (e.key === 'Escape') {
    e.preventDefault();
    closeMenu();
  } else if (e.key === 'Tab') {
    closeMenu();
  }
}

function onOutsidePointerDown(e) {
  if (!isOpen.value) return;
  const target = e.target;
  if (rootRef.value?.contains(target) || menuRef.value?.contains(target)) {
    return;
  }
  closeMenu();
}

function attachListeners() {
  if (typeof window === 'undefined' || typeof document === 'undefined') return;
  document.addEventListener('pointerdown', onOutsidePointerDown, true);
  window.addEventListener('scroll', updatePosition, true);
  window.addEventListener('resize', updatePosition);
}

function detachListeners() {
  if (typeof window === 'undefined' || typeof document === 'undefined') return;
  document.removeEventListener('pointerdown', onOutsidePointerDown, true);
  window.removeEventListener('scroll', updatePosition, true);
  window.removeEventListener('resize', updatePosition);
}

watch(isOpen, (open) => {
  if (open) attachListeners();
  else detachListeners();
});

onBeforeUnmount(() => {
  if (debounceTimer) clearTimeout(debounceTimer);
  detachListeners();
});
</script>
