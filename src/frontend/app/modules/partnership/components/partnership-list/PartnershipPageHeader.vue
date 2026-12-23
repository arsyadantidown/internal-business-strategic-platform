<script setup lang="ts">
defineEmits<{
  (e: 'export', scope: 'filtered' | 'all'): void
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
    </div>
  </div>
</template>
