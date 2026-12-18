import { onUnmounted, toValue, watch } from 'vue'

let activeLocks = 0
let prevHtmlOverflow = ''
let prevBodyOverflow = ''
let prevBodyPaddingRight = ''

function applyGlobalLock() {
  if (typeof document === 'undefined' || typeof window === 'undefined') return
  if (activeLocks === 0) {
    const html = document.documentElement
    const body = document.body
    prevHtmlOverflow = html.style.overflow
    prevBodyOverflow = body.style.overflow
    prevBodyPaddingRight = body.style.paddingRight

    const scrollbarWidth = Math.max(0, window.innerWidth - html.clientWidth)
    html.style.overflow = 'hidden'
    body.style.overflow = 'hidden'
    if (scrollbarWidth > 0) {
      const currentPaddingRight = parseFloat(window.getComputedStyle(body).paddingRight) || 0
      body.style.paddingRight = `${currentPaddingRight + scrollbarWidth}px`
    }
  }
  activeLocks += 1
}

function releaseGlobalLock() {
  if (typeof document === 'undefined') return
  if (activeLocks <= 0) return
  activeLocks -= 1
  if (activeLocks === 0) {
    document.documentElement.style.overflow = prevHtmlOverflow
    document.body.style.overflow = prevBodyOverflow
    document.body.style.paddingRight = prevBodyPaddingRight
  }
}

/**
 * Ref-counted background scroll lock for modals and drawers.
 * @param {import('vue').WatchSource<boolean>} isOpenSource
 */
export function useScrollLock(isOpenSource) {
  let locked = false

  function acquire() {
    if (locked) return
    locked = true
    applyGlobalLock()
  }

  function release() {
    if (!locked) return
    locked = false
    releaseGlobalLock()
  }

  watch(
    () => Boolean(toValue(isOpenSource)),
    (open) => {
      if (open) {
        acquire()
      } else {
        release()
      }
    },
    { immediate: true }
  )

  onUnmounted(() => {
    release()
  })
}
