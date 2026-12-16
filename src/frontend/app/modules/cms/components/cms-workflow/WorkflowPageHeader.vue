<script setup lang="ts">
const emit = defineEmits<{
  (e: 'collaboration-history' | 'partner-database'): void
}>()
</script>

<template>
  <section class="flex flex-col gap-3 py-3 md:flex-row md:items-center md:justify-between">
    <div class="flex min-w-0 items-center gap-3">
      <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-blue-50">
        <UIcon
          name="i-lucide-columns-3"
          class="h-5 w-5 text-blue-600"
        />
      </div>
      <div class="min-w-0">
        <div class="flex items-center gap-2">
          <h1 class="truncate text-xl font-bold tracking-tight text-slate-900">
            Partnership Workflow
          </h1>
          <UTooltip text="Stages are derived from partner status and can be adjusted locally.">
            <button
              type="button"
              class="inline-flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-slate-400 transition-colors hover:text-slate-600"
              aria-label="Workflow info"
            >
              <UIcon
                name="i-lucide-info"
                class="h-4 w-4"
              />
            </button>
          </UTooltip>
        </div>
        <p class="mt-0.5 truncate text-[13px] leading-5 text-slate-500">
          Track partner onboarding from verification to active collaboration.
        </p>
      </div>
    </div>

    <div class="flex flex-wrap items-center gap-2 md:shrink-0 md:justify-end">
      <button
        type="button"
        class="inline-flex h-9 items-center gap-2 rounded-lg border border-slate-200 bg-white px-3 text-[13px] font-medium text-slate-700 shadow-xs transition-colors hover:bg-slate-50"
        @click="emit('collaboration-history')"
      >
        <UIcon
          name="i-lucide-clock-3"
          class="h-4 w-4 text-slate-500"
        />
        <span>Collaboration History</span>
      </button>
      <button
        type="button"
        class="inline-flex h-9 items-center gap-2 rounded-lg bg-blue-600 px-3 text-[13px] font-semibold text-white shadow-sm transition-colors hover:bg-blue-700"
        @click="emit('partner-database')"
      >
        <UIcon
          name="i-lucide-database"
          class="h-4 w-4"
        />
        <span>Partner Database</span>
      </button>
    </div>
  </section>
</template>
