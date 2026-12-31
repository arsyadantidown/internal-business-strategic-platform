<script setup lang="ts">
import type { CmsActivityItem } from '../../types/cms-activity.types'
import { formatCmsDateTime } from '../../utils/cmsFormat'

interface Props {
  items: CmsActivityItem[]
  isLoading?: boolean
}

defineProps<Props>()

const actionStyles: Record<string, { label: string; icon: string; className: string }> = {
  CREATED: {
    label: 'Created',
    icon: 'i-lucide-plus',
    className: 'border-blue-200 bg-blue-50 text-blue-700'
  },
  UPDATED: {
    label: 'Updated',
    icon: 'i-lucide-pencil',
    className: 'border-amber-200 bg-amber-50 text-amber-700'
  },
  DELETED: {
    label: 'Deleted',
    icon: 'i-lucide-trash-2',
    className: 'border-rose-200 bg-rose-50 text-rose-700'
  },
  EXPORTED: {
    label: 'Exported',
    icon: 'i-lucide-download',
    className: 'border-teal-200 bg-teal-50 text-teal-700'
  },
  IMPORTED: {
    label: 'Imported',
    icon: 'i-lucide-upload',
    className: 'border-indigo-200 bg-indigo-50 text-indigo-700'
  }
}

const entityTypeStyles: Record<string, { label: string; className: string }> = {
  PROJECT: {
    label: 'Portfolio',
    className: 'border-blue-200 bg-blue-50 text-blue-600'
  },
  PARTNERSHIP: {
    label: 'Partnership',
    className: 'border-violet-200 bg-violet-50 text-violet-700'
  }
}

const getActionStyle = (action: string) =>
  actionStyles[action] ?? {
    label: action,
    icon: 'i-lucide-activity',
    className: 'border-slate-200 bg-slate-50 text-slate-600'
  }

const getEntityStyle = (entityType: string) =>
  entityTypeStyles[entityType] ?? {
    label: entityType,
    className: 'border-slate-200 bg-slate-50 text-slate-600'
  }

const getInitials = (name: string) => {
  const parts = name.trim().split(/\s+/).filter(Boolean)
  if (parts.length === 0) return 'AD'
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase()
  return `${parts[0][0]}${parts[1][0]}`.toUpperCase()
}

const isUuid = (val: unknown) =>
  typeof val === 'string' &&
  /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(val)

const formatLabel = (field: string) => field.replaceAll('_', ' ')

const formatValue = (val: unknown) => {
  if (val === null || val === undefined || val === '') return '-'
  if (typeof val === 'boolean') return val ? 'Yes' : 'No'
  return String(val)
}

const formatDetail = (item: CmsActivityItem): string => {
  const changes = item.details?.changes
  if (!changes) return '-'
  const entries = Object.entries(changes)
  if (entries.length === 0) return '-'

  // Jika cuma 1 field berubah
  if (entries.length === 1) {
    const [field, change] = entries[0]
    if (field === 'documents') return 'Document changed'
    if (
      !isUuid(change.old) &&
      !isUuid(change.new) &&
      typeof change.old !== 'object' &&
      typeof change.new !== 'object'
    ) {
      return `${formatLabel(field)}: ${formatValue(change.old)} → ${formatValue(change.new)}`
    }
    return `Updated: ${formatLabel(field)}`
  }

  // Jika banyak field berubah -> tampilkan ringkas agar tabel tetap rapi
  return `Updated ${entries.length} fields: ${entries.map(([f]) => formatLabel(f)).join(', ')}`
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

        <tbody v-if="isLoading" class="divide-y divide-slate-100">
          <tr>
            <td colspan="6" class="px-5 py-12 text-center text-xs text-slate-400">
              <UIcon
                name="i-lucide-loader-2"
                class="mx-auto mb-2 h-5 w-5 animate-spin text-blue-600"
              />
              Loading audit log entries...
            </td>
          </tr>
        </tbody>

        <tbody v-else-if="items.length === 0" class="divide-y divide-slate-100">
          <tr>
            <td colspan="6" class="px-5 py-12 text-center text-xs text-slate-400">
              No audit log entries match the current filters.
            </td>
          </tr>
        </tbody>

        <tbody v-else class="divide-y divide-slate-100">
          <tr v-for="item in items" :key="item.id" class="transition-colors hover:bg-slate-50/70">
            <!-- Timestamp + Entry ID -->
            <td class="whitespace-nowrap px-5 py-3.5">
              <div class="font-semibold text-slate-800">
                {{ formatCmsDateTime(item.date) }}
              </div>
              <div
                class="mt-0.5 max-w-[180px] truncate font-mono text-[10px] text-slate-400"
                :title="item.id"
              >
                {{ item.id }}
              </div>
            </td>

            <!-- Actor -->
            <td class="whitespace-nowrap px-4 py-3.5">
              <div class="flex items-center gap-2.5">
                <span
                  class="flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-slate-200 bg-slate-50 text-[10px] font-bold text-slate-700"
                >
                  {{ getInitials(item.actor?.name || 'System') }}
                </span>
                <div>
                  <div class="font-semibold text-slate-800">
                    {{ item.actor?.name || 'System' }}
                  </div>
                  <div class="text-[10px] text-slate-400">
                    {{ item.actor?.role_name || '-' }}
                  </div>
                </div>
              </div>
            </td>

            <!-- Module -->
            <td class="whitespace-nowrap px-4 py-3.5">
              <span
                class="inline-flex items-center rounded-full border px-2.5 py-0.5 text-[11px] font-semibold"
                :class="getEntityStyle(item.entity_type).className"
              >
                {{ getEntityStyle(item.entity_type).label }}
              </span>
            </td>

            <!-- Action -->
            <td class="whitespace-nowrap px-4 py-3.5">
              <span
                class="inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold"
                :class="getActionStyle(item.action).className"
              >
                <UIcon :name="getActionStyle(item.action).icon" class="h-3 w-3" />
                <span>{{ getActionStyle(item.action).label }}</span>
              </span>
            </td>

            <!-- Subject -->
            <td class="px-4 py-3.5">
              <span class="font-semibold text-slate-800">
                {{ item.entity?.name || '-' }}
              </span>
            </td>

            <!-- Detail -->
            <td class="max-w-xs px-5 py-3.5 text-slate-500" :title="formatDetail(item)">
              <span class="line-clamp-2">{{ formatDetail(item) }}</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="$slots.footer" class="border-t border-slate-100 px-5 py-3">
      <slot name="footer" />
    </div>
  </div>
</template>
