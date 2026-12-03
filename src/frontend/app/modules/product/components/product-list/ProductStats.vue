<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  total: number
  readyToSell: number
  underDev: number
  onHold: number
  deprecated: number
}

const props = defineProps<Props>()

const stats = computed(() => [
  {
    key: 'total',
    label: 'TOTAL PRODUCTS',
    value: props.total,
    hint: 'All products in catalog',
    icon: 'i-lucide-box',
    tone: 'bg-blue-50 text-blue-600'
  },
  {
    key: 'ready',
    label: 'READY TO SELL',
    value: props.readyToSell,
    hint: 'Available for project use',
    icon: 'i-lucide-check-circle-2',
    tone: 'bg-emerald-50 text-emerald-600'
  },
  {
    key: 'under_dev',
    label: 'UNDER DEV',
    value: props.underDev,
    hint: 'In active build phase',
    icon: 'i-lucide-wrench',
    tone: 'bg-blue-50 text-blue-600'
  },
  {
    key: 'on_hold',
    label: 'ON HOLD',
    value: props.onHold,
    hint: 'Temporarily paused',
    icon: 'i-lucide-pause-circle',
    tone: 'bg-amber-50 text-amber-600'
  },
  {
    key: 'deprecated',
    label: 'DEPRECATED',
    value: props.deprecated,
    hint: 'Hidden from new use',
    icon: 'i-lucide-ban',
    tone: 'bg-slate-100 text-slate-500'
  }
])
</script>

<template>
  <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-5">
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
          :class="stat.tone"
        >
          <UIcon
            :name="stat.icon"
            class="h-4 w-4"
          />
        </div>
      </div>

      <p class="mt-2 text-2xl font-bold leading-7 text-slate-900">
        {{ stat.value }}
      </p>

      <p class="mt-1 truncate text-[11px] font-medium text-slate-400">
        {{ stat.hint }}
      </p>
    </article>
  </div>
</template>
