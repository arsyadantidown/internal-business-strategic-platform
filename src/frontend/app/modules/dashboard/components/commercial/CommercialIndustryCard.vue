<script setup lang="ts">
import { computed } from 'vue'
import type { CommercialIndustryItem } from '../../types/commercial.types'
import { formatCompactRupiah, toAmount } from '../../stores/commercial-dashboard.store'

interface Props {
  industries: CommercialIndustryItem[]
  financialVisible: boolean
}

const props = defineProps<Props>()

const barColors = [
  'bg-blue-600',
  'bg-teal-500',
  'bg-violet-500',
  'bg-sky-500',
  'bg-indigo-500',
  'bg-amber-500'
]

const topIndustries = computed(() =>
  [...props.industries].sort((a, b) => toAmount(b.won_value) - toAmount(a.won_value)).slice(0, 6)
)

const maxValue = computed(() =>
  Math.max(1, ...topIndustries.value.map((i) => toAmount(i.won_value)))
)
</script>

<template>
  <section class="rounded-xl border border-slate-200/80 bg-white p-5 shadow-2xs">
    <h2 class="text-sm font-bold text-slate-900">Deals by Industry Vertical</h2>

    <div v-if="topIndustries.length" class="mt-4 space-y-3">
      <div
        v-for="(item, idx) in topIndustries"
        :key="item.industry"
        class="grid grid-cols-12 items-center gap-3 text-xs"
      >
        <p class="col-span-4 truncate font-medium text-slate-700" :title="item.industry">
          {{ item.industry }}
        </p>

        <div class="col-span-6 flex items-center gap-2">
          <div class="h-5 flex-1 overflow-hidden rounded bg-slate-100">
            <div
              class="flex h-full items-center justify-end rounded px-2 text-[10px] font-semibold text-white transition-all duration-500"
              :class="barColors[idx % barColors.length]"
              :style="{
                width: `${Math.max(4, (toAmount(item.won_value) / maxValue) * 100)}%`
              }"
            />
          </div>
          <span
            v-if="financialVisible"
            class="w-16 shrink-0 text-right text-[11px] font-semibold text-slate-700"
          >
            {{ formatCompactRupiah(item.won_value) }}
          </span>
        </div>

        <span class="col-span-2 text-right text-[11px] font-medium text-slate-500">
          {{ item.total }} {{ item.total > 1 ? 'deals' : 'deal' }}
        </span>
      </div>
    </div>
    <p v-else class="mt-6 text-center text-xs text-slate-400">No industry data available.</p>
  </section>
</template>
