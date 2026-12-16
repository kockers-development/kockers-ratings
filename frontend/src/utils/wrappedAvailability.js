/**
 * Единая точка проверки доступности «Итогов года» (Yearly Wrapped).
 * До 1 декабря 2027 (UTC) все ссылки, кнопки и запуск 12-экранного шоу скрыты.
 */
export const WRAPPED_UNLOCK_DATE = new Date('2027-12-01T00:00:00Z');

export function isWrappedAvailable(now = new Date()) {
  const current = now instanceof Date ? now : new Date(now);
  return current.getTime() >= WRAPPED_UNLOCK_DATE.getTime();
}
