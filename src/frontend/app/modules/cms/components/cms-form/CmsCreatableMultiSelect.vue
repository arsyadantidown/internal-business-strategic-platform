<script setup lang="ts">
import type { CmsFilterOption } from '../../types/cms.types'

interface Props {
  modelValue: string[]
  options: CmsFilterOption[]
  placeholder?: string
  addLabel?: string
}

const props = withDefaults(defineProps<Props>(), {
  placeholder: 'Type a category and press Enter',
  addLabel: 'Add'
})

const emit = defineEmits<{
  (e: 'update:modelValue', value: string[]): void
}>()

const draft = ref('')

const suggestions = computed(() =>
  props.options.filter(option => !props.modelValue.includes(option.value))
)

const commit = (values: string[]) => {
  emit('update:modelValue', values)
}

const addValue = (value: string) => {
  const trimmed = value.trim()
  if (!trimmed) return
  if (!props.modelValue.includes(trimmed)) {
    commit([...props.modelValue, trimmed])
  }
  draft.value = ''
}

const addDraft = () => addValue(draft.value)

const remove = (value: string) => {
  commit(props.modelValue.filter(item => item !== value))
}
</script>

<template>
  <div class="rounded-xl border border-slate-200 bg-slate-50/50 p-2">
    <div
      v-if="modelValue.length"
      class="flex flex-wrap gap-1.5"
    >
      <span
        v-for="value in modelValue"
        :key="value"
        class="inline-flex items-center gap-1 rounded-lg bg-blue-600 px-2.5 py-1 text-xs font-semibold text-white"
      >
        <span>{{ value }}</span>
        <button
          type="button"
          class="cursor-pointer text-white/80 transition-colors hover:text-white"
          :aria-label="`Remove ${value}`"
          @click="remove(value)"
        >
          <UIcon
            name="i-lucide-x"
            class="h-3 w-3"
          />
        </button>
      </span>
    </div>

    <div
      v-if="suggestions.length"
      class="flex flex-wrap gap-1.5"
      :class="modelValue.length ? 'mt-1.5' : ''"
    >
      <button
        v-for="option in suggestions"
        :key="option.value"
        type="button"
        class="inline-flex cursor-pointer items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-semibold text-slate-600 transition-all hover:bg-slate-100"
        @click="addValue(option.value)"
      >
        <span>{{ option.label }}</span>
        <UIcon
          name="i-lucide-plus"
          class="h-3 w-3"
        />
      </button>
    </div>

    <div class="mt-1.5 flex items-center gap-1.5">
      <input
        v-model="draft"
        type="text"
        :placeholder="placeholder"
        class="h-8 min-w-0 flex-1 rounded-lg border border-slate-200 bg-white px-2.5 text-xs text-slate-700 placeholder:text-slate-400 focus:border-blue-400 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
        @keydown.enter.prevent="addDraft"
      >
      <button
        type="button"
        :disabled="!draft.trim()"
        class="inline-flex h-8 cursor-pointer items-center justify-center rounded-lg bg-blue-600 px-3 text-xs font-semibold text-white transition-all hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-40"
        @click="addDraft"
      >
        {{ addLabel }}
      </button>
    </div>
  </div>
</template>
