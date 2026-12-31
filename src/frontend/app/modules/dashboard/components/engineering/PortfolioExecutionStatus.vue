<script setup lang="ts">
import { computed } from 'vue'
import type { EngineeringStatusCount } from '../../types/engineering.types'

interface Props {
  statusCounts: EngineeringStatusCount[]
  totalProjects: number
  activeProjects: number
  overdueProjects: number
}

const props = defineProps<Props>()

const colorForCode = (code: string) => {
  switch (code) {
    case 'ON_GOING':
      return { stroke: '#2563eb', dot: 'bg-blue-600' }
    case 'CLOSED':
      return { stroke: '#10b981', dot: 'bg-emerald-500' }
    case 'ON_PROPOSAL':
      return { stroke: '#f59e0b', dot: 'bg-amber-500' }
    case 'CANCELED':
      return { stroke: '#f43f5e', dot: 'bg-rose-500' }
    default:
      return { stroke: '#64748b', dot: 'bg-slate-500' }
  }
}

const radius = 52
const circumference = 2 * Math.PI * radius

const segments = computed(() => {
  const total = props.totalProjects || 1
  let offset = 0
  return (props.statusCounts || []).map((item) => {
    const pct = (item.count / total) * 100
    const dash = (item.count / total) * circumference
    const seg = {
      ...item,
      percentage: pct.toFixed(1),
      dashArray: `${dash} ${circumference - dash}`,
      dashOffset: -offset,
      colors: colorForCode(item.code)
    }
    offset += dash
    return seg
  })
})

const overduePctOfActive = computed(() => {
  if (!props.activeProjects) return '0.0'
  return ((props.overdueProjects / props.activeProjects) * 100).toFixed(1)
})
</script>

<template>
  <div
    class="flex h-full flex-col justify-between rounded-2xl border border-slate-200/80 bg-white p-5 shadow-2xs space-y-4"
  >
    <h3 class="text-sm font-bold text-slate-900">Project Status &amp; Progression</h3>

    <div class="flex flex-col items-center gap-5 sm:flex-row sm:justify-around">
      <!-- Donut Chart SVG -->
      <div class="relative h-36 w-36 shrink-0">
        <svg viewBox="0 0 128 128" class="h-full w-full -rotate-90">
          <circle cx="64" cy="64" :r="radius" fill="none" stroke="#f1f5f9" stroke-width="14" />
          <circle
            v-for="seg in segments"
            :key="seg.id"
            cx="64"
            cy="64"
            :r="radius"
            fill="none"
            :stroke="seg.colors.stroke"
            stroke-width="14"
            :stroke-dasharray="seg.dashArray"
            :stroke-dashoffset="seg.dashOffset"
            class="transition-all duration-500"
          />
        </svg>
        <div class="absolute inset-0 flex flex-col items-center justify-center text-center">
          <span class="text-2xl font-bold leading-none text-slate-900">
            {{ totalProjects }}
          </span>
          <span class="mt-1 text-[9px] font-semibold uppercase tracking-wider text-slate-400">
            Projects
          </span>
        </div>
      </div>

      <!-- Legend -->
      <div class="space-y-3">
        <div v-for="seg in segments" :key="seg.id" class="flex items-start gap-2">
          <span class="mt-1 h-2.5 w-2.5 shrink-0 rounded-full" :class="seg.colors.dot" />
          <div>
            <p class="text-xs font-semibold text-slate-800">{{ seg.name }}</p>
            <p class="text-[11px] text-slate-500">
              {{ seg.count }} project{{ seg.count === 1 ? '' : 's' }} ({{ seg.percentage }}%)
            </p>
          </div>
        </div>
      </div>
    </div>

    <!-- Overdue Banner -->
    <div
      v-if="overdueProjects > 0"
      class="flex items-center gap-2 rounded-xl border border-amber-200 bg-amber-50/70 px-3 py-2 text-[11px] font-medium text-amber-800"
    >
      <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0 text-amber-600" />
      <span>
        {{ overdueProjects }} Overdue Projects ({{ overduePctOfActive }}% of active projects)
      </span>
    </div>
  </div>
</template>
