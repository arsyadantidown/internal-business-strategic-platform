<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  totalEntries: number
  contentActivity: number
  workflowActivity: number
  exportsCount: number
}

const props = defineProps<Props>()

const stats = computed(() => [
  {
    key: 'total',
    label: 'TOTAL ENTRIES',
    value: props.totalEntries,
    hint: 'All recorded audit events',
    icon: 'i-lucide-file-text',
    iconTone: 'bg-slate-100 text-slate-600',
    valueTone: 'text-slate-900'
  },
  {
    key: 'content',
    label: 'CONTENT ACTIVITY',
    value: props.contentActivity,
    hint: 'Published & updated items',
    icon: 'i-lucide-file-pen-line',
    iconTone: 'bg-blue-50 text-blue-600',
    valueTone: 'text-blue-600'
  },
  {
    key: 'workflow',
    label: 'WORKFLOW ACTIVITY',
    value: props.workflowActivity,
    hint: 'Stage & override changes',
    icon: 'i-lucide-columns-3',
    iconTone: 'bg-violet-50 text-violet-600',
    valueTone: 'text-violet-600'
  },
  {
    key: 'exports',
    label: 'EXPORTS',
    value: props.exportsCount,
    hint: 'CSV & PDF log downloads',
    icon: 'i-lucide-download',
    iconTone: 'bg-emerald-50 text-emerald-600',
    valueTone: 'text-emerald-600'
  }
])
</script>

<template>
  <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
    <article
      v-for="stat in stats"
      :key="stat.key"
      class="flex flex-col justify-between rounded-xl border border-slate-200/80 bg-white p-4 shadow-xs"
    >
      <div class="flex items-center justify-between gap-2">
        <p class="text-[11px] font-semibold tracking-wide text-slate-500 uppercase">
          {{ stat.label }}
        </p>
        <div
          class="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg"
          :class="stat.iconTone"
        >
          <UIcon
            :name="stat.icon"
            class="h-3.5 w-3.5"
          />
        </div>
      </div>

      <p
        class="mt-2 text-2xl font-bold leading-7"
        :class="stat.valueTone"
      >
        {{ stat.value }}
      </p>

      <p class="mt-1 truncate text-[11px] font-medium text-slate-400">
        {{ stat.hint }}
      </p>
    </article>
  </div>
</template>
