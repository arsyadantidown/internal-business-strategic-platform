<script setup lang="ts">
interface DocumentationStatus {
  complete: boolean
  missing: string[]
}

defineProps<{
  status: DocumentationStatus
}>()
</script>

<template>
  <div
    class="rounded-xl border p-3 shadow-xs transition-colors"
    :class="
      status.complete
        ? 'border-emerald-200 bg-emerald-50/90'
        : 'border-amber-200 bg-amber-50/90'
    "
  >
    <div class="flex items-start gap-2">
      <UIcon
        :name="status.complete ? 'i-lucide-circle-check' : 'i-lucide-triangle-alert'"
        class="mt-0.5 h-4 w-4 shrink-0"
        :class="status.complete ? 'text-emerald-600' : 'text-amber-600'"
      />
      <div class="min-w-0">
        <p
          class="text-[11px] font-semibold"
          :class="status.complete ? 'text-emerald-700' : 'text-amber-700'"
        >
          {{ status.complete ? 'Documentation Complete' : 'Documentation Incomplete' }}
        </p>
        <ul
          v-if="!status.complete && status.missing.length > 0"
          class="mt-1 space-y-0.5 text-[10px] leading-relaxed text-amber-700"
        >
          <li v-for="item in status.missing" :key="item">
            • {{ item }}
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>
