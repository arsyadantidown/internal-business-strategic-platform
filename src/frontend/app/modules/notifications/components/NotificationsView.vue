<script setup lang="ts">
import { computed } from 'vue'
import type {
  Notification,
  NotificationFilterTab,
  NotificationTimeFilter,
  NotificationTypeFilter
} from '../types/notification.types'
import { useNotifications } from '../composables/useNotifications'
import NotificationsPageHeader from './NotificationsPageHeader.vue'
import NotificationItem from './NotificationItem.vue'
import NotificationsEmptyState from './NotificationsEmptyState.vue'
import NotificationsPagination from './NotificationsPagination.vue'

const {
  filters,
  currentPage,
  pageSize,
  totalCount,
  unreadCount,
  readCount,
  filteredNotifications,
  paginatedNotifications,
  setPage,
  setPageSize,
  resetFilters,
  markAsRead,
  markAllAsRead,
  formatRelativeTime,
  formatFullDateTime,
  formatFullDate
} = useNotifications()

const tabs = computed<{ key: NotificationFilterTab, label: string, count: number }[]>(() => [
  { key: 'all', label: 'All', count: totalCount.value },
  { key: 'unread', label: 'Unread', count: unreadCount.value },
  { key: 'read', label: 'Read', count: readCount.value }
])

const typeOptions: { label: string, value: NotificationTypeFilter }[] = [
  { label: 'All types', value: 'all' },
  { label: 'Partner verification', value: 'partner-verification' },
  { label: 'Status update', value: 'status-update' },
  { label: 'Contract expiry', value: 'contract-expiry' }
]

const timeOptions: { label: string, value: NotificationTimeFilter }[] = [
  { label: 'All time', value: 'all' },
  { label: 'Last 24 hours', value: '24h' },
  { label: 'Last 7 days', value: '7d' },
  { label: 'Last 30 days', value: '30d' }
]

const isFilterActive = computed(() =>
  filters.value.tab !== 'all'
  || filters.value.type !== 'all'
  || filters.value.time !== 'all'
  || filters.value.search.trim() !== ''
)

const handleTabChange = (tab: NotificationFilterTab) => {
  filters.value = { ...filters.value, tab }
}

const handleTypeChange = (event: Event) => {
  const value = (event.target as HTMLSelectElement).value as NotificationTypeFilter
  filters.value = { ...filters.value, type: value }
}

const handleTimeChange = (event: Event) => {
  const value = (event.target as HTMLSelectElement).value as NotificationTimeFilter
  filters.value = { ...filters.value, time: value }
}

const handleOpen = (notification: Notification) => {
  markAsRead(notification.id)
  navigateTo(`/partnership/${notification.partnerId}`)
}

const handleOpenExternal = (notification: Notification) => {
  markAsRead(notification.id)
  window.open(`/partnership/${notification.partnerId}`, '_blank', 'noopener,noreferrer')
}

const handleMarkRead = (notification: Notification) => {
  markAsRead(notification.id)
}
</script>

<template>
  <div class="space-y-4">
    <NotificationsPageHeader
      :unread-count="unreadCount"
      @mark-all-read="markAllAsRead"
    />

    <section class="rounded-xl border border-[#E2E8F0] bg-white p-4 shadow-xs">
      <div class="flex flex-wrap items-center gap-3">
        <div class="relative min-w-[240px] flex-1">
          <UIcon
            name="i-lucide-search"
            class="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-slate-400"
          />
          <input
            v-model="filters.search"
            type="search"
            class="h-10 w-full rounded-lg border border-[#E2E8F0] bg-white pr-3 pl-9 text-sm text-slate-700 placeholder:text-slate-400 focus:border-[#2563EB] focus:ring-2 focus:ring-blue-100 focus:outline-none"
            placeholder="Search partner, keyword, or PIN (e.g. PIN-2026-006)..."
            aria-label="Search notifications"
          >
        </div>

        <div class="relative shrink-0">
          <select
            :value="filters.type"
            class="h-10 appearance-none rounded-lg border border-[#E2E8F0] bg-white pr-8 pl-3 text-sm font-medium text-slate-700 focus:border-[#2563EB] focus:ring-2 focus:ring-blue-100 focus:outline-none cursor-pointer"
            aria-label="Filter by notification type"
            @change="handleTypeChange"
          >
            <option
              v-for="option in typeOptions"
              :key="option.value"
              :value="option.value"
            >
              {{ option.label }}
            </option>
          </select>
          <UIcon
            name="i-lucide-chevron-down"
            class="pointer-events-none absolute top-1/2 right-2.5 h-4 w-4 -translate-y-1/2 text-slate-400"
          />
        </div>

        <div class="relative shrink-0">
          <select
            :value="filters.time"
            class="h-10 appearance-none rounded-lg border border-[#E2E8F0] bg-white pr-8 pl-3 text-sm font-medium text-slate-700 focus:border-[#2563EB] focus:ring-2 focus:ring-blue-100 focus:outline-none cursor-pointer"
            aria-label="Filter by notification time"
            @change="handleTimeChange"
          >
            <option
              v-for="option in timeOptions"
              :key="option.value"
              :value="option.value"
            >
              {{ option.label }}
            </option>
          </select>
          <UIcon
            name="i-lucide-chevron-down"
            class="pointer-events-none absolute top-1/2 right-2.5 h-4 w-4 -translate-y-1/2 text-slate-400"
          />
        </div>

        <div
          class="inline-flex shrink-0 items-center gap-1 rounded-lg border border-[#E2E8F0] bg-[#F1F5F9] p-1"
          aria-label="Filter by read status"
        >
          <button
            v-for="tab in tabs"
            :key="tab.key"
            type="button"
            class="inline-flex h-8 items-center gap-2 rounded-md px-3 text-sm font-semibold transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#2563EB] cursor-pointer"
            :class="
              filters.tab === tab.key
                ? 'bg-[#2563EB] text-white shadow-xs'
                : 'bg-transparent text-slate-600 hover:text-slate-900'
            "
            :aria-pressed="filters.tab === tab.key"
            @click="handleTabChange(tab.key)"
          >
            <span>{{ tab.label }}</span>
            <span
              class="inline-flex h-5 min-w-5 items-center justify-center rounded-full px-1.5 text-xs font-bold"
              :class="filters.tab === tab.key ? 'bg-white/20 text-white' : 'text-slate-500'"
            >
              {{ tab.count }}
            </span>
          </button>
        </div>

        <button
          type="button"
          class="inline-flex h-10 shrink-0 items-center gap-2 rounded-lg border border-[#E2E8F0] bg-white px-3 text-sm font-semibold text-slate-600 transition-colors hover:bg-slate-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#2563EB] disabled:cursor-not-allowed disabled:opacity-40 cursor-pointer"
          :disabled="!isFilterActive"
          @click="resetFilters"
        >
          <UIcon
            name="i-lucide-rotate-ccw"
            class="h-4 w-4 text-slate-500"
          />
          <span>Reset</span>
        </button>
      </div>
    </section>

    <div
      v-if="paginatedNotifications.length > 0"
      class="space-y-3"
    >
      <NotificationItem
        v-for="notification in paginatedNotifications"
        :key="notification.id"
        :notification="notification"
        :relative-time="formatRelativeTime(notification.createdAt)"
        :full-date="formatFullDateTime(notification.createdAt)"
        :contract-date="notification.contractExpiry ? formatFullDate(notification.contractExpiry.contractEndDate) : ''"
        @open="handleOpen"
        @open-external="handleOpenExternal"
        @mark-read="handleMarkRead"
      />
    </div>

    <NotificationsEmptyState
      v-else
      @reset="resetFilters"
    />

    <NotificationsPagination
      :current-page="currentPage"
      :page-size="pageSize"
      :total-items="filteredNotifications.length"
      @update:current-page="setPage"
      @update:page-size="setPageSize"
    />
  </div>
</template>
