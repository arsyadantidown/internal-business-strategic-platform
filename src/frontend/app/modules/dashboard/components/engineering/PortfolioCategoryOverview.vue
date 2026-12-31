<script setup lang="ts">
import { computed, ref } from 'vue'
import type { EngineeringIndustryItem } from '../../types/engineering.types'

interface Props {
  items: EngineeringIndustryItem[]
  totalProjects: number
}

const props = defineProps<Props>()

const searchQuery = ref('')

const barPalette = [
  'bg-blue-600',
  'bg-teal-500',
  'bg-purple-500',
  'bg-cyan-500',
  'bg-slate-500',
  'bg-indigo-500',
  'bg-slate-400'
]

const filteredItems = computed(() => {
  const q = searchQuery.value.trim().toLowerCase()
  if (!q) return props.items
  return props.items.filter((item) => item.name.toLowerCase().includes(q))
})

const maxCount = computed(() => {
  return Math.max(...props.items.map((i) => i.project_count), 1)
})

const getPercentage = (count: number) => {
  if (!props.totalProjects) return '0.0'
  return ((count / props.totalProjects) * 100).toFixed(1)
}
</script>

<template>
  <div class="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-2xs space-y-4">
    <!-- Header + Search -->
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <h3 class="text-sm font-bold text-slate-900">Projects by Industry Vertical</h3>
        <p class="text-[11px] text-slate-500">
          Distribution across active industry categories ({{ totalProjects }} projects total)
        </p>
      </div>

      <div class="relative w-full sm:w-56">
        <UIcon
          name="i-lucide-search"
          class="pointer-events-none absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-400"
        />
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search industry..."
          class="h-8 w-full rounded-lg border border-slate-200 bg-white pl-8 pr-3 text-xs text-slate-700 outline-none transition-colors focus:border-blue-500"
        />
      </div>
    </div>

    <!-- Horizontal Bars -->
    <div v-if="filteredItems.length" class="space-y-3">
      <div
        v-for="(item, idx) in filteredItems"
        :key="item.id"
        class="grid grid-cols-12 items-center gap-3 text-xs"
      >
        <span
          class="col-span-5 truncate font-medium text-slate-700 sm:col-span-3"
          :title="item.name"
        >
          {{ item.name }}
        </span>

        <div class="col-span-4 h-3 overflow-hidden rounded-full bg-slate-100 sm:col-span-7">
          <div
            class="h-full rounded-full transition-all duration-500"
            :class="barPalette[idx % barPalette.length]"
            :style="{ width: `${(item.project_count / maxCount) * 100}%` }"
          />
        </div>

        <span
          class="col-span-3 text-right text-[11px] text-slate-500 sm:col-span-2 whitespace-nowrap"
        >
          <strong class="font-semibold text-slate-800">
            {{ item.project_count }} project{{ item.project_count === 1 ? '' : 's' }}
          </strong>
          ({{ getPercentage(item.project_count) }}%)
        </span>
      </div>
    </div>

    <div v-else class="py-6 text-center text-xs text-slate-400">
      No matching industry verticals found.
    </div>

    <div class="border-t border-slate-100 pt-3">
      <span
        class="inline-flex items-center rounded-md bg-slate-100 px-2.5 py-1 text-[10px] font-medium text-slate-600"
      >
        Showing {{ filteredItems.length }} Industry Verticals • {{ totalProjects }} Total Projects
      </span>
    </div>
  </div>
</template>
