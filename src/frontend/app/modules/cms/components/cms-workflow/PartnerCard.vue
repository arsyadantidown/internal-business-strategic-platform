<script setup lang="ts">
import { computed } from 'vue'
import type { CmsWorkflowStage } from '../../types/cms.types'
import type { CmsWorkflowItem, CmsWorkflowStageMeta } from '../../types/cmsWorkflow.types'
import { cmsWorkflowStageMeta } from '../../composables/useCmsPartnershipWorkflow'
import { getCmsInitials } from '../../utils/cmsFormat'
import { stageStyles } from './cmsWorkflow.styles'

interface Props {
  item: CmsWorkflowItem
  meta: CmsWorkflowStageMeta
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'move', stage: CmsWorkflowStage): void
  (e: 'reset'): void
  (e: 'drag-start', event: DragEvent): void
}>()

const style = computed(() => stageStyles[props.item.stage])

const stageMoveOptions = cmsWorkflowStageMeta.map(meta => ({
  label: `Move to ${meta.label}`,
  value: meta.stage
}))

const handleStageChange = (value: string) => {
  emit('move', value as CmsWorkflowStage)
}
</script>

<template>
  <article
    draggable="true"
    class="group cursor-grab rounded-xl border border-slate-200 bg-white p-3.5 shadow-sm transition-all hover:border-slate-300 hover:shadow-md active:cursor-grabbing"
    @dragstart="emit('drag-start', $event)"
  >
    <div class="flex items-start justify-between gap-2">
      <div class="flex min-w-0 items-center gap-3">
        <span
          class="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg border text-xs font-bold"
          :class="style.avatarClass"
        >
          {{ getCmsInitials(item.name) }}
        </span>
        <div class="min-w-0">
          <p
            class="truncate text-sm font-bold text-slate-800"
            :title="item.name"
          >
            {{ item.name }}
          </p>
          <p class="text-xs text-slate-400">
            {{ item.id }}
          </p>
        </div>
      </div>

      <UIcon
        name="i-lucide-grip-vertical"
        class="h-4 w-4 shrink-0 text-slate-300 transition-colors group-hover:text-slate-400"
      />
    </div>

    <div class="mt-3 flex flex-wrap items-center gap-2">
      <span
        class="inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-semibold"
        :class="style.statusBadgeClass"
      >
        <span
          class="h-1.5 w-1.5 rounded-full"
          :class="style.dotClass"
        />
        {{ style.label }}
      </span>
      <span class="inline-flex items-center rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-600">
        {{ item.category }}
      </span>
    </div>

    <div class="mt-3 border-t border-slate-100 pt-3">
      <NuxtLink
        :to="`/partnership/${item.id}`"
        class="inline-flex items-center gap-1.5 text-xs font-semibold text-blue-600 transition-colors hover:text-blue-700 hover:underline"
      >
        <UIcon
          name="i-lucide-eye"
          class="h-3.5 w-3.5"
        />
        Details &amp; Metadata
      </NuxtLink>
    </div>

    <div class="mt-3 flex items-center gap-2">
      <USelect
        :model-value="item.stage"
        :items="stageMoveOptions"
        size="sm"
        color="neutral"
        variant="outline"
        class="min-w-0 flex-1"
        :ui="{
          base: 'h-8 w-full rounded-lg bg-slate-50 text-xs font-medium text-slate-700 ring-slate-200'
        }"
        aria-label="Move partner stage"
        @update:model-value="handleStageChange"
      />
      <UButton
        v-if="item.isOverride"
        icon="i-lucide-rotate-ccw"
        color="neutral"
        variant="outline"
        size="sm"
        square
        title="Reset to derived stage"
        aria-label="Reset to derived stage"
        class="h-8 w-8 shrink-0 rounded-lg"
        @click="emit('reset')"
      />
    </div>
  </article>
</template>
