<script setup lang="ts">
import type { CmsActivityKind, CmsActivityType } from '../../types/cms.types'

interface Props {
  search: string
  dateFrom: string
  dateTo: string
  kindFilter: 'all' | CmsActivityKind
  typeFilter: 'all' | CmsActivityType
  totalMatching: number
}

defineProps<Props>()

const emit = defineEmits<{
  (e: 'update:search' | 'update:dateFrom' | 'update:dateTo', value: string): void
  (e: 'update:kindFilter', value: 'all' | CmsActivityKind): void
  (e: 'update:typeFilter', value: 'all' | CmsActivityType): void
}>()

const activityTypeOptions: { label: string; value: CmsActivityType }[] = [
  { label: 'Created', value: 'created' },
  { label: 'Updated', value: 'updated' },
  { label: 'Scheduled', value: 'scheduled' },
  { label: 'Published', value: 'published' },
  { label: 'Archived', value: 'archived' },
  { label: 'Deleted', value: 'deleted' },
  { label: 'Stage Changed', value: 'stage-changed' },
  { label: 'Exported', value: 'exported' }
]
</script>

<template>
  <div class="flex flex-wrap items-center gap-2.5 rounded-xl border border-slate-200/80 bg-white p-3.5 shadow-xs">
    <!-- Search -->
    <div class="relative min-w-[220px] flex-1">
      <UIcon
        name="i-lucide-search"
        class="pointer-events-none absolute top-1/2 left-3 h-3.5 w-3.5 -translate-y-1/2 text-slate-400"
      />
      <input
        :value="search"
        type="text"
        placeholder="Search subject, detail, actor, or entry ID..."
        class="h-9 w-full rounded-lg border border-slate-200 bg-white pr-3 pl-8.5 text-xs text-slate-700 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
        @input="emit('update:search', ($event.target as HTMLInputElement).value)"
      >
    </div>

    <!-- Date Range -->
    <div class="flex items-center gap-1.5">
      <input
        :value="dateFrom"
        type="date"
        aria-label="Date from"
        class="h-9 rounded-lg border border-slate-200 bg-white px-2.5 text-xs text-slate-700 focus:border-blue-500 focus:outline-none"
        @input="emit('update:dateFrom', ($event.target as HTMLInputElement).value)"
      >
      <span class="text-xs text-slate-400">-</span>
      <input
        :value="dateTo"
        type="date"
        aria-label="Date to"
        class="h-9 rounded-lg border border-slate-200 bg-white px-2.5 text-xs text-slate-700 focus:border-blue-500 focus:outline-none"
        @input="emit('update:dateTo', ($event.target as HTMLInputElement).value)"
      >
    </div>

    <!-- Module Filter -->
    <select
      :value="kindFilter"
      aria-label="Filter by module"
      class="h-9 cursor-pointer rounded-lg border border-slate-200 bg-white px-3 text-xs font-medium text-slate-700 focus:border-blue-500 focus:outline-none"
      @change="emit('update:kindFilter', ($event.target as HTMLSelectElement).value as 'all' | CmsActivityKind)"
    >
      <option value="all">
        All modules
      </option>
      <option value="portfolio">
        Portfolio
      </option>
      <option value="partnership">
        Partnership
      </option>
      <option value="workflow">
        Workflow
      </option>
    </select>

    <!-- Action Filter -->
    <select
      :value="typeFilter"
      aria-label="Filter by action"
      class="h-9 cursor-pointer rounded-lg border border-slate-200 bg-white px-3 text-xs font-medium text-slate-700 focus:border-blue-500 focus:outline-none"
      @change="emit('update:typeFilter', ($event.target as HTMLSelectElement).value as 'all' | CmsActivityType)"
    >
      <option value="all">
        All actions
      </option>
      <option
        v-for="opt in activityTypeOptions"
        :key="opt.value"
        :value="opt.value"
      >
        {{ opt.label }}
      </option>
    </select>

    <!-- Matching Count -->
    <span class="ml-auto text-xs font-medium text-slate-500 whitespace-nowrap">
      {{ totalMatching }} matching entries
    </span>
  </div>
</template>
