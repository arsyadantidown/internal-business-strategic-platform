<script setup lang="ts">
interface Props {
  unreadCount: number
}

defineProps<Props>()

const emit = defineEmits<{
  (e: 'mark-all-read'): void
}>()
</script>

<template>
  <div class="flex flex-col gap-3">
    <div class="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
      <div>
        <div class="flex flex-wrap items-center gap-2">
          <h1 class="text-2xl leading-8 font-bold tracking-tight text-slate-900">
            Notifications
          </h1>
          <span
            class="inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold"
            :class="
              unreadCount > 0
                ? 'bg-[#2563EB] text-white'
                : 'bg-slate-100 text-slate-500'
            "
          >
            <span
              class="h-1.5 w-1.5 rounded-full"
              :class="unreadCount > 0 ? 'bg-white' : 'bg-slate-400'"
            />
            {{ unreadCount }} unread
          </span>
        </div>
        <p class="mt-1 max-w-2xl text-sm leading-5 text-slate-500">
          Stay updated on partner verification tasks, partnership status changes, and contract
          renewals.
        </p>
      </div>

      <div class="flex shrink-0 items-center gap-2">
        <button
          type="button"
          class="inline-flex h-10 items-center gap-2 rounded-lg border border-slate-200 bg-white px-3 text-sm font-semibold text-slate-700 shadow-xs transition-colors hover:bg-slate-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#2563EB] disabled:cursor-not-allowed disabled:opacity-40 cursor-pointer"
          :disabled="unreadCount === 0"
          aria-label="Mark all notifications as read"
          @click="emit('mark-all-read')"
        >
          <UIcon
            name="i-lucide-check-check"
            class="h-4 w-4 text-slate-500"
          />
          <span>Mark all as read</span>
        </button>
      </div>
    </div>
  </div>
</template>
