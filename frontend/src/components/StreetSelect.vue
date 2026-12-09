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
      class="input-street flex items-center justify-between gap-2 border-[var(--tier-ink,#240A07)] text-left text-[var(--tier-ink,#240A07)] cursor-pointer select-none"
      :class="[
        size === 'sm' ? 'py-2.5 px-3.5 text-sm' : '',
        isOpen
          ? 'bg-white -translate-x-[1px] -translate-y-[1px] shadow-[4px_4px_0px_var(--tier-accent,#A3D842)]'
          : '',
      ]"
      @click="toggleMenu"
      @keydown="handleKeydown"
    >
      <span class="min-w-0 truncate">{{ displayLabel }}</span>
      <ChevronDown
        class="h-4 w-4 shrink-0 text-[var(--tier-ink,#240A07)] transition-transform duration-150"
        :class="isOpen ? 'rotate-180' : ''"
        aria-hidden="true"
      />
    </button>

    <Teleport to="body">
      <Transition name="dropdown-pop">
        <ul
          v-if="isOpen"
          :id="listboxId"
          ref="menuRef"
          role="listbox"
          :aria-label="ariaLabel || undefined"
          tabindex="-1"
          :style="menuStyle"
          class="fixed z-[80] max-h-64 space-y-1 overflow-y-auto rounded-[24px] border-2 border-[var(--tier-ink,#240A07)] bg-[#FFFBFB] p-2 shadow-[5px_5px_0px_var(--tier-ink,#240A07)] focus:outline-none"
          @keydown="handleKeydown"
        >
          <li
            v-for="(opt, idx) in options"
            :id="`${listboxId}-opt-${idx}`"
            :key="String(opt.value)"
            role="option"
            :aria-selected="opt.value === modelValue"
            class="flex w-full cursor-pointer select-none items-center justify-between gap-2 rounded-full border-2 px-4 py-2 font-medium transition-colors"
            :class="[
              size === 'sm' ? 'text-sm' : 'text-sm sm:text-base',
              opt.value === modelValue
                ? 'border-[var(--tier-ink,#240A07)] bg-[var(--tier-accent,#A3D842)] font-bold text-[var(--tier-contrast-ink,#240A07)] shadow-[2px_2px_0px_var(--tier-ink,#240A07)]'
                : activeIndex === idx
                  ? 'border-transparent bg-[var(--tier-accent-soft,#E6F4C7)] text-[var(--tier-ink,#240A07)]'
                  : 'border-transparent text-[var(--tier-ink,#240A07)]',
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
        </ul>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, ref, useId, watch } from 'vue';
import { Check, ChevronDown } from 'lucide-vue-next';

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
    default: 'Select...',
  },
});

const emit = defineEmits(['update:modelValue']);

const listboxId = `street-select-${useId()}`;
const triggerRef = ref(null);
const menuRef = ref(null);
const isOpen = ref(false);
const activeIndex = ref(-1);
const menuStyle = ref({});

const selectedIndex = computed(() =>
  props.options.findIndex((opt) => opt.value === props.modelValue)
);

const displayLabel = computed(() => {
  const match = selectedIndex.value >= 0 ? props.options[selectedIndex.value] : null;
  return match ? match.label : props.placeholder;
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
    const menu = menuRef.value;
    if (!menu || activeIndex.value < 0) return;
    const item = menu.children[activeIndex.value];
    if (item && typeof item.scrollIntoView === 'function') {
      item.scrollIntoView({ block: 'nearest' });
    }
  });
}

function openMenu() {
  if (!props.options.length) return;
  activeIndex.value = selectedIndex.value >= 0 ? selectedIndex.value : 0;
  isOpen.value = true;
  updatePosition();
  nextTick(() => {
    updatePosition();
    scrollActiveIntoView();
  });
}

function closeMenu(restoreFocus = false) {
  if (!isOpen.value) return;
  isOpen.value = false;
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
  if (!props.options.length) return;
  const len = props.options.length;
  const base = activeIndex.value >= 0 ? activeIndex.value : 0;
  activeIndex.value = (base + delta + len) % len;
  scrollActiveIntoView();
}

function handleKeydown(e) {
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
      if (isOpen.value && props.options.length) {
        e.preventDefault();
        activeIndex.value = 0;
        scrollActiveIntoView();
      }
      break;
    case 'End':
      if (isOpen.value && props.options.length) {
        e.preventDefault();
        activeIndex.value = props.options.length - 1;
        scrollActiveIntoView();
      }
      break;
    case 'Enter':
    case ' ':
      e.preventDefault();
      if (!isOpen.value) {
        openMenu();
      } else if (activeIndex.value >= 0 && props.options[activeIndex.value]) {
        selectOption(props.options[activeIndex.value]);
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
