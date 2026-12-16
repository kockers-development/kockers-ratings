<template>
  <div class="relative w-full">
    <button
      :id="id || undefined"
      ref="triggerRef"
      type="button"
      role="combobox"
      aria-haspopup="listbox"
      :aria-expanded="isOpen"
      :aria-controls="listboxId"
      :aria-label="ariaLabel || undefined"
      :aria-activedescendant="isOpen && activeIndex >= 0 ? `${listboxId}-opt-${activeIndex}` : undefined"
      class="input-street flex cursor-pointer select-none items-center justify-between gap-2 border-[var(--kr-outline)] text-left text-[var(--kr-ink)]"
      :class="[
        size === 'sm' ? 'px-3.5 py-2.5 text-sm' : '',
        isOpen
          ? '-translate-x-[1px] -translate-y-[1px] bg-[var(--kr-surface-elevated)] shadow-[4px_4px_0px_var(--tier-accent)]'
          : '',
      ]"
      @click="toggleMenu"
      @keydown="handleKeydown"
    >
      <span class="min-w-0 truncate">{{ displayLabel }}</span>
      <ChevronDown
        class="h-4 w-4 shrink-0 text-[var(--kr-ink)] transition-transform duration-150"
        :class="isOpen ? 'rotate-180' : ''"
        aria-hidden="true"
      />
    </button>

    <Teleport to="body">
      <Transition name="dropdown-pop">
        <div
          v-if="isOpen"
          ref="menuRef"
          :style="menuStyle"
          class="fixed z-[200] flex flex-col overflow-hidden rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-2 shadow-[5px_5px_0px_var(--kr-shadow)] focus:outline-none"
          @keydown="handleMenuKeydown"
        >
          <div v-if="showSearch" class="relative mb-1.5 shrink-0">
            <Search class="pointer-events-none absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-[var(--tier-muted)]" />
            <input
              ref="searchInputRef"
              v-model="searchQuery"
              type="text"
              :placeholder="searchPlaceholder || t('common.searchOptions')"
              class="w-full rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] py-1.5 pl-8 pr-8 text-xs font-medium text-[var(--kr-ink)] placeholder:text-[var(--tier-muted)] focus:bg-[var(--kr-surface)] focus:outline-none"
              @keydown.stop="handleSearchKeydown"
            />
            <button
              v-if="searchQuery"
              type="button"
              class="absolute right-2 top-1/2 flex h-5 w-5 -translate-y-1/2 cursor-pointer items-center justify-center rounded-full bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
              :aria-label="t('itemPicker.clearSearch')"
              @mousedown.prevent
              @click="searchQuery = ''"
            >
              <X class="h-3 w-3" />
            </button>
          </div>

          <ul
            :id="listboxId"
            ref="listRef"
            role="listbox"
            :aria-label="ariaLabel || undefined"
            tabindex="-1"
            class="max-h-56 space-y-1 overflow-y-auto focus:outline-none"
          >
            <li
              v-for="(opt, idx) in filteredOptions"
              :id="`${listboxId}-opt-${idx}`"
              :key="String(opt.value)"
              role="option"
              :aria-selected="opt.value === modelValue"
              class="flex w-full cursor-pointer select-none items-center justify-between gap-2 rounded-full border-2 px-4 py-2 font-medium transition-colors"
              :class="[
                size === 'sm' ? 'text-sm' : 'text-sm sm:text-base',
                opt.value === modelValue
                  ? 'border-[var(--kr-outline)] bg-[var(--tier-accent)] font-bold text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                  : activeIndex === idx
                    ? 'border-transparent bg-[var(--tier-accent-soft)] text-[var(--kr-ink)]'
                    : 'border-transparent text-[var(--kr-ink)]',
              ]"
              @mouseenter="activeIndex = idx"
              @mousedown.prevent
              @click="selectOption(opt)"
            >
              <span class="min-w-0 truncate">{{ opt.label }}</span>
              <Check
                v-if="opt.value === modelValue"
                class="h-4 w-4 shrink-0"
                aria-hidden="true"
              />
            </li>
            <li
              v-if="filteredOptions.length === 0"
              class="px-4 py-3 text-center font-mono text-xs font-bold text-[var(--tier-muted)]"
            >
              {{ t('common.noMatches') }}
            </li>
          </ul>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, ref, useId, watch } from 'vue';
import { Check, ChevronDown, Search, X } from 'lucide-vue-next';
import { t } from '@/i18n';

const props = defineProps({
  modelValue: {
    type: [String, Number],
    required: true,
  },
  options: {
    type: Array,
    required: true,
  },
  id: {
    type: String,
    default: '',
  },
  ariaLabel: {
    type: String,
    default: '',
  },
  size: {
    type: String,
    default: 'md',
    validator: (val) => ['md', 'sm'].includes(val),
  },
  placeholder: {
    type: String,
    default: '',
  },
  searchable: {
    type: Boolean,
    default: false,
  },
  searchPlaceholder: {
    type: String,
    default: '',
  },
});

const emit = defineEmits(['update:modelValue']);

const listboxId = `street-select-${useId()}`;
const triggerRef = ref(null);
const menuRef = ref(null);
const listRef = ref(null);
const searchInputRef = ref(null);
const isOpen = ref(false);
const activeIndex = ref(-1);
const searchQuery = ref('');
const menuStyle = ref({});

const showSearch = computed(() => props.searchable || props.options.length > 8);

const filteredOptions = computed(() => {
  const q = searchQuery.value.trim().toLowerCase();
  if (!q) return props.options;
  return props.options.filter((opt) => String(opt.label || '').toLowerCase().includes(q));
});

const selectedIndex = computed(() =>
  props.options.findIndex((opt) => opt.value === props.modelValue)
);

const displayLabel = computed(() => {
  const match = selectedIndex.value >= 0 ? props.options[selectedIndex.value] : null;
  return match ? match.label : props.placeholder || t('common.selectPlaceholder');
});

function updatePosition() {
  const trigger = triggerRef.value;
  if (!trigger || typeof window === 'undefined') return;

  const rect = trigger.getBoundingClientRect();
  const gap = 8;
  const edgePadding = 8;
  const width = Math.min(rect.width, window.innerWidth - edgePadding * 2);
  const left = Math.max(edgePadding, Math.min(rect.left, window.innerWidth - width - edgePadding));

  const spaceBelow = window.innerHeight - rect.bottom;
  const spaceAbove = rect.top;
  const openAbove = spaceBelow < 220 && spaceAbove > spaceBelow;

  if (openAbove) {
    const maxHeight = Math.min(256, Math.max(120, spaceAbove - gap - edgePadding));
    menuStyle.value = {
      left: `${left}px`,
      width: `${width}px`,
      bottom: `${window.innerHeight - rect.top + gap}px`,
      top: 'auto',
      maxHeight: `${maxHeight}px`,
      transformOrigin: 'bottom center',
    };
  } else {
    const maxHeight = Math.min(256, Math.max(120, spaceBelow - gap - edgePadding));
    menuStyle.value = {
      left: `${left}px`,
      width: `${width}px`,
      top: `${rect.bottom + gap}px`,
      bottom: 'auto',
      maxHeight: `${maxHeight}px`,
      transformOrigin: 'top center',
    };
  }
}

function scrollActiveIntoView() {
  nextTick(() => {
    const list = listRef.value;
    if (!list || activeIndex.value < 0) return;
    const item = list.children[activeIndex.value];
    if (item && typeof item.scrollIntoView === 'function') {
      item.scrollIntoView({ block: 'nearest' });
    }
  });
}

function openMenu() {
  if (!props.options.length) return;
  searchQuery.value = '';
  activeIndex.value = selectedIndex.value >= 0 ? selectedIndex.value : 0;
  isOpen.value = true;
  updatePosition();
  nextTick(() => {
    updatePosition();
    scrollActiveIntoView();
    if (showSearch.value) {
      searchInputRef.value?.focus();
    }
  });
}

function closeMenu(restoreFocus = false) {
  if (!isOpen.value) return;
  isOpen.value = false;
  searchQuery.value = '';
  if (restoreFocus) {
    nextTick(() => {
      triggerRef.value?.focus();
    });
  }
}

function toggleMenu() {
  if (isOpen.value) {
    closeMenu();
  } else {
    openMenu();
  }
}

function selectOption(opt) {
  emit('update:modelValue', opt.value);
  closeMenu(true);
}

function moveActive(delta) {
  const list = filteredOptions.value;
  if (!list.length) return;
  const len = list.length;
  const base = activeIndex.value >= 0 ? activeIndex.value : 0;
  activeIndex.value = (base + delta + len) % len;
  scrollActiveIntoView();
}

function handleSearchKeydown(e) {
  if (e.key === 'ArrowDown') {
    e.preventDefault();
    moveActive(1);
  } else if (e.key === 'ArrowUp') {
    e.preventDefault();
    moveActive(-1);
  } else if (e.key === 'Enter') {
    e.preventDefault();
    const list = filteredOptions.value;
    if (activeIndex.value >= 0 && list[activeIndex.value]) {
      selectOption(list[activeIndex.value]);
    } else if (list.length === 1) {
      selectOption(list[0]);
    }
  } else if (e.key === 'Escape') {
    e.preventDefault();
    closeMenu(true);
  } else if (e.key === 'Tab') {
    closeMenu(false);
  }
}

function handleMenuKeydown(e) {
  handleKeydown(e);
}

function handleKeydown(e) {
  const list = filteredOptions.value;
  switch (e.key) {
    case 'ArrowDown':
      e.preventDefault();
      if (!isOpen.value) {
        openMenu();
      } else {
        moveActive(1);
      }
      break;
    case 'ArrowUp':
      e.preventDefault();
      if (!isOpen.value) {
        openMenu();
      } else {
        moveActive(-1);
      }
      break;
    case 'Home':
      if (isOpen.value && list.length) {
        e.preventDefault();
        activeIndex.value = 0;
        scrollActiveIntoView();
      }
      break;
    case 'End':
      if (isOpen.value && list.length) {
        e.preventDefault();
        activeIndex.value = list.length - 1;
        scrollActiveIntoView();
      }
      break;
    case 'Enter':
    case ' ':
      e.preventDefault();
      if (!isOpen.value) {
        openMenu();
      } else if (activeIndex.value >= 0 && list[activeIndex.value]) {
        selectOption(list[activeIndex.value]);
      }
      break;
    case 'Escape':
      if (isOpen.value) {
        e.preventDefault();
        closeMenu(true);
      }
      break;
    case 'Tab':
      if (isOpen.value) {
        closeMenu(false);
      }
      break;
    default:
      break;
  }
}

watch(searchQuery, () => {
  activeIndex.value = filteredOptions.value.length ? 0 : -1;
});

function handleOutsidePointerDown(e) {
  if (!isOpen.value) return;
  const target = e.target;
  const isAssociatedLabel =
    target instanceof Node &&
    Array.from(triggerRef.value?.labels || []).some((label) => label.contains(target));
  if (triggerRef.value?.contains(target) || menuRef.value?.contains(target) || isAssociatedLabel) {
    return;
  }
  closeMenu(false);
}

function attachListeners() {
  if (typeof window === 'undefined' || typeof document === 'undefined') return;
  document.addEventListener('pointerdown', handleOutsidePointerDown, true);
  window.addEventListener('scroll', updatePosition, true);
  window.addEventListener('resize', updatePosition);
}

function detachListeners() {
  if (typeof window === 'undefined' || typeof document === 'undefined') return;
  document.removeEventListener('pointerdown', handleOutsidePointerDown, true);
  window.removeEventListener('scroll', updatePosition, true);
  window.removeEventListener('resize', updatePosition);
}

watch(isOpen, (open) => {
  if (open) {
    attachListeners();
  } else {
    detachListeners();
  }
});

onBeforeUnmount(() => {
  detachListeners();
});
</script>
