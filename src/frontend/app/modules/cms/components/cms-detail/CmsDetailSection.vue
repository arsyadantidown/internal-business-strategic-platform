<script setup lang="ts">
import { computed } from 'vue'

type DetailGridSize = 1 | 2 | 3 | 4

interface Props {
  title: string
  icon?: string
  gridSize?: DetailGridSize
}

const props = withDefaults(defineProps<Props>(), {
  icon: 'i-lucide-layers',
  gridSize: 2
})

const columnClass = computed(() => {
  const classes = {
    1: 'grid-cols-1',
    2: 'grid-cols-1 sm:grid-cols-2',
    3: 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-3',
    4: 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-4'
  } satisfies Record<DetailGridSize, string>

  return classes[props.gridSize]
})
</script>

<template>
  <section class="min-w-0 rounded-xl border border-slate-200/80 bg-white p-4 shadow-sm">
    <div class="mb-3 flex items-center gap-2">
      <span class="h-4 w-1 shrink-0 rounded-full bg-blue-500" />
      <UIcon
        :name="icon"
        class="h-3.5 w-3.5 text-blue-600"
      />
      <h3 class="text-sm font-bold tracking-tight text-slate-800">
        {{ title }}
      </h3>
    </div>
    <div
      class="grid gap-x-4 gap-y-3"
      :class="columnClass"
    >
      <slot />
    </div>
  </section>
</template>
