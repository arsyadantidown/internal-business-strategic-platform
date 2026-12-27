<script setup lang="ts">
import { computed } from 'vue'
import type {
  CommercialBusinessUnitItem,
  CommercialCustomerTypeItem
} from '../../types/commercial.types'
import { formatCompactRupiah, toAmount } from '../../stores/commercial-dashboard.store'

interface Props {
  businessUnits: CommercialBusinessUnitItem[]
  customerTypes: CommercialCustomerTypeItem[]
  totalDeals: number
  financialVisible: boolean
}

const props = defineProps<Props>()

const unitColors = ['#3b82f6', '#14b8a6', '#8b5cf6', '#f59e0b']
const customerColors = ['#6366f1', '#06b6d4', '#10b981']

const radius = 38
const circumference = 2 * Math.PI * radius

const unitSegments = computed(() => {
  const totalValue = props.businessUnits.reduce((acc, u) => acc + toAmount(u.won_value), 0)
  let offset = 0
  return props.businessUnits.map((u, idx) => {
    const val = toAmount(u.won_value)
    const ratio = totalValue > 0 ? val / totalValue : 0
    const length = ratio * circumference
    const seg = {
      label: u.business_unit,
      value: u.won_value,
      deals: u.total,
      color: unitColors[idx % unitColors.length] ?? '#3b82f6',
      dashArray: `${length} ${circumference}`,
      dashOffset: -offset
    }
    offset += length
    return seg
  })
})

const customerSummary = computed(() => {
  const totalValue = props.customerTypes.reduce((acc, c) => acc + toAmount(c.won_value), 0)
  const top = [...props.customerTypes].sort(
    (a, b) => toAmount(b.won_value) - toAmount(a.won_value)
  )[0]
  const topPct = totalValue > 0 && top ? (toAmount(top.won_value) / totalValue) * 100 : 0
  return {
    topPct,
    items: props.customerTypes.map((c, idx) => ({
      label: c.customer_type,
      deals: c.total,
      value: c.won_value,
      color: customerColors[idx % customerColors.length] ?? '#6366f1'
    }))
  }
})

const semiRadius = 40
const semiCircumference = Math.PI * semiRadius
const semiDashOffset = computed(
  () =>
    semiCircumference -
    (Math.min(100, Math.max(0, customerSummary.value.topPct)) / 100) * semiCircumference
)
</script>

<template>
  <section
    class="grid grid-cols-1 gap-4 rounded-xl border border-slate-200/80 bg-white p-5 shadow-2xs sm:grid-cols-2"
  >
    <!-- Business Unit Share -->
    <div>
      <h2 class="text-sm font-bold text-slate-900">Business Unit Share</h2>
      <div class="mt-4 flex items-center gap-4">
        <div class="relative h-28 w-28 shrink-0">
          <svg viewBox="0 0 100 100" class="h-full w-full -rotate-90">
            <circle cx="50" cy="50" :r="radius" fill="none" stroke="#f1f5f9" stroke-width="12" />
            <circle
              v-for="seg in unitSegments"
              :key="seg.label"
              cx="50"
              cy="50"
              :r="radius"
              fill="none"
              :stroke="seg.color"
              stroke-width="12"
              :stroke-dasharray="seg.dashArray"
              :stroke-dashoffset="seg.dashOffset"
            />
          </svg>
          <div class="absolute inset-0 flex flex-col items-center justify-center">
            <span class="text-lg font-bold leading-none text-slate-900">{{ totalDeals }}</span>
            <span class="mt-0.5 text-[9px] font-semibold tracking-wide text-slate-400 uppercase">
              Deals
            </span>
          </div>
        </div>

        <ul class="min-w-0 space-y-2 text-xs">
          <li v-for="seg in unitSegments" :key="seg.label" class="flex items-center gap-2">
            <span
              class="h-2.5 w-2.5 shrink-0 rounded-full"
              :style="{ backgroundColor: seg.color }"
            />
            <span class="truncate font-semibold text-slate-700">{{ seg.label }}:</span>
            <span class="truncate text-slate-500">
              {{ financialVisible ? formatCompactRupiah(seg.value) : `${seg.deals} deals` }}
            </span>
          </li>
        </ul>
      </div>
    </div>

    <!-- Customer Type Share -->
    <div class="border-t border-slate-100 pt-4 sm:border-t-0 sm:border-l sm:pt-0 sm:pl-5">
      <h2 class="text-sm font-bold text-slate-900">Customer Type Share</h2>
      <div class="mt-4 flex items-center gap-4">
        <div class="relative h-20 w-28 shrink-0">
          <svg viewBox="0 0 100 58" class="h-full w-full">
            <path
              d="M 10 50 A 40 40 0 0 1 90 50"
              fill="none"
              stroke="#e2e8f0"
              stroke-width="11"
              stroke-linecap="round"
            />
            <path
              d="M 10 50 A 40 40 0 0 1 90 50"
              fill="none"
              stroke="#6366f1"
              stroke-width="11"
              stroke-linecap="round"
              :stroke-dasharray="semiCircumference"
              :stroke-dashoffset="semiDashOffset"
            />
          </svg>
          <span class="absolute inset-x-0 bottom-0 text-center text-sm font-bold text-slate-900">
            {{ customerSummary.topPct.toFixed(1) }}%
          </span>
        </div>

        <ul class="min-w-0 space-y-2.5 text-xs">
          <li
            v-for="item in customerSummary.items"
            :key="item.label"
            class="flex items-start gap-2"
          >
            <span
              class="mt-1 h-2.5 w-2.5 shrink-0 rounded-full"
              :style="{ backgroundColor: item.color }"
            />
            <div class="min-w-0">
              <p class="truncate font-semibold text-slate-800">{{ item.label }}</p>
              <p class="text-[11px] text-slate-500">
                {{ item.deals }} deals
                <template v-if="financialVisible">
                  • {{ formatCompactRupiah(item.value) }}
                </template>
              </p>
            </div>
          </li>
        </ul>
      </div>
    </div>
  </section>
</template>
