<script setup lang="ts">
interface Props {
  isExporting?: boolean
}

defineProps<Props>()

const emit = defineEmits<{
  (e: 'export'): void
}>()
</script>

<template>
  <div class="space-y-1">
    <nav class="flex items-center gap-1.5 text-xs font-medium text-slate-500">
      <span>Partnership</span>
      <UIcon name="i-lucide-chevron-right" class="h-3 w-3 shrink-0 text-slate-400" />
      <span class="font-semibold text-slate-800">Directory</span>
    </nav>

    <div class="flex flex-col gap-3 pt-1 sm:flex-row sm:items-end sm:justify-between">
      <div class="min-w-0">
        <h1 class="text-2xl leading-tight font-bold tracking-tight text-slate-900">
          Partnership Directory
        </h1>
        <p class="mt-1 max-w-2xl text-[13px] leading-relaxed text-slate-500">
          Browse partner profiles, registration status, and active availability.
        </p>
      </div>

      <button
        type="button"
        :disabled="isExporting"
        class="inline-flex h-10 shrink-0 cursor-pointer items-center justify-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 px-4 text-[13px] font-semibold text-emerald-700 transition-colors hover:bg-emerald-100 disabled:cursor-not-allowed disabled:opacity-60"
        @click="emit('export')"
      >
        <UIcon
          :name="isExporting ? 'i-lucide-loader-2' : 'i-lucide-file-spreadsheet'"
          class="h-4 w-4"
          :class="{ 'animate-spin': isExporting }"
        />
        <span>{{ isExporting ? 'Exporting...' : 'Export Excel' }}</span>
      </button>
    </div>
  </div>
</template>
