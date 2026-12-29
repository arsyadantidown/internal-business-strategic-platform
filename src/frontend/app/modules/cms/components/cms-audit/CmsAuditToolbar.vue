<script setup lang="ts">
import type { CmsActivityAction, CmsActivityEntityType } from '../../types/cms-activity.types'

interface Props {
  search: string
  dateFrom: string
  dateTo: string
  entityTypeFilter: '' | CmsActivityEntityType
  actionFilter: '' | CmsActivityAction
  totalMatching: number
}

defineProps<Props>()

const emit = defineEmits<{
  (e: 'update:search' | 'update:dateFrom' | 'update:dateTo', value: string): void
  (e: 'update:entityTypeFilter', value: '' | CmsActivityEntityType): void
  (e: 'update:actionFilter', value: '' | CmsActivityAction): void
}>()

const entityTypeOptions: { label: string; value: CmsActivityEntityType }[] = [
  { label: 'Portfolio (Project)', value: 'PROJECT' },
  { label: 'Partnership', value: 'PARTNERSHIP' }
]

const actionOptions: { label: string; value: CmsActivityAction }[] = [
  { label: 'Created', value: 'CREATED' },
  { label: 'Updated', value: 'UPDATED' },
  { label: 'Deleted', value: 'DELETED' },
  { label: 'Exported', value: 'EXPORTED' },
  { label: 'Imported', value: 'IMPORTED' }
]
</script>

<template>
  <div
    class="flex flex-wrap items-center gap-2.5 rounded-xl border border-slate-200/80 bg-white p-3.5 shadow-xs"
  >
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
      />
    </div>

    <!-- Date Range -->
    <div class="flex items-center gap-1.5">
      <input
        :value="dateFrom"
        type="date"
        aria-label="Date from"
        class="h-9 rounded-lg border border-slate-200 bg-white px-2.5 text-xs text-slate-700 focus:border-blue-500 focus:outline-none"
        @input="emit('update:dateFrom', ($event.target as HTMLInputElement).value)"
      />
      <span class="text-xs text-slate-400">-</span>
      <input
        :value="dateTo"
        type="date"
        aria-label="Date to"
        class="h-9 rounded-lg border border-slate-200 bg-white px-2.5 text-xs text-slate-700 focus:border-blue-500 focus:outline-none"
        @input="emit('update:dateTo', ($event.target as HTMLInputElement).value)"
      />
    </div>

    <!-- Module / Entity Type Filter (API: entity_type) -->
    <select
      :value="entityTypeFilter"
      aria-label="Filter by module"
      class="h-9 cursor-pointer rounded-lg border border-slate-200 bg-white px-3 text-xs font-medium text-slate-700 focus:border-blue-500 focus:outline-none"
      @change="
        emit(
          'update:entityTypeFilter',
          ($event.target as HTMLSelectElement).value as '' | CmsActivityEntityType
        )
      "
    >
      <option value="">All modules</option>
      <option v-for="opt in entityTypeOptions" :key="opt.value" :value="opt.value">
        {{ opt.label }}
      </option>
    </select>

    <!-- Action Filter (API: action) -->
    <select
      :value="actionFilter"
      aria-label="Filter by action"
      class="h-9 cursor-pointer rounded-lg border border-slate-200 bg-white px-3 text-xs font-medium text-slate-700 focus:border-blue-500 focus:outline-none"
      @change="
        emit(
          'update:actionFilter',
          ($event.target as HTMLSelectElement).value as '' | CmsActivityAction
        )
      "
    >
      <option value="">All actions</option>
      <option v-for="opt in actionOptions" :key="opt.value" :value="opt.value">
        {{ opt.label }}
      </option>
    </select>

    <!-- Matching Count -->
    <span class="ml-auto whitespace-nowrap text-xs font-medium text-slate-500">
      {{ totalMatching }} matching entries
    </span>
  </div>
</template>
