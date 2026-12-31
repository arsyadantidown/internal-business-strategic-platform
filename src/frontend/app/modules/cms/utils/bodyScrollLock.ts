let lockCount = 0
let originalOverflow = ''

const isClient = () => typeof document !== 'undefined'

export const lockBodyScroll = () => {
  if (!isClient()) return
  if (lockCount === 0) {
    originalOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'
  }
  lockCount += 1
}

export const unlockBodyScroll = () => {
  if (!isClient()) return
  if (lockCount === 0) return
  lockCount -= 1
  if (lockCount === 0) {
    document.body.style.overflow = originalOverflow
  }
}
