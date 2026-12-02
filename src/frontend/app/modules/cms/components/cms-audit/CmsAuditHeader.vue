<script setup lang="ts">
const emit = defineEmits<{
  (e: 'export'): void
}>()
</script>

<template>
  <div class="flex flex-col gap-3 rounded-xl border border-slate-200/80 bg-white p-5 shadow-xs sm:flex-row sm:items-center sm:justify-between">
    <div class="flex items-start gap-3.5">
      <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-600">
        <UIcon
          name="i-lucide-history"
          class="h-5 w-5"
        />
      </div>
      <div>
        <h1 class="text-lg font-bold tracking-tight text-slate-900">
          Audit Log
        </h1>
        <p class="mt-0.5 text-xs text-slate-500">
          Review content publishing, workflow stage changes, and export activity across the CMS module.
        </p>
      </div>
    </div>

    <button
      type="button"
      class="inline-flex h-9 shrink-0 items-center gap-1.5 self-start rounded-lg bg-blue-600 px-4 text-xs font-semibold text-white shadow-xs transition-colors hover:bg-blue-700 cursor-pointer sm:self-auto"
      @click="emit('export')"
    >
      <UIcon
        name="i-lucide-download"
        class="h-3.5 w-3.5"
      />
      <span>Export Log</span>
    </button>
  </div>
</template>
