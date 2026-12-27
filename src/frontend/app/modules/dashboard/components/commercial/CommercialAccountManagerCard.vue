<script setup lang="ts">
import { computed } from 'vue'
import type { CommercialAccountManagerItem } from '../../types/commercial.types'
import { formatCompactRupiah, toAmount } from '../../stores/commercial-dashboard.store'

interface Props {
  managers: CommercialAccountManagerItem[]
  financialVisible: boolean
}

const props = defineProps<Props>()

const barColors = [
  'bg-blue-600',
  'bg-teal-500',
  'bg-violet-500',
  'bg-sky-500',
  'bg-indigo-500',
  'bg-emerald-500'
]

const sortedManagers = computed(() =>
  [...props.managers].sort((a, b) => toAmount(b.won_value) - toAmount(a.won_value))
)

const maxValue = computed(() =>
  Math.max(1, ...sortedManagers.value.map((m) => toAmount(m.won_value)))
)

const initial = (name: string) => (name?.trim()?.charAt(0) || '?').toUpperCase()
</script>

<template>
  <section class="rounded-xl border border-slate-200/80 bg-white p-5 shadow-2xs">
    <h2 class="text-sm font-bold text-slate-900">Account Manager Performance</h2>

    <div v-if="sortedManagers.length" class="mt-4 space-y-3">
      <div
        v-for="(mgr, idx) in sortedManagers"
        :key="mgr.account_manager"
        class="grid grid-cols-12 items-center gap-3 text-xs"
      >
        <div class="col-span-4 flex min-w-0 items-center gap-2">
          <span
            class="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-slate-100 text-[10px] font-bold text-slate-600"
          >
            {{ initial(mgr.account_manager) }}
          </span>
          <p class="truncate font-medium text-slate-700" :title="mgr.account_manager">
            {{ mgr.account_manager }}
          </p>
        </div>

        <div class="col-span-6 flex items-center gap-2">
          <div class="h-5 flex-1 overflow-hidden rounded bg-slate-100">
            <div
              class="h-full rounded transition-all duration-500"
              :class="barColors[idx % barColors.length]"
              :style="{
                width: `${Math.max(4, (toAmount(mgr.won_value) / maxValue) * 100)}%`
              }"
            />
          </div>
          <span
            v-if="financialVisible"
            class="w-16 shrink-0 text-right text-[11px] font-semibold text-slate-700"
          >
            {{ formatCompactRupiah(mgr.won_value) }}
          </span>
        </div>

        <span class="col-span-2 text-right text-[11px] font-medium text-slate-500">
          {{ mgr.total }} {{ mgr.total > 1 ? 'Deals' : 'Deal' }}
        </span>
      </div>
    </div>
    <p v-else class="mt-6 text-center text-xs text-slate-400">No account manager data available.</p>
  </section>
</template>
