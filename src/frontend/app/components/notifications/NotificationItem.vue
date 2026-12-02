<script setup lang="ts">
import { computed } from 'vue'
import type { HeaderNotification } from '~/modules/notifications/types/header-notification.types'
import { formatNotificationTime } from '~/modules/notifications/utils/notification-time'

interface Props {
  notification: HeaderNotification
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'open', notification: HeaderNotification): void
}>()

const iconName = computed(() => {
  if (props.notification.type === 'status-update') return 'i-lucide-refresh-cw'
  if (props.notification.type === 'partner-verification') return 'i-lucide-user-check'
  return 'i-lucide-arrow-right'
})

const relativeTime = computed(() => formatNotificationTime(props.notification.createdAt))
</script>

<template>
  <button
    type="button"
    class="flex w-full gap-2.5 border-b border-slate-100 px-4 py-3 text-left transition-colors hover:bg-slate-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 cursor-pointer"
    :class="notification.isRead ? 'bg-white' : 'bg-blue-50/50'"
    :aria-label="`${notification.title}, ${relativeTime}${notification.isRead ? '' : ', belum dibaca'}`"
    @click="emit('open', notification)"
  >
    <span
      class="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full"
      :class="notification.isRead ? 'invisible' : 'bg-blue-600'"
    />
    <span
      class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full"
      :class="notification.isRead ? 'bg-slate-100 text-slate-600' : 'bg-blue-100 text-blue-600'"
    >
      <UIcon
        :name="iconName"
        class="h-4 w-4"
      />
    </span>

    <span class="min-w-0 flex-1">
      <span class="flex items-start justify-between gap-2">
        <span
          class="text-sm leading-5"
          :class="notification.isRead ? 'font-normal text-slate-700' : 'font-semibold text-slate-900'"
        >
          {{ notification.title }}
        </span>
        <span
          class="shrink-0 text-[11px] font-medium"
          :class="notification.isRead ? 'text-slate-400' : 'text-blue-600'"
        >
          {{ relativeTime }}
        </span>
      </span>

      <span class="mt-1 block text-xs leading-5 text-slate-500">
        {{ notification.message }}
      </span>

      <span class="mt-2 flex flex-wrap items-center gap-2">
        <code
          v-if="notification.meta?.referenceId"
          class="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-[11px] text-slate-600"
        >
          {{ notification.meta.referenceId }}
        </code>

        <template v-if="notification.meta?.fromStatus && notification.meta.toStatus">
          <NotificationsStatusBadge :status="notification.meta.fromStatus" />
          <UIcon
            name="i-lucide-arrow-right"
            class="h-3 w-3 shrink-0 text-slate-400"
          />
          <NotificationsStatusBadge :status="notification.meta.toStatus" />
        </template>

        <span
          v-if="notification.meta?.assignedTo"
          class="text-xs text-slate-600"
        >
          Ditugaskan ke: <span class="font-semibold text-slate-800">{{ notification.meta.assignedTo }}</span>
        </span>

        <span
          v-if="notification.meta?.actionLabel"
          class="ml-auto inline-flex items-center gap-1 rounded-lg bg-blue-600 px-2.5 py-1.5 text-xs font-semibold text-white"
        >
          <UIcon
            name="i-lucide-file-text"
            class="h-3.5 w-3.5"
          />
          {{ notification.meta.actionLabel }}
        </span>
      </span>
    </span>
  </button>
</template>
