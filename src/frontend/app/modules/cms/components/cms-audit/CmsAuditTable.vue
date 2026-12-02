<script setup lang="ts">
import type { CmsActivityItem, CmsActivityKind, CmsActivityType } from '../../types/cms.types'
import { formatCmsDateTime } from '../../utils/cmsFormat'

interface Props {
  items: CmsActivityItem[]
}

defineProps<Props>()

const activityTypeStyles: Record<CmsActivityType, { label: string; icon: string; className: string }> = {
  'created': {
    label: 'Created',
    icon: 'i-lucide-plus',
    className: 'border-blue-200 bg-blue-50 text-blue-700'
  },
  'updated': {
    label: 'Updated',
    icon: 'i-lucide-pencil',
    className: 'border-amber-200 bg-amber-50 text-amber-700'
  },
  'scheduled': {
    label: 'Scheduled',
    icon: 'i-lucide-calendar-clock',
    className: 'border-sky-200 bg-sky-50 text-sky-700'
  },
  'published': {
    label: 'Published',
    icon: 'i-lucide-send',
    className: 'border-emerald-200 bg-emerald-50 text-emerald-700'
  },
  'archived': {
    label: 'Archived',
    icon: 'i-lucide-archive',
    className: 'border-slate-200 bg-slate-100 text-slate-600'
  },
  'deleted': {
    label: 'Deleted',
    icon: 'i-lucide-trash-2',
    className: 'border-rose-200 bg-rose-50 text-rose-700'
  },
  'stage-changed': {
    label: 'Stage Changed',
    icon: 'i-lucide-columns-3',
    className: 'border-violet-200 bg-violet-50 text-violet-700'
  },
  'exported': {
    label: 'Exported',
    icon: 'i-lucide-download',
    className: 'border-teal-200 bg-teal-50 text-teal-700'
  }
}

const activityKindStyles: Record<CmsActivityKind, { label: string; className: string }> = {
  portfolio: {
    label: 'Portfolio',
    className: 'border-blue-200 bg-blue-50 text-blue-600'
  },
  partnership: {
    label: 'Partnership',
    className: 'border-amber-200 bg-amber-50/70 text-amber-700'
  },
  workflow: {
    label: 'Workflow',
    className: 'border-indigo-200 bg-indigo-50 text-indigo-600'
  }
}

const getInitials = (name: string) => {
  const parts = name.trim().split(/\s+/).filter(Boolean)
  if (parts.length === 0) return 'AD'
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase()
  return `${parts[0][0]}${parts[1][0]}`.toUpperCase()
}
</script>

<template>
  <div class="overflow-hidden rounded-xl border border-slate-200/80 bg-white shadow-xs">
    <div class="overflow-x-auto">
      <table class="w-full min-w-[780px] text-left text-xs">
        <thead class="border-b border-slate-100 bg-slate-50/70">
          <tr>
            <th class="px-5 py-3 text-[10px] font-semibold tracking-wider text-slate-500 uppercase">
              Timestamp
            </th>
            <th class="px-4 py-3 text-[10px] font-semibold tracking-wider text-slate-500 uppercase">
              Actor
            </th>
            <th class="px-4 py-3 text-[10px] font-semibold tracking-wider text-slate-500 uppercase">
              Module
            </th>
            <th class="px-4 py-3 text-[10px] font-semibold tracking-wider text-slate-500 uppercase">
              Action
            </th>
            <th class="px-4 py-3 text-[10px] font-semibold tracking-wider text-slate-500 uppercase">
              Subject
            </th>
            <th class="px-5 py-3 text-[10px] font-semibold tracking-wider text-slate-500 uppercase">
              Detail
            </th>
          </tr>
        </thead>

        <tbody
          v-if="items.length === 0"
          class="divide-y divide-slate-100"
        >
          <tr>
            <td
              colspan="6"
              class="px-5 py-12 text-center text-xs text-slate-400"
            >
              No audit log entries match the current filters.
            </td>
          </tr>
        </tbody>

        <tbody
          v-else
          class="divide-y divide-slate-100"
        >
          <tr
            v-for="item in items"
            :key="item.id"
            class="transition-colors hover:bg-slate-50/70"
          >
            <!-- Timestamp + Entry ID -->
            <td class="px-5 py-3.5 whitespace-nowrap">
              <div class="font-semibold text-slate-800">
                {{ formatCmsDateTime(item.timestamp) }}
              </div>
              <div class="mt-0.5 font-mono text-[10px] text-slate-400">
                {{ item.id }}
              </div>
            </td>

            <!-- Actor -->
            <td class="px-4 py-3.5 whitespace-nowrap">
              <div class="flex items-center gap-2.5">
                <span class="flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-slate-200 bg-slate-50 text-[10px] font-bold text-slate-700">
                  {{ getInitials(item.actor || 'Admin') }}
                </span>
                <div>
                  <div class="font-semibold text-slate-800">
                    {{ item.actor || 'Admin' }}
                  </div>
                  <div class="text-[10px] text-slate-400">
                    Super Admin
                  </div>
                </div>
              </div>
            </td>

            <!-- Module -->
            <td class="px-4 py-3.5 whitespace-nowrap">
              <span
                class="inline-flex items-center rounded-full border px-2.5 py-0.5 text-[11px] font-semibold"
                :class="activityKindStyles[item.kind]?.className || 'border-slate-200 bg-slate-50 text-slate-600'"
              >
                {{ activityKindStyles[item.kind]?.label || item.kind }}
              </span>
            </td>

            <!-- Action -->
            <td class="px-4 py-3.5 whitespace-nowrap">
              <span
                class="inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold"
                :class="activityTypeStyles[item.type]?.className || 'border-slate-200 bg-slate-50 text-slate-600'"
              >
                <UIcon
                  :name="activityTypeStyles[item.type]?.icon || 'i-lucide-activity'"
                  class="h-3 w-3"
                />
                <span>{{ activityTypeStyles[item.type]?.label || item.type }}</span>
              </span>
            </td>

            <!-- Subject -->
            <td class="px-4 py-3.5">
              <span class="font-semibold text-slate-800">
                {{ item.contentTitle }}
              </span>
            </td>

            <!-- Detail -->
            <td class="px-5 py-3.5 text-slate-500 max-w-xs">
              {{ item.detail || '-' }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div
      v-if="$slots.footer"
      class="border-t border-slate-100 px-5 py-3"
    >
      <slot name="footer" />
    </div>
  </div>
</template>
