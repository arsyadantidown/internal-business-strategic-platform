<script setup lang="ts">
import { computed } from 'vue'
import type {
  CommercialTopCustomerItem,
  CommercialTopPartnerItem,
  CommercialYearItem
} from '../../types/commercial.types'
import { formatCompactRupiah, toAmount } from '../../stores/commercial-dashboard.store'

interface Props {
  topCustomers: CommercialTopCustomerItem[]
  byYear: CommercialYearItem[]
  topPartners: CommercialTopPartnerItem[]
  financialVisible: boolean
}

const props = defineProps<Props>()

const customers = computed(() =>
  [...props.topCustomers].sort((a, b) => toAmount(b.won_value) - toAmount(a.won_value)).slice(0, 5)
)
const maxCustomerValue = computed(() =>
  Math.max(1, ...customers.value.map((c) => toAmount(c.won_value)))
)

const years = computed(() => [...props.byYear].sort((a, b) => a.year - b.year))
const maxYearValue = computed(() => Math.max(1, ...years.value.map((y) => toAmount(y.won_value))))

const partnerColors = ['#3b82f6', '#8b5cf6', '#14b8a6', '#f59e0b']
const radius = 32
const circumference = 2 * Math.PI * radius

const partnerSegments = computed(() => {
  const total = props.topPartners.reduce((acc, p) => acc + p.deals, 0)
  let offset = 0
  return props.topPartners.map((p, idx) => {
    const ratio = total > 0 ? p.deals / total : 0
    const len = ratio * circumference
    const seg = {
      key: `${p.partner}-${p.role}`,
      label: p.partner,
      role: p.role,
      deals: p.deals,
      color: partnerColors[idx % partnerColors.length] ?? '#3b82f6',
      dashArray: `${len} ${circumference}`,
      dashOffset: -offset
    }
    offset += len
    return seg
  })
})

const vendorDeals = computed(() =>
  props.topPartners
    .filter((p) => p.role.toLowerCase() === 'vendor')
    .reduce((acc, p) => acc + p.deals, 0)
)
const principalDeals = computed(() =>
  props.topPartners
    .filter((p) => p.role.toLowerCase() === 'principal')
    .reduce((acc, p) => acc + p.deals, 0)
)
const totalRoleDeals = computed(() => vendorDeals.value + principalDeals.value)
const vendorPct = computed(() =>
  totalRoleDeals.value > 0 ? (vendorDeals.value / totalRoleDeals.value) * 100 : 0
)
</script>

<template>
  <div class="grid grid-cols-1 gap-4 lg:grid-cols-3">
    <!-- Top Customers by Value -->
    <section class="rounded-xl border border-slate-200/80 bg-white p-5 shadow-2xs">
      <h2 class="text-sm font-bold text-slate-900">Top Customers by Value</h2>
      <div v-if="customers.length" class="mt-4 space-y-3">
        <div
          v-for="(cust, idx) in customers"
          :key="cust.customer_name"
          class="flex items-center gap-3 text-xs"
        >
          <p class="w-28 shrink-0 truncate font-medium text-slate-700" :title="cust.customer_name">
            {{ cust.customer_name }}
          </p>
          <div class="h-2.5 flex-1 overflow-hidden rounded-full bg-slate-100">
            <div
              class="h-full rounded-full"
              :class="idx === 0 ? 'bg-blue-600' : 'bg-teal-500'"
              :style="{
                width: `${Math.max(4, (toAmount(cust.won_value) / maxCustomerValue) * 100)}%`
              }"
            />
          </div>
          <span class="w-16 shrink-0 text-right font-semibold text-slate-700">
            {{ financialVisible ? formatCompactRupiah(cust.won_value) : `${cust.deals} deals` }}
          </span>
        </div>
        <p class="pt-1 text-[11px] text-slate-400">Showing top {{ customers.length }} customers</p>
      </div>
      <p v-else class="mt-6 text-center text-xs text-slate-400">No customer data available.</p>
    </section>

    <!-- Deals by Year Trend -->
    <section class="rounded-xl border border-slate-200/80 bg-white p-5 shadow-2xs">
      <h2 class="text-sm font-bold text-slate-900">Deals by Year Trend</h2>
      <div
        v-if="years.length"
        class="mt-6 flex h-44 items-end justify-around gap-4 border-b border-slate-100 pb-2"
      >
        <div
          v-for="item in years"
          :key="item.year"
          class="flex h-full flex-1 flex-col items-center justify-end gap-1.5"
        >
          <span class="text-[11px] font-semibold text-slate-700">
            {{ financialVisible ? formatCompactRupiah(item.won_value) : `${item.total} deals` }}
          </span>
          <div
            class="w-full max-w-[56px] rounded-t-md bg-blue-600 transition-all duration-500"
            :style="{
              height: `${Math.max(8, (toAmount(item.won_value) / maxYearValue) * 80)}%`
            }"
          />
          <span class="text-xs font-medium text-slate-500">{{ item.year }}</span>
        </div>
      </div>
      <p v-else class="mt-6 text-center text-xs text-slate-400">No yearly trend data available.</p>
    </section>

    <!-- Partnership Network & Tiers -->
    <section class="rounded-xl border border-slate-200/80 bg-white p-5 shadow-2xs">
      <h2 class="text-sm font-bold text-slate-900">Partnership Network &amp; Tiers</h2>
      <div v-if="topPartners.length" class="mt-4 flex items-start gap-4">
        <div class="relative h-24 w-24 shrink-0">
          <svg viewBox="0 0 84 84" class="h-full w-full -rotate-90">
            <circle cx="42" cy="42" :r="radius" fill="none" stroke="#f1f5f9" stroke-width="10" />
            <circle
              v-for="seg in partnerSegments"
              :key="seg.key"
              cx="42"
              cy="42"
              :r="radius"
              fill="none"
              :stroke="seg.color"
              stroke-width="10"
              :stroke-dasharray="seg.dashArray"
              :stroke-dashoffset="seg.dashOffset"
            />
          </svg>
        </div>

        <div class="min-w-0 flex-1 space-y-3 text-xs">
          <div>
            <div
              class="mb-1 flex items-center justify-between text-[11px] font-semibold text-slate-700"
            >
              <span>Vendor ({{ vendorDeals }} deals)</span>
              <span
                >Principal ({{ principalDeals }} deal{{ principalDeals === 1 ? '' : 's' }})</span
              >
            </div>
            <div class="flex h-2 w-full overflow-hidden rounded-full bg-slate-100">
              <div class="h-full bg-blue-600" :style="{ width: `${vendorPct}%` }" />
              <div class="h-full bg-teal-400" :style="{ width: `${100 - vendorPct}%` }" />
            </div>
          </div>

          <ul class="space-y-1.5">
            <li
              v-for="seg in partnerSegments"
              :key="seg.key"
              class="flex items-center justify-between gap-2"
            >
              <div class="flex min-w-0 items-center gap-2">
                <span
                  class="h-2 w-2 shrink-0 rounded-full"
                  :style="{ backgroundColor: seg.color }"
                />
                <span class="truncate font-medium text-slate-700">{{ seg.label }}</span>
              </div>
              <span class="shrink-0 font-semibold text-slate-500">{{ seg.deals }} deals</span>
            </li>
          </ul>
        </div>
      </div>
      <p v-else class="mt-6 text-center text-xs text-slate-400">
        No partner network data available.
      </p>
    </section>
  </div>
</template>
