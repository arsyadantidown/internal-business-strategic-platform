<script setup lang="ts">
import { computed } from 'vue'
import type { Notification, NotificationChannel, NotificationType } from '../types/notification.types'
import type { PartnershipStatus } from '../../partnership/components/partnership-list/partnership.types'

interface Props {
  notification: Notification
  relativeTime: string
  fullDate: string
  contractDate: string
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'open' | 'open-external' | 'mark-read', notification: Notification): void
}>()

interface TypeMeta {
  icon: string
  label: string
}

const typeMeta: Record<NotificationType, TypeMeta> = {
  'partner-verification': {
    icon: 'i-lucide-user-check',
    label: 'Partner verification'
  },
  'status-update': {
    icon: 'i-lucide-refresh-cw',
    label: 'Status update'
  },
  'contract-expiry': {
    icon: 'i-lucide-calendar-clock',
    label: 'Contract expiry'
  }
}

const channelMeta: Record<NotificationChannel, { icon: string, label: string }> = {
  slack: {
    icon: 'i-simple-icons-slack',
    label: 'Slack'
  },
  email: {
    icon: 'i-lucide-mail',
    label: 'Email'
  }
}

const statusClasses: Record<PartnershipStatus, string> = {
  'Draft': 'border-slate-300 bg-slate-100 text-slate-700',
  'Under Review': 'border-amber-300 bg-amber-50 text-amber-700',
  'Active': 'border-emerald-300 bg-emerald-50 text-emerald-700',
  'Expired': 'border-orange-200 bg-orange-50 text-orange-700',
  'Terminated': 'border-rose-200 bg-rose-50 text-rose-700'
}

const statusDotClasses: Record<PartnershipStatus, string> = {
  'Draft': 'bg-slate-400',
  'Under Review': 'bg-amber-500',
  'Active': 'bg-emerald-500',
  'Expired': 'bg-orange-500',
  'Terminated': 'bg-rose-500'
}

const meta = computed(() => typeMeta[props.notification.type])

const iconClass = computed(() => {
  if (props.notification.type === 'contract-expiry') return 'bg-amber-100 text-amber-600'
  return props.notification.isRead ? 'bg-slate-100 text-slate-500' : 'bg-blue-100 text-blue-600'
})

const titleClass = computed(() => {
  if (props.notification.type === 'contract-expiry') return 'text-amber-700'
  return 'text-slate-900'
})

const menuItems = computed(() => [
  [
    {
      label: 'Open partnership',
      icon: 'i-lucide-external-link',
      onSelect: () => emit('open-external', props.notification)
    },
    ...(props.notification.isRead
      ? []
      : [{
          label: 'Mark as read',
          icon: 'i-lucide-check-check',
          onSelect: () => emit('mark-read', props.notification)
        }])
  ]
])

const statusClass = (status: PartnershipStatus) =>
  statusClasses[status] ?? 'border-slate-300 bg-slate-100 text-slate-700'

const statusDotClass = (status: PartnershipStatus) =>
  statusDotClasses[status] ?? 'bg-slate-400'

const open = () => {
  emit('open', props.notification)
}
</script>

<template>
  <div
    class="rounded-xl"
    :class="notification.isRead ? '' : 'bg-linear-to-r from-[#2563EB] via-blue-300 to-blue-100 p-px pl-0'"
  >
    <article
      class="flex cursor-pointer gap-3 rounded-[11px] p-4 transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#2563EB]"
      :class="
        notification.isRead
          ? 'border border-[#E2E8F0] bg-white hover:bg-slate-50'
          : 'border-l-4 border-l-[#2563EB] bg-[#F4F8FF] hover:bg-blue-50'
      "
      role="button"
      tabindex="0"
      :aria-label="`${notification.title}, ${meta.label}${notification.isRead ? '' : ', unread'}`"
      @click="open"
      @keydown.enter="open"
      @keydown.space.prevent="open"
    >
      <div
        class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full"
        :class="iconClass"
      >
        <UIcon
          :name="meta.icon"
          class="h-5 w-5"
        />
      </div>

      <div class="min-w-0 flex-1">
        <div class="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between sm:gap-3">
          <div class="flex min-w-0 items-start gap-2">
            <span
              v-if="!notification.isRead"
              class="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-[#2563EB]"
              aria-hidden="true"
            />
            <h3
              class="min-w-0 text-sm leading-5"
              :class="[titleClass, notification.isRead ? 'font-normal' : 'font-semibold']"
            >
              {{ notification.title }}
            </h3>
            <span class="hidden shrink-0 text-xs leading-5 font-medium text-slate-500 lg:inline">
              · {{ meta.label }}
            </span>
          </div>

          <div class="flex shrink-0 items-center gap-1">
            <span
              class="mr-1 text-xs font-medium text-slate-400"
              :title="fullDate"
            >
              {{ relativeTime }}
            </span>
            <button
              type="button"
              class="inline-flex h-7 w-7 items-center justify-center rounded-md text-slate-400 transition-colors hover:bg-white hover:text-[#2563EB] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#2563EB] cursor-pointer"
              :aria-label="`Open ${notification.partnerName} partnership in a new tab`"
              @click.stop="emit('open-external', notification)"
            >
              <UIcon
                name="i-lucide-external-link"
                class="h-4 w-4"
              />
            </button>
            <UDropdownMenu
              :items="menuItems"
              :content="{ align: 'end' }"
            >
              <button
                type="button"
                class="inline-flex h-7 w-7 items-center justify-center rounded-md text-slate-400 transition-colors hover:bg-white hover:text-slate-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#2563EB] cursor-pointer"
                aria-label="More notification actions"
                @click.stop
              >
                <UIcon
                  name="i-lucide-ellipsis"
                  class="h-4 w-4"
                />
              </button>
            </UDropdownMenu>
            <button
              v-if="!notification.isRead"
              type="button"
              class="inline-flex h-7 w-7 items-center justify-center rounded-md text-slate-400 transition-colors hover:bg-white hover:text-[#2563EB] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#2563EB] cursor-pointer"
              aria-label="Mark notification as read"
              @click.stop="emit('mark-read', notification)"
            >
              <UIcon
                name="i-lucide-mail-open-check"
                class="h-4 w-4"
              />
            </button>
          </div>
        </div>

        <p class="mt-1 text-sm leading-5 text-slate-600">
          {{ notification.description }}
        </p>

        <div class="mt-3 flex flex-wrap items-center gap-2">
          <span class="inline-flex max-w-full items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-2 py-1 text-xs font-medium text-slate-700">
            <UIcon
              name="i-lucide-building-2"
              class="h-3.5 w-3.5 shrink-0 text-slate-400"
            />
            <span class="truncate">{{ notification.partnerName }}</span>
          </span>
          <span class="inline-flex items-center rounded-lg border border-slate-200 bg-white px-2 py-1 font-mono text-xs text-slate-500">
            {{ notification.partnerId }}
          </span>

          <template v-if="notification.verification">
            <span class="text-xs font-medium text-slate-600">
              Assigned to {{ notification.verification.assignedTo }}
              ({{ notification.verification.assignedRole }})
            </span>
            <button
              type="button"
              class="inline-flex h-7 items-center gap-1.5 rounded-lg border px-2 text-xs font-semibold transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#2563EB] cursor-pointer"
              :class="
                notification.isRead
                  ? 'border-slate-200 bg-white text-slate-600 hover:bg-slate-50'
                  : 'border-blue-200 bg-white text-blue-700 hover:bg-blue-50'
              "
              @click.stop="open"
            >
              <UIcon
                name="i-lucide-eye"
                class="h-3.5 w-3.5"
              />
              Review
            </button>
          </template>

          <template v-if="notification.statusUpdate">
            <span
              class="inline-flex items-center gap-1.5 rounded-full border px-2 py-1 text-xs font-semibold"
              :class="statusClass(notification.statusUpdate.fromStatus)"
            >
              <span
                class="h-1.5 w-1.5 shrink-0 rounded-full"
                :class="statusDotClass(notification.statusUpdate.fromStatus)"
              />
              {{ notification.statusUpdate.fromStatus }}
            </span>
            <UIcon
              name="i-lucide-arrow-right"
              class="h-3.5 w-3.5 shrink-0 text-slate-400"
            />
            <span
              class="inline-flex items-center gap-1.5 rounded-full border px-2 py-1 text-xs font-semibold"
              :class="statusClass(notification.statusUpdate.toStatus)"
            >
              <span
                class="h-1.5 w-1.5 shrink-0 rounded-full"
                :class="statusDotClass(notification.statusUpdate.toStatus)"
              />
              {{ notification.statusUpdate.toStatus }}
            </span>
          </template>

          <template v-if="notification.contractExpiry">
            <span class="inline-flex items-center gap-1.5 text-xs font-medium text-slate-600">
              <UIcon
                name="i-lucide-calendar-x"
                class="h-3.5 w-3.5 text-amber-600"
              />
              Contract ends {{ contractDate }}
            </span>
            <span class="inline-flex items-center rounded-full border border-amber-300 bg-amber-50 px-2 py-1 text-xs font-semibold text-amber-700">
              30 days before expiry
            </span>
          </template>

          <div class="ml-auto flex items-center gap-1">
            <span
              v-for="channel in notification.channels"
              :key="channel"
              class="inline-flex h-6 w-6 items-center justify-center rounded-md border border-slate-200 bg-white text-slate-500"
              :title="channelMeta[channel].label"
            >
              <UIcon
                :name="channelMeta[channel].icon"
                class="h-3.5 w-3.5"
              />
            </span>
          </div>
        </div>
      </div>
    </article>
  </div>
</template>
