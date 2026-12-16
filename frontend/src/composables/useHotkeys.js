import { onMounted, onUnmounted } from 'vue';

export function isEditableElement(target) {
  if (!target || !(target instanceof Element)) return false;
  const tag = target.tagName.toLowerCase();
  return (
    tag === 'input' ||
    tag === 'textarea' ||
    tag === 'select' ||
    target.isContentEditable
  );
}

/**
 * Apply Markdown formatting shortcut inside a textarea.
 * Supports Ctrl/Cmd + B (bold), I (italic), K (link), E (inline code),
 * Ctrl/Cmd + Shift + S (strikethrough), Ctrl/Cmd + Shift + Q (quote),
 * Ctrl/Cmd + Shift + P (toggle preview callback).
 */
export function handleMarkdownKeydown(event, textareaEl, modelRef, onTogglePreview) {
  const mod = event.ctrlKey || event.metaKey;
  if (!mod) return false;

  const key = event.key.toLowerCase();
  if (event.shiftKey && key === 'p') {
    if (typeof onTogglePreview === 'function') {
      event.preventDefault();
      onTogglePreview();
      return true;
    }
    return false;
  }

  let wrapLeft = '';
  let wrapRight = '';
  let placeholder = '';
  let linePrefix = '';

  if (!event.shiftKey && key === 'b') {
    wrapLeft = '**';
    wrapRight = '**';
    placeholder = 'жирный текст';
  } else if (!event.shiftKey && key === 'i') {
    wrapLeft = '*';
    wrapRight = '*';
    placeholder = 'курсив';
  } else if (!event.shiftKey && key === 'e') {
    wrapLeft = '`';
    wrapRight = '`';
    placeholder = 'код';
  } else if (!event.shiftKey && key === 'k') {
    wrapLeft = '[';
    wrapRight = '](https://)';
    placeholder = 'текст ссылки';
  } else if (event.shiftKey && key === 's') {
    wrapLeft = '~~';
    wrapRight = '~~';
    placeholder = 'зачёркнутый';
  } else if (event.shiftKey && key === 'q') {
    linePrefix = '> ';
    placeholder = 'цитата';
  } else {
    return false;
  }

  event.preventDefault();
  if (!textareaEl) return true;

  const val = String(modelRef.value || '');
  const start = textareaEl.selectionStart ?? val.length;
  const end = textareaEl.selectionEnd ?? val.length;
  const selected = val.slice(start, end) || placeholder;

  let inserted = '';
  let selStart = start;
  let selEnd = start;

  if (linePrefix) {
    inserted = selected
      .split('\n')
      .map((line) => (line.startsWith(linePrefix) ? line : `${linePrefix}${line}`))
      .join('\n');
    selStart = start;
    selEnd = start + inserted.length;
  } else {
    inserted = `${wrapLeft}${selected}${wrapRight}`;
    selStart = start + wrapLeft.length;
    selEnd = selStart + selected.length;
  }

  modelRef.value = val.slice(0, start) + inserted + val.slice(end);
  requestAnimationFrame(() => {
    textareaEl.focus();
    textareaEl.setSelectionRange(selStart, selEnd);
  });
  return true;
}

export function useGlobalHotkeys({ onFocusSearch, onEscape }) {
  function onKeydown(e) {
    if (e.key === 'Escape') {
      if (typeof onEscape === 'function') onEscape(e);
      return;
    }

    if (e.key === '/' && !e.ctrlKey && !e.metaKey && !e.altKey) {
      if (isEditableElement(e.target)) return;
      if (typeof onFocusSearch === 'function') {
        e.preventDefault();
        onFocusSearch();
      }
    }
  }

  onMounted(() => window.addEventListener('keydown', onKeydown));
  onUnmounted(() => window.removeEventListener('keydown', onKeydown));
}
