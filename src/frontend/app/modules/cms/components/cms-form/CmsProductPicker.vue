<script setup lang="ts">
import type { CmsFilterOption } from '../../types/cms.types'

interface Props {
  modelValue: string[]
  options: CmsFilterOption[]
  emptyLabel?: string
}

const props = withDefaults(defineProps<Props>(), {
  emptyLabel: 'No products found.'
})

const emit = defineEmits<{
  (e: 'update:modelValue', value: string[]): void
}>()

const isSelected = (value: string) => props.modelValue.includes(value)

const toggle = (value: string) => {
  const next = [...props.modelValue]
  const index = next.indexOf(value)
  if (index === -1) next.push(value)
  else next.splice(index, 1)
  emit('update:modelValue', next)
}
</script>

<template>
  <div class="flex min-h-12 flex-wrap gap-1.5 rounded-xl border border-slate-200 bg-slate-50/50 p-2">
    <button
      v-for="option in options"
      :key="option.value"
      type="button"
      class="inline-flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-semibold transition-all cursor-pointer"
      :class="
        isSelected(option.value)
          ? 'bg-blue-600 text-white shadow-xs'
          : 'border border-slate-200 bg-white text-slate-600 hover:bg-slate-100'
      "
      @click="toggle(option.value)"
    >
      <span>{{ option.label }}</span>
      <UIcon
        :name="isSelected(option.value) ? 'i-lucide-check' : 'i-lucide-plus'"
        class="h-3 w-3"
      />
    </button>
    <span
      v-if="!options.length"
      class="p-1 text-xs text-slate-400"
    >{{ emptyLabel }}</span>
  </div>
</template>
