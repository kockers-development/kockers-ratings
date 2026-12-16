import { Marked } from 'marked';
import DOMPurify from 'dompurify';

const marked = new Marked({
  gfm: true,
  breaks: true,
});

const ALLOWED_TAGS = [
  'h1',
  'h2',
  'h3',
  'h4',
  'h5',
  'h6',
  'p',
  'br',
  'hr',
  'strong',
  'b',
  'em',
  'i',
  'del',
  's',
  'u',
  'blockquote',
  'ul',
  'ol',
  'li',
  'code',
  'pre',
  'a',
  'table',
  'thead',
  'tbody',
  'tr',
  'th',
  'td',
  'input',
];

const ALLOWED_ATTR = ['href', 'title', 'target', 'rel', 'type', 'checked', 'disabled'];

let hooksInstalled = false;
function ensurePurifyHooks() {
  if (hooksInstalled || typeof window === 'undefined') return;
  DOMPurify.addHook('afterSanitizeAttributes', (node) => {
    if (node.tagName === 'A') {
      const href = (node.getAttribute('href') || '').trim();
      if (!/^https?:\/\//i.test(href) && !/^mailto:/i.test(href)) {
        node.removeAttribute('href');
      } else {
        node.setAttribute('target', '_blank');
        node.setAttribute('rel', 'noopener noreferrer nofollow');
      }
    }
    if (node.tagName === 'INPUT') {
      if (node.getAttribute('type') !== 'checkbox') {
        node.remove();
      } else {
        node.setAttribute('disabled', 'disabled');
      }
    }
  });
  hooksInstalled = true;
}

/**
 * Safely renders user-authored Markdown to sanitized HTML (XSS-safe).
 */
export function renderMarkdown(source) {
  if (!source || typeof source !== 'string') return '';
  ensurePurifyHooks();
  const rawHtml = marked.parse(source);
  return DOMPurify.sanitize(String(rawHtml), {
    ALLOWED_TAGS,
    ALLOWED_ATTR,
    FORBID_TAGS: ['script', 'style', 'iframe', 'object', 'embed', 'form', 'img', 'svg'],
    ALLOW_DATA_ATTR: false,
  });
}

/**
 * Converts Markdown into clean plain text for compact card previews.
 */
export function markdownToPreviewText(source) {
  if (!source || typeof source !== 'string') return '';
  return source
    .replace(/```[\s\S]*?```/g, (block) => block.replace(/```[^\n]*\n?|```/g, ' ').trim())
    .replace(/`([^`]+)`/g, '$1')
    .replace(/!\[([^\]]*)\]\([^)]+\)/g, '$1')
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/^#{1,6}\s+/gm, '')
    .replace(/^\s*>\s?/gm, '')
    .replace(/^\s*[-*+]\s+/gm, '• ')
    .replace(/(\*\*|__|\*|_|~~)/g, '')
    .replace(/^---+$/gm, ' ')
    .replace(/\r?\n+/g, ' ')
    .replace(/\s{2,}/g, ' ')
    .trim();
}

const MD_SYNTAX_RE = /(^|\n)[ \t]*(#{1,6}\s|>\s|[-*+]\s|\d+\.\s|```|---)|(\*\*[^*]+\*\*|__[^_]+__|~~[^~]+~~|`[^`]+`|\[[^\]]+\]\([^)]+\))/;

/**
 * Returns true if the review is long, multi-line, or contains Markdown formatting
 * so the UI highlights the "Read full review" modal trigger.
 */
export function isExpandableReview(source) {
  if (!source || typeof source !== 'string') return false;
  if (source.length > 140) return true;
  if (source.split(/\r?\n/).length > 2) return true;
  return MD_SYNTAX_RE.test(source);
}
