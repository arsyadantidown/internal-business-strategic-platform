<script setup lang="ts">
import { computed } from 'vue'
import type { CommercialFunnelItem } from '../../types/commercial.types'
import { formatCompactRupiah } from '../../stores/commercial-dashboard.store'

interface Props {
  funnel: CommercialFunnelItem[]
  totalDeals: number
  financialVisible: boolean
}

const props = defineProps<Props>()

const stageOrder = ['ON_GOING', 'CLOSED', 'ON_PROPOSAL', 'CANCELED']

const orderedFunnel = computed(() => {
  return stageOrder.map((code) => {
    const found = props.funnel.find((f) => f.code === code)
    const count = found?.count ?? 0
    const value = found?.value ?? '0.00'
    const pct = props.totalDeals > 0 ? (count / props.totalDeals) * 100 : 0

    const styleMap: Record<string, { label: string; badgeClass: string; barClass: string }> = {
      ON_GOING: {
        label: 'On Going',
        badgeClass: count > 0 ? 'bg-blue-600 text-white' : 'bg-slate-100 text-slate-700',
        barClass: 'bg-blue-600'
      },
      CLOSED: {
        label: 'Closed Won',
        badgeClass: count > 0 ? 'bg-emerald-500 text-white' : 'bg-slate-100 text-slate-700',
        barClass: 'bg-emerald-500'
      },
      ON_PROPOSAL: {
        label: 'On Proposal',
        badgeClass: count > 0 ? 'bg-amber-500 text-white' : 'bg-slate-100 text-slate-700',
        barClass: 'bg-amber-500'
      },
      CANCELED: {
        label: 'Canceled',
        badgeClass: count > 0 ? 'bg-rose-500 text-white' : 'bg-slate-100 text-slate-700',
        barClass: 'bg-rose-400'
      }
    }

    const style = styleMap[code] ?? {
      label: found?.name || code,
      badgeClass: 'bg-slate-100 text-slate-700',
      barClass: 'bg-slate-400'
    }

    return {
      code,
      label: style.label,
      badgeClass: style.badgeClass,
      barClass: style.barClass,
      count,
      value,
      pct
    }
  })
})
</script>

<template>
  <section class="rounded-xl border border-slate-200/80 bg-white p-5 shadow-2xs">
    <div>
      <h2 class="text-sm font-bold text-slate-900">Sales Funnel &amp; Stage Status</h2>
      <p class="mt-0.5 text-xs text-slate-500">
        Pipeline progression from on-going to closed deals
      </p>
    </div>

    <div class="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
      <div
        v-for="(stage, idx) in orderedFunnel"
        :key="stage.code"
        class="relative flex flex-col justify-between rounded-xl border border-slate-100 bg-slate-50/60 p-4"
      >
        <div>
          <span
            class="inline-flex rounded-full px-2.5 py-0.5 text-[11px] font-semibold"
            :class="stage.badgeClass"
          >
            {{ stage.label }}
          </span>
          <p class="mt-2.5 text-xs font-medium text-slate-600">
            {{ stage.count }} Deals
            <template v-if="financialVisible"> • {{ formatCompactRupiah(stage.value) }} </template>
          </p>
        </div>

        <div class="mt-3">
          <div class="h-2 w-full overflow-hidden rounded-full bg-slate-200/80">
            <div
              class="h-full rounded-full transition-all duration-500"
              :class="stage.barClass"
              :style="{ width: `${Math.min(100, Math.max(0, stage.pct))}%` }"
            />
          </div>
          <div
            class="mt-2 flex items-center justify-between text-[11px] font-semibold text-slate-700"
          >
            <span>{{ stage.pct.toFixed(1) }}%</span>
            <span v-if="financialVisible">{{ formatCompactRupiah(stage.value) }}</span>
          </div>
        </div>

        <UIcon
          v-if="idx < orderedFunnel.length - 1"
          name="i-lucide-arrow-right"
          class="pointer-events-none absolute top-1/2 -right-2.5 z-10 hidden h-4 w-4 -translate-y-1/2 rounded-full bg-white p-0.5 text-slate-400 shadow-2xs lg:block"
        />
      </div>
    </div>
  </section>
</template>
