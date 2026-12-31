<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  status: string
}

const props = defineProps<Props>()

const badgeClass = computed(() => {
  if (props.status === 'Under Review') return 'border-amber-200 bg-amber-50 text-amber-700'
  if (props.status === 'Active') return 'border-emerald-200 bg-emerald-50 text-emerald-700'
  return 'text-slate-500'
})
</script>

<template>
  <span
    class="inline-flex items-center rounded-full border border-transparent px-2 py-0.5 text-[11px] font-semibold"
    :class="badgeClass"
  >
    {{ status }}
  </span>
</template>
