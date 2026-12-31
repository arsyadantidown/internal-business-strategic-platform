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
  <div class="flex h-full min-h-[76px] flex-col justify-center rounded-xl bg-white px-3.5 py-3 shadow-[0_1px_2px_rgba(0,0,0,0.04)]">
    <div class="flex items-center justify-between gap-2">
      <div class="flex min-w-0 items-center gap-2">
        <span
          class="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg"
          :class="style.iconClass"
        >
          <UIcon
            :name="style.icon"
            class="h-4 w-4"
          />
        </span>
        <span class="truncate text-[12px] font-semibold text-slate-700">
          {{ style.label }}
        </span>
      </div>
      <span class="text-2xl leading-none font-bold tracking-tight text-slate-900 tabular-nums">
        {{ count }}
      </span>
    </div>

    <p class="mt-1 truncate text-[11px] leading-4 text-slate-400">
      {{ style.description }}
    </p>
  </div>
</template>
