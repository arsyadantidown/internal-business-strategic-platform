<script setup lang="ts">
const emit = defineEmits<{
  (e: 'collaboration-history' | 'partner-database'): void
}>()
</script>

<template>
  <section class="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
    <div class="flex items-start gap-4">
      <div class="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl border border-blue-100 bg-blue-50 shadow-sm">
        <UIcon
          name="i-lucide-columns-3"
          class="h-6 w-6 text-blue-600"
        />
      </div>
      <div>
        <h1 class="text-2xl font-bold text-slate-900">
          Partnership Workflow
        </h1>
        <p class="mt-1 max-w-xl text-sm leading-relaxed text-slate-500">
          Track partner onboarding from verification through evaluation and active collaboration.
          Stages are derived from partner status and can be adjusted locally.
        </p>
      </div>
    </div>

    <div class="flex flex-wrap items-center gap-3 md:justify-end">
      <UButton
        color="neutral"
        variant="outline"
        icon="i-lucide-clock"
        label="Collaboration History"
        class="h-10 rounded-lg bg-white shadow-sm"
        @click="emit('collaboration-history')"
      />
      <UButton
        color="primary"
        variant="solid"
        icon="i-lucide-download"
        label="Partner Database"
        class="h-10 rounded-lg shadow-md shadow-blue-500/20"
        @click="emit('partner-database')"
      />
    </div>
  </section>
</template>
