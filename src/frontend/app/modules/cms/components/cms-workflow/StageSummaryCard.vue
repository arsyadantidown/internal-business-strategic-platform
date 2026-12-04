<script setup lang="ts">
import { computed } from 'vue'
import type { CmsWorkflowStage } from '../../types/cms.types'
import { stageStyles } from './cmsWorkflow.styles'

interface Props {
  stage: CmsWorkflowStage
  count: number
}

const props = defineProps<Props>()

const style = computed(() => stageStyles[props.stage])
</script>

<template>
  <div class="h-full rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
    <div class="flex items-center justify-between gap-2">
      <span
        class="flex h-7 w-7 items-center justify-center rounded-lg"
        :class="style.iconClass"
      >
        <UIcon
          :name="style.icon"
          class="h-4 w-4"
        />
      </span>
      <span class="text-xl font-bold text-slate-800">{{ count }}</span>
    </div>

    <p class="mt-2 text-xs font-bold tracking-wide text-slate-700 uppercase">
      {{ style.label }}
    </p>
    <p class="mt-1 text-[11px] leading-4 text-slate-400">
      {{ style.description }}
    </p>
  </div>
</template>
