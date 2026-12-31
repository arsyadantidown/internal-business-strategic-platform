<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  year: number | null
  businessUnit: string | null
  asOf?: string
  isLoading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  asOf: '',
  isLoading: false
})

const emit = defineEmits<{
  (e: 'update:year', value: number | null): void
  (e: 'update:businessUnit', value: string | null): void
  (e: 'reset'): void
}>()

const currentYear = new Date().getFullYear()
const yearOptions = computed(() => {
  const years: number[] = []
  for (let y = currentYear; y >= 2020; y--) {
    years.push(y)
  }
  return years
})

const businessUnitOptions = [
  { label: 'ITMS', value: 'ITMS' },
  { label: 'CSD', value: 'CSD' },
  { label: 'SI', value: 'SI' }
]

const onYearChange = (event: Event) => {
  const val = (event.target as HTMLSelectElement).value
  emit('update:year', val ? Number(val) : null)
}

const onBusinessUnitChange = (event: Event) => {
  const val = (event.target as HTMLSelectElement).value
  emit('update:businessUnit', val || null)
}
</script>

<template>
  <div class="space-y-3">
    <div>
      <h1 class="text-xl font-bold tracking-tight text-slate-900">Engineering Dashboard</h1>
      <p class="mt-0.5 text-xs text-slate-500">
        Technical project metrics, portfolio execution status, and resource utilization
      </p>
    </div>

    <div class="flex flex-wrap items-center gap-2.5">
      <!-- Year Filter -->
      <div class="relative">
        <select
          :value="props.year ?? ''"
          :disabled="props.isLoading"
          class="h-9 rounded-lg border border-slate-200 bg-white pl-3 pr-8 text-xs font-medium text-slate-700 shadow-2xs outline-none transition-colors hover:border-slate-300 focus:border-blue-500 disabled:opacity-60 cursor-pointer"
          @change="onYearChange"
        >
          <option value="">All Years</option>
          <option v-for="yr in yearOptions" :key="yr" :value="yr">
            {{ yr }}
          </option>
        </select>
      </div>

      <!-- Business Unit Filter -->
      <div class="relative">
        <select
          :value="props.businessUnit ?? ''"
          :disabled="props.isLoading"
          class="h-9 rounded-lg border border-slate-200 bg-white pl-3 pr-8 text-xs font-medium text-slate-700 shadow-2xs outline-none transition-colors hover:border-slate-300 focus:border-blue-500 disabled:opacity-60 cursor-pointer"
          @change="onBusinessUnitChange"
        >
          <option value="">All Business Units (ITMS, CSD, SI)</option>
          <option v-for="bu in businessUnitOptions" :key="bu.value" :value="bu.value">
            {{ bu.label }}
          </option>
        </select>
      </div>

      <!-- Reset Button -->
      <button
        type="button"
        :disabled="props.isLoading"
        class="inline-flex h-9 items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 text-xs font-medium text-slate-700 shadow-2xs transition-colors hover:bg-slate-50 disabled:opacity-60 cursor-pointer"
        @click="emit('reset')"
      >
        <UIcon name="i-lucide-rotate-ccw" class="h-3.5 w-3.5 text-slate-500" />
        <span>Reset</span>
      </button>

      <!-- As Of Date -->
      <span v-if="props.asOf" class="text-xs text-slate-500">
        As of: <strong class="font-semibold text-slate-800">{{ props.asOf }}</strong>
      </span>
    </div>
  </div>
</template>
