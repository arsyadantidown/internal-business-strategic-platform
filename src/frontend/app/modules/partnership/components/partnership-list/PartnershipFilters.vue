<script setup lang="ts">
import { computed } from 'vue'
import type { PartnershipFilterState } from './partnership.types'
import { activeStatusOptions } from './partnership.data'

interface Props {
  modelValue: PartnershipFilterState
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: PartnershipFilterState): void
  (e: 'reset'): void
}>()

const update = (patch: Partial<PartnershipFilterState>) => {
  emit('update:modelValue', { ...props.modelValue, ...patch })
}

const hasActiveFilters = computed(() => props.modelValue.search.trim() !== '' || props.modelValue.isActive !== 'all')
</script>

<template>
  <section class="rounded-xl border border-slate-200/80 bg-white p-4 shadow-2xs">
    <div class="flex flex-col gap-3 lg:flex-row lg:items-center">
      <div class="relative min-w-0 flex-1">
        <UIcon
          name="i-lucide-search"
          class="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-slate-400"
        />
        <input
          :value="modelValue.search"
          type="text"
          placeholder="Search partner name, legal name, city, or country..."
          class="h-10 w-full rounded-lg border border-slate-200 bg-white pr-3 pl-9 text-[13px] text-slate-800 placeholder:text-slate-400 transition-colors focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          @input="update({ search: ($event.target as HTMLInputElement).value })"
        >
      </div>

      <div class="flex flex-col gap-3 sm:flex-row sm:items-center">
        <div class="relative w-full sm:w-48">
          <UIcon
            name="i-lucide-circle-check"
            class="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-slate-400"
          />
          <select
            :value="modelValue.isActive"
            class="h-10 w-full cursor-pointer appearance-none rounded-lg border border-slate-200 bg-white pr-9 pl-9 text-[13px] font-medium text-slate-700 transition-colors focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            @change="update({ isActive: ($event.target as HTMLSelectElement).value as PartnershipFilterState['isActive'] })"
          >
            <option
              v-for="option in activeStatusOptions"
              :key="option.value"
              :value="option.value"
            >
              {{ option.value === 'all' ? 'Is Active: All' : option.label }}
            </option>
          </select>
          <UIcon
            name="i-lucide-chevron-down"
            class="pointer-events-none absolute top-1/2 right-3 h-4 w-4 -translate-y-1/2 text-slate-400"
          />
        </div>

        <button
          type="button"
          class="inline-flex h-10 items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-4 text-[13px] font-semibold text-slate-600 transition-colors hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40 cursor-pointer"
          :disabled="!hasActiveFilters"
          @click="emit('reset')"
        >
          <UIcon
            name="i-lucide-rotate-ccw"
            class="h-4 w-4 text-slate-500"
          />
          <span>Reset</span>
        </button>
      </div>
    </div>
  </section>
</template>
