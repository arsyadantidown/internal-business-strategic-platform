<script setup lang="ts">
import { computed } from 'vue'
import type { CmsWorkflowStage } from '../../types/cms.types'
import { stageStyles } from './cmsWorkflow.styles'

interface Props {
  stage: CmsWorkflowStage
  count: number
  dragOver?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  dragOver: false
})

const style = computed(() => stageStyles[props.stage])
</script>

<template>
  <div
    class="flex min-h-[480px] w-[304px] min-w-[304px] shrink-0 snap-start flex-col gap-3 rounded-2xl p-3 transition-colors"
    :class="[
      style.columnClass,
      dragOver ? 'ring-2 ring-blue-400/40' : ''
    ]"
  >
    <div class="flex items-center justify-between gap-2 px-0.5">
      <div class="flex min-w-0 items-center gap-2">
        <span
          class="h-2 w-2 shrink-0 rounded-full"
          :class="style.dotClass"
        />
        <h2 class="truncate text-[13px] font-bold text-slate-800">
          {{ style.label }}
        </h2>
      </div>
      <span
        class="inline-flex min-w-6 items-center justify-center rounded-full px-2 py-0.5 text-[11px] font-bold tabular-nums"
        :class="style.countBadgeClass"
      >
        {{ count }}
      </span>
    </div>

    <div class="flex flex-1 flex-col gap-3">
      <slot />
    </div>
  </div>
</template>
