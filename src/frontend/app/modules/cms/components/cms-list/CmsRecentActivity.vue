<script setup lang="ts">
import { computed } from 'vue'
import type { CmsActivityEntityType, CmsActivityItem } from '../../types/cms-activity.types'
import { formatCmsShortDateTime } from '../../utils/cmsFormat'

interface Props {
  activities: CmsActivityItem[]
  entityType: CmsActivityEntityType
  isLoading?: boolean
}

const props = defineProps<Props>()

const actionStyles: Record<
  string,
  { label: string; icon: string; iconClass: string; labelClass: string }
> = {
  CREATED: {
    label: 'Created',
    icon: 'i-lucide-file-plus-2',
    iconClass: 'bg-blue-50 text-blue-600',
    labelClass: 'text-blue-600'
  },
  UPDATED: {
    label: 'Updated',
    icon: 'i-lucide-pencil',
    iconClass: 'bg-amber-50 text-amber-600',
    labelClass: 'text-amber-600'
  },
  DELETED: {
    label: 'Deleted',
    icon: 'i-lucide-trash-2',
    iconClass: 'bg-rose-50 text-rose-600',
    labelClass: 'text-rose-600'
  },
  EXPORTED: {
    label: 'Exported',
    icon: 'i-lucide-download',
    iconClass: 'bg-teal-50 text-teal-600',
    labelClass: 'text-teal-600'
  },
  IMPORTED: {
    label: 'Imported',
    icon: 'i-lucide-upload',
    iconClass: 'bg-indigo-50 text-indigo-600',
    labelClass: 'text-indigo-600'
  }
}

const getStyle = (action: string) =>
  actionStyles[action] ?? {
    label: action,
    icon: 'i-lucide-activity',
    iconClass: 'bg-slate-100 text-slate-600',
    labelClass: 'text-slate-600'
  }

const formatDetail = (item: CmsActivityItem): string => {
  const changes = item.details?.changes
  if (!changes) return ''
  const fields = Object.keys(changes)
  if (!fields.length) return ''
  return `Updated: ${fields.map((f) => f.replaceAll('_', ' ')).join(', ')}`
}

const latestActivities = computed(() => props.activities.slice(0, 4))
</script>

<template>
  <section class="rounded-xl border border-slate-200/80 bg-white p-4 shadow-xs">
    <div class="mb-3 flex items-center justify-between gap-3 border-b border-slate-100 pb-2.5">
      <div class="flex items-center gap-2">
        <div class="flex h-7 w-7 items-center justify-center rounded-lg bg-blue-50 text-blue-600">
          <UIcon name="i-lucide-activity" class="h-3.5 w-3.5" />
        </div>
        <div>
          <h2 class="text-xs font-bold tracking-tight text-slate-900">Recent Activity</h2>
          <p class="text-[10px] text-slate-400">
            Latest {{ entityType === 'PROJECT' ? 'portfolio' : 'partnership' }} updates.
          </p>
        </div>
      </div>

      <span
        class="inline-flex items-center rounded-full border px-2 py-0.5 text-[10px] font-semibold"
        :class="
          entityType === 'PROJECT'
            ? 'border-blue-200 bg-blue-50 text-blue-600'
            : 'border-violet-200 bg-violet-50 text-violet-600'
        "
      >
        {{ entityType === 'PROJECT' ? 'Portfolio' : 'Partnership' }}
      </span>
    </div>

    <div v-if="isLoading" class="grid grid-cols-1 gap-2 sm:grid-cols-2 xl:grid-cols-4">
      <div
        v-for="i in 4"
        :key="i"
        class="h-20 animate-pulse rounded-lg border border-slate-100 bg-slate-50"
      />
    </div>

    <div
      v-else-if="latestActivities.length > 0"
      class="grid grid-cols-1 gap-2 sm:grid-cols-2 xl:grid-cols-4"
    >
      <article
        v-for="activity in latestActivities"
        :key="activity.id"
        class="flex min-w-0 items-start gap-2.5 rounded-lg border border-slate-100 bg-slate-50/60 p-2.5"
      >
        <div
          class="flex h-7 w-7 shrink-0 items-center justify-center rounded-md"
          :class="getStyle(activity.action).iconClass"
        >
          <UIcon :name="getStyle(activity.action).icon" class="h-3.5 w-3.5" />
        </div>

        <div class="min-w-0 flex-1">
          <div class="flex items-center gap-1.5">
            <span
              class="text-[10px] font-bold tracking-wide uppercase"
              :class="getStyle(activity.action).labelClass"
            >
              {{ getStyle(activity.action).label }}
            </span>
          </div>
          <p class="truncate text-[10px] font-medium text-slate-400">
            {{ activity.actor?.name || 'System' }}
          </p>
          <p
            class="mt-0.5 truncate text-[11px] font-semibold text-slate-700"
            :title="activity.entity?.name"
          >
            {{ activity.entity?.name || '-' }}
          </p>
          <p
            v-if="formatDetail(activity)"
            class="truncate text-[10px] text-slate-400"
            :title="formatDetail(activity)"
          >
            {{ formatDetail(activity) }}
          </p>
          <p class="text-[10px] text-slate-400">
            {{ formatCmsShortDateTime(activity.date) }}
          </p>
        </div>
      </article>
    </div>

    <div
      v-else
      class="flex items-center justify-center gap-2 rounded-lg border border-dashed border-slate-200 py-5 text-xs text-slate-400"
    >
      <UIcon name="i-lucide-activity" class="h-4 w-4" />
      <span>No content activity yet.</span>
    </div>
  </section>
</template>
