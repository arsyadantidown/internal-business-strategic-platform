<script setup lang="ts">
import type { CommercialSummary } from '../../types/commercial.types'
import { formatCompactRupiah } from '../../stores/commercial-dashboard.store'

interface Props {
  summary: CommercialSummary
  financialVisible: boolean
}

defineProps<Props>()
</script>

<template>
  <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
    <!-- Total Deals -->
    <div class="rounded-xl border border-slate-200/80 bg-white p-5 shadow-2xs">
      <div class="flex items-start gap-3.5">
        <div
          class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-600"
        >
          <UIcon name="i-lucide-briefcase" class="h-5 w-5" />
        </div>
        <div class="min-w-0">
          <p class="text-xs font-medium text-slate-500">Total Deals</p>
          <p class="mt-0.5 text-2xl font-bold tracking-tight text-slate-900">
            {{ summary.total_deals }}
          </p>
        </div>
      </div>
      <div class="mt-3 flex items-center gap-2 text-xs">
        <span
          class="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2 py-0.5 font-semibold text-emerald-700"
        >
          <UIcon name="i-lucide-check" class="h-3 w-3" />
          {{ summary.won }} Won
        </span>
        <span class="font-medium text-slate-500">{{ summary.pipeline }} Pipeline</span>
      </div>
    </div>

    <!-- Total Won Value -->
    <div class="rounded-xl border border-slate-200/80 bg-white p-5 shadow-2xs">
      <div class="flex items-start gap-3.5">
        <div
          class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-600"
        >
          <UIcon name="i-lucide-wallet" class="h-5 w-5" />
        </div>
        <div class="min-w-0">
          <p class="text-xs font-medium text-slate-500">Total Won Value</p>
          <p class="mt-0.5 truncate text-2xl font-bold tracking-tight text-slate-900">
            {{ financialVisible ? formatCompactRupiah(summary.won_value) : 'Hidden' }}
          </p>
        </div>
      </div>
      <div class="mt-3 flex items-center gap-2 text-xs">
        <span
          class="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2 py-0.5 font-semibold text-emerald-700"
        >
          <UIcon name="i-lucide-trending-up" class="h-3 w-3" />
          {{ summary.conversion_rate_percent.toFixed(0) }}%
        </span>
        <span class="font-medium text-slate-500">realized</span>
      </div>
    </div>

    <!-- Win Rate -->
    <div class="rounded-xl border border-slate-200/80 bg-white p-5 shadow-2xs">
      <div class="flex items-start gap-3.5">
        <div
          class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-600"
        >
          <UIcon name="i-lucide-trending-up" class="h-5 w-5" />
        </div>
        <div class="min-w-0">
          <p class="text-xs font-medium text-slate-500">Win Rate</p>
          <p class="mt-0.5 text-2xl font-bold tracking-tight text-slate-900">
            {{ summary.win_rate_percent.toFixed(1) }}%
          </p>
        </div>
      </div>
      <div class="mt-4 h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
        <div
          class="h-full rounded-full bg-blue-600 transition-all duration-500"
          :style="{ width: `${Math.min(100, Math.max(0, summary.win_rate_percent))}%` }"
        />
      </div>
    </div>

    <!-- Conversion Rate -->
    <div class="rounded-xl border border-slate-200/80 bg-white p-5 shadow-2xs">
      <div class="flex items-start gap-3.5">
        <div
          class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-600"
        >
          <UIcon name="i-lucide-shield-check" class="h-5 w-5" />
        </div>
        <div class="min-w-0">
          <p class="text-xs font-medium text-slate-500">Conversion Rate</p>
          <p class="mt-0.5 text-2xl font-bold tracking-tight text-slate-900">
            {{ summary.conversion_rate_percent.toFixed(1) }}%
          </p>
        </div>
      </div>
      <p class="mt-3 text-xs font-medium text-slate-500">
        Avg Won:
        <span class="font-semibold text-slate-700">
          {{ financialVisible ? formatCompactRupiah(summary.avg_won_value) : 'Hidden' }}
        </span>
      </p>
    </div>
  </div>
</template>
