<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  overviewText: string
}

const props = defineProps<Props>()

const plainOverviewText = computed(() => {
  if (!props.overviewText) return ''
  return props.overviewText.replace(/<[^>]*>/g, '').trim()
})

const isEmpty = computed(() => !plainOverviewText.value || plainOverviewText.value === '-')
</script>

<template>
  <div class="space-y-3 rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-2xs">
    <div class="flex items-center gap-2.5 text-slate-900">
      <div class="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-50 text-blue-600">
        <UIcon name="i-lucide-box" class="h-4.5 w-4.5" />
      </div>
      <h2 class="text-base font-bold tracking-tight">Project Overview</h2>
    </div>

    <div
      v-if="isEmpty"
      class="flex items-center gap-2 rounded-xl border border-dashed border-rose-200 bg-rose-50/60 px-3.5 py-3 text-xs font-medium text-rose-700"
    >
      <UIcon name="i-lucide-alert-circle" class="h-4 w-4 shrink-0 text-rose-500" />
      <span>Data Project Overview belum diisi. Harap segera dilengkapi.</span>
    </div>
    <p v-else class="text-xs sm:text-sm leading-relaxed text-slate-600">
      {{ plainOverviewText }}
    </p>
  </div>
</template>
