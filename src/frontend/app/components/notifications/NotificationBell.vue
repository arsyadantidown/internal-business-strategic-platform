<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import { useNotificationStore } from '~/modules/notifications/stores/notification.store'

const notificationStore = useNotificationStore()
const isOpen = ref(false)
const root = ref<HTMLElement | null>(null)
const bellButton = ref<HTMLButtonElement | null>(null)

const toggle = () => {
  isOpen.value = !isOpen.value
}

const close = () => {
  isOpen.value = false
}

const onDocumentPointerDown = (event: PointerEvent) => {
  if (root.value && !root.value.contains(event.target as Node)) close()
}

const onDocumentKeydown = (event: KeyboardEvent) => {
  if (event.key === 'Escape' && isOpen.value) {
    close()
    bellButton.value?.focus()
  }
}

onMounted(() => {
  document.addEventListener('pointerdown', onDocumentPointerDown)
  document.addEventListener('keydown', onDocumentKeydown)
})

onUnmounted(() => {
  document.removeEventListener('pointerdown', onDocumentPointerDown)
  document.removeEventListener('keydown', onDocumentKeydown)
})
</script>

<template>
  <div
    ref="root"
    class="relative"
  >
    <button
      ref="bellButton"
      type="button"
      class="relative flex h-10 w-10 items-center justify-center rounded-full text-slate-500 transition-colors hover:bg-slate-100 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 cursor-pointer"
      aria-label="Notifikasi"
      aria-haspopup="dialog"
      :aria-expanded="isOpen"
      aria-controls="notification-panel"
      @click="toggle"
    >
      <UIcon
        name="i-lucide-bell"
        class="h-5 w-5"
      />
      <span
        v-if="notificationStore.hasUnread"
        class="absolute top-2 right-2 h-2 w-2 rounded-full bg-rose-500 ring-2 ring-white"
        aria-hidden="true"
      />
    </button>

    <Transition
      enter-active-class="transition duration-150 ease-out"
      enter-from-class="opacity-0 scale-95"
      enter-to-class="opacity-100 scale-100"
      leave-active-class="transition duration-100 ease-in"
      leave-from-class="opacity-100 scale-100"
      leave-to-class="opacity-0 scale-95"
    >
      <NotificationsNotificationPanel
        v-if="isOpen"
        @close="close"
      />
    </Transition>
  </div>
</template>
