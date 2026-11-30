<script setup lang="ts">
import { computed } from 'vue'
import type { HeaderNotification, HeaderNotificationTab } from '~/modules/notifications/types/header-notification.types'
import { useNotificationStore } from '~/modules/notifications/stores/notification.store'

interface Tab {
  key: HeaderNotificationTab
  label: string
  count: number
}

const emit = defineEmits<{
  (e: 'close'): void
}>()

const notificationStore = useNotificationStore()

const tabs = computed<Tab[]>(() => [
  { key: 'all', label: 'Semua', count: notificationStore.totalCount },
  { key: 'unread', label: 'Belum dibaca', count: notificationStore.unreadCount },
  { key: 'read', label: 'Sudah dibaca', count: notificationStore.readCount }
])

const handleOpen = (notification: HeaderNotification) => {
  notificationStore.markAsRead(notification.id)
}
</script>

<template>
  <div
    id="notification-panel"
    class="absolute top-full right-0 z-50 mt-2 w-[400px] max-w-[calc(100vw-2rem)] origin-top-right overflow-hidden rounded-2xl border border-slate-100 bg-white shadow-2xl shadow-slate-900/10"
    role="dialog"
    aria-label="Notifikasi"
  >
    <div class="flex items-center justify-between gap-3 border-b border-slate-100 px-4 py-3">
      <div class="flex items-center gap-2">
        <h2 class="text-sm font-bold text-slate-900">
          Notifikasi
        </h2>
        <span
          v-if="notificationStore.unreadCount > 0"
          class="inline-flex items-center rounded-full border border-blue-100 bg-blue-50 px-2 py-0.5 text-[11px] font-semibold text-blue-600"
        >
          {{ notificationStore.unreadCount }} baru
        </span>
      </div>
      <button
        type="button"
        class="inline-flex items-center gap-1 text-xs font-semibold text-blue-600 transition-colors hover:text-blue-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 disabled:cursor-not-allowed disabled:opacity-40 cursor-pointer"
        :disabled="notificationStore.unreadCount === 0"
        @click="notificationStore.markAllAsRead()"
      >
        <UIcon
          name="i-lucide-check"
          class="h-3.5 w-3.5"
        />
        Tandai dibaca
      </button>
    </div>

    <div class="px-3 py-2.5">
      <div class="flex items-center gap-1 rounded-lg bg-slate-100 p-1">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          type="button"
          class="flex-1 rounded-lg px-2 py-1.5 text-xs font-semibold transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 cursor-pointer"
          :class="
            notificationStore.activeTab === tab.key
              ? 'bg-blue-600 text-white shadow-xs'
              : 'bg-transparent text-slate-600 hover:text-slate-900'
          "
          :aria-pressed="notificationStore.activeTab === tab.key"
          @click="notificationStore.setTab(tab.key)"
        >
          {{ tab.label }} ({{ tab.count }})
        </button>
      </div>
    </div>

    <div class="max-h-[360px] overflow-y-auto">
      <NotificationsNotificationItem
        v-for="notification in notificationStore.filteredNotifications"
        :key="notification.id"
        :notification="notification"
        @open="handleOpen"
      />
      <p
        v-if="notificationStore.filteredNotifications.length === 0"
        class="px-4 py-8 text-center text-sm text-slate-500"
      >
        Tidak ada notifikasi
      </p>
    </div>

    <div class="border-t border-slate-100 px-4 py-3">
      <NuxtLink
        to="/notifications"
        class="inline-flex items-center gap-1 text-sm font-bold text-blue-600 transition-colors hover:text-blue-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600"
        @click="emit('close')"
      >
        Lihat Semua Notifikasi
        <UIcon
          name="i-lucide-arrow-right"
          class="h-4 w-4"
        />
      </NuxtLink>
    </div>
  </div>
</template>
