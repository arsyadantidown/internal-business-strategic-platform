<script setup lang="ts">
interface Props {
  data: Record<string, unknown> | null
}

defineProps<Props>()
</script>

<template>
  <div
    class="flex h-full flex-col rounded-2xl border border-slate-200/80 bg-white p-5 shadow-2xs space-y-3"
  >
    <h3 class="text-sm font-bold text-slate-900">Internal Resource Utilization</h3>

    <div
      v-if="!data"
      class="flex flex-1 flex-col items-center justify-center rounded-xl border border-dashed border-slate-200 bg-slate-50/60 p-6 text-center"
    >
      <UIcon name="i-lucide-clipboard-x" class="h-8 w-8 text-slate-300" />
      <p class="mt-2 text-xs font-bold text-slate-700">No Data Available</p>
      <p class="mt-1 max-w-xs text-[11px] leading-relaxed text-slate-400">
        Resource utilization tracking is currently not configured or no data has been recorded for
        this period. Set up internal resource allocation in Master Data.
      </p>
    </div>

    <div v-else class="flex-1 text-xs text-slate-600">
      <!-- Render utilization metrics saat backend sudah mengembalikan data -->
      <pre class="overflow-x-auto rounded-lg bg-slate-50 p-3 text-[11px]">{{ data }}</pre>
    </div>
  </div>
</template>
