<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'

export interface PartnershipApiFilterState {
  search: string
  includeInactive: boolean
  completionStatus: '' | 'COMPLETE' | 'INCOMPLETE'
}

interface Props {
  modelValue: PartnershipApiFilterState
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: PartnershipApiFilterState): void
  (e: 'reset'): void
}>()

const localSearch = ref(props.modelValue.search)
let searchTimer: ReturnType<typeof setTimeout> | null = null

// Sinkronisasi kalau search di-reset dari parent
watch(
  () => props.modelValue.search,
  (val) => {
    if (val !== localSearch.value) {
      localSearch.value = val
    }
  }
)

const handleSearchInput = (event: Event) => {
  const value = (event.target as HTMLInputElement).value
  localSearch.value = value

  if (searchTimer) clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    emit('update:modelValue', { ...props.modelValue, search: value })
  }, 500)
}

const update = (patch: Partial<PartnershipApiFilterState>) => {
  if (searchTimer) {
    clearTimeout(searchTimer)
    searchTimer = null
  }
  emit('update:modelValue', { ...props.modelValue, search: localSearch.value, ...patch })
}

const handleReset = () => {
  if (searchTimer) {
    clearTimeout(searchTimer)
    searchTimer = null
  }
  localSearch.value = ''
  emit('reset')
}

const hasActiveFilters = computed(
  () =>
    localSearch.value.trim() !== '' ||
    props.modelValue.includeInactive ||
    props.modelValue.completionStatus !== ''
)

onBeforeUnmount(() => {
  if (searchTimer) clearTimeout(searchTimer)
})
</script>

<template>
  <section class="rounded-xl border border-slate-200/80 bg-white p-4 shadow-2xs">
    <div class="flex flex-col gap-3 lg:flex-row lg:items-center">
      <!-- Search -->
      <div class="relative min-w-0 flex-1">
        <UIcon
          name="i-lucide-search"
          class="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-slate-400"
        />
        <input
          :value="localSearch"
          type="text"
          placeholder="Search partner name, legal name, city, or country..."
          class="h-10 w-full rounded-lg border border-slate-200 bg-white pr-3 pl-9 text-[13px] text-slate-800 placeholder:text-slate-400 transition-colors focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          @input="handleSearchInput"
        />
      </div>

      <div class="flex flex-wrap items-center gap-3">
        <!-- Completion Status Dropdown -->
        <div class="relative w-full sm:w-48">
          <UIcon
            name="i-lucide-clipboard-check"
            class="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-slate-400"
          />
          <select
            :value="modelValue.completionStatus"
            class="h-10 w-full cursor-pointer appearance-none rounded-lg border border-slate-200 bg-white pr-9 pl-9 text-[13px] font-medium text-slate-700 transition-colors focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            @change="
              update({
                completionStatus: ($event.target as HTMLSelectElement)
                  .value as PartnershipApiFilterState['completionStatus']
              })
            "
          >
            <option value="">Completion: All</option>
            <option value="COMPLETE">Complete</option>
            <option value="INCOMPLETE">Incomplete</option>
          </select>
          <UIcon
            name="i-lucide-chevron-down"
            class="pointer-events-none absolute top-1/2 right-3 h-4 w-4 -translate-y-1/2 text-slate-400"
          />
        </div>

        <!-- Show Inactive Toggle -->
        <label
          class="inline-flex h-10 cursor-pointer items-center gap-2.5 rounded-lg border border-slate-200 bg-white px-3.5 text-[13px] font-medium text-slate-700 select-none hover:bg-slate-50"
        >
          <span>Include Inactive</span>
          <button
            type="button"
            role="switch"
            :aria-checked="modelValue.includeInactive"
            class="relative inline-flex h-5 w-9 shrink-0 cursor-pointer rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-1"
            :class="modelValue.includeInactive ? 'bg-blue-600' : 'bg-slate-200'"
            @click="update({ includeInactive: !modelValue.includeInactive })"
          >
            <span
              class="pointer-events-none inline-block h-4 w-4 translate-y-0.5 transform rounded-full bg-white shadow transition-transform"
              :class="modelValue.includeInactive ? 'translate-x-4' : 'translate-x-0.5'"
            />
          </button>
        </label>

        <!-- Reset -->
        <button
          type="button"
          class="inline-flex h-10 cursor-pointer items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-4 text-[13px] font-semibold text-slate-600 transition-colors hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
          :disabled="!hasActiveFilters"
          @click="handleReset"
        >
          <UIcon name="i-lucide-rotate-ccw" class="h-4 w-4 text-slate-500" />
          <span>Reset</span>
        </button>
      </div>
    </div>
  </section>
</template>
