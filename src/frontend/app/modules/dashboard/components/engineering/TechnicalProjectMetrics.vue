<script setup lang="ts">
import { computed } from 'vue'
import type { EngineeringDashboardSummary } from '../../types/engineering.types'

interface Props {
  summary: EngineeringDashboardSummary | null
}

const props = defineProps<Props>()

const overduePercentOfActive = computed(() => {
  const s = props.summary
  if (!s || !s.active_projects) return '0.0'
  return ((s.overdue_projects / s.active_projects) * 100).toFixed(1)
})

const onTrackProjects = computed(() => {
  const s = props.summary
  if (!s) return 0
  return Math.max(0, s.active_projects - s.overdue_projects)
})

const onTrackRate = computed(() => Number(props.summary?.on_track_rate ?? 0))
const completionRate = computed(() => Number(props.summary?.completion_rate ?? 0))
</script>

<template>
  <div class="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-4">
    <!-- Total Projects -->
    <div class="rounded-2xl border border-slate-200/80 bg-white p-4 shadow-2xs space-y-3">
      <div class="flex items-start gap-3">
        <div
          class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-600"
        >
          <UIcon name="i-lucide-folder" class="h-4.5 w-4.5" />
        </div>
        <div>
          <p class="text-[11px] font-medium text-slate-500">Total Projects</p>
          <p class="text-2xl font-bold tracking-tight text-slate-900">
            {{ summary?.total_projects ?? 0 }}
          </p>
        </div>
      </div>
      <div class="flex flex-wrap items-center gap-1.5">
        <span
          class="rounded-full bg-emerald-50 px-2 py-0.5 text-[10px] font-semibold text-emerald-700"
        >
          {{ summary?.active_projects ?? 0 }} Active
        </span>
        <span
          class="rounded-full bg-slate-100 px-2 py-0.5 text-[10px] font-semibold text-slate-600"
        >
          {{ summary?.completed_projects ?? 0 }} Completed
        </span>
      </div>
    </div>

    <!-- Overdue Projects -->
    <div class="rounded-2xl border border-slate-200/80 bg-white p-4 shadow-2xs space-y-2.5">
      <div class="flex items-start gap-3">
        <div
          class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-rose-50 text-rose-500"
        >
          <UIcon name="i-lucide-clock-alert" class="h-4.5 w-4.5" />
        </div>
        <div>
          <p class="text-[11px] font-medium text-slate-500">Overdue Projects</p>
          <p class="text-2xl font-bold tracking-tight text-slate-900">
            {{ summary?.overdue_projects ?? 0 }}
          </p>
        </div>
      </div>
      <div
        v-if="(summary?.overdue_projects ?? 0) > 0"
        class="inline-flex items-center gap-1 rounded-md bg-rose-50 px-2 py-0.5 text-[10px] font-semibold text-rose-600"
      >
        <UIcon name="i-lucide-alert-triangle" class="h-3 w-3 shrink-0" />
        <span>{{ summary?.overdue_projects }} Projects Overdue</span>
      </div>
      <p class="text-[10px] text-slate-500">
        Needs Attention • {{ overduePercentOfActive }}% of Active
      </p>
    </div>

    <!-- On-Track Rate -->
    <div class="rounded-2xl border border-slate-200/80 bg-white p-4 shadow-2xs space-y-3">
      <div class="flex items-start gap-3">
        <div
          class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-600"
        >
          <UIcon name="i-lucide-check-circle-2" class="h-4.5 w-4.5" />
        </div>
        <div>
          <p class="text-[11px] font-medium text-slate-500">On-Track Rate</p>
          <p class="text-2xl font-bold tracking-tight text-slate-900">
            {{ onTrackRate.toFixed(1) }}%
          </p>
        </div>
      </div>
      <div class="space-y-1.5">
        <div class="h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
          <div
            class="h-full rounded-full bg-blue-600 transition-all duration-500"
            :style="{ width: `${Math.min(100, Math.max(0, onTrackRate))}%` }"
          />
        </div>
        <p class="text-[10px] text-slate-500">
          {{ onTrackProjects }} Projects On Track (of {{ summary?.active_projects ?? 0 }} Active)
        </p>
      </div>
    </div>

    <!-- Completion Rate -->
    <div class="rounded-2xl border border-slate-200/80 bg-white p-4 shadow-2xs space-y-3">
      <div class="flex items-start gap-3">
        <div
          class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-emerald-50 text-emerald-600"
        >
          <UIcon name="i-lucide-badge-check" class="h-4.5 w-4.5" />
        </div>
        <div>
          <p class="text-[11px] font-medium text-slate-500">Completion Rate</p>
          <p class="text-2xl font-bold tracking-tight text-slate-900">
            {{ completionRate.toFixed(1) }}%
          </p>
        </div>
      </div>
      <div class="space-y-1.5">
        <div class="h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
          <div
            class="h-full rounded-full bg-emerald-500 transition-all duration-500"
            :style="{ width: `${Math.min(100, Math.max(0, completionRate))}%` }"
          />
        </div>
        <p class="text-[10px] text-slate-500">
          {{ summary?.completed_projects ?? 0 }} Project Completed (of
          {{ summary?.total_projects ?? 0 }} Total)
        </p>
      </div>
    </div>
  </div>
</template>
