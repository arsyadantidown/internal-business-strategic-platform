<script setup lang="ts">
import { computed, ref } from 'vue'
import type { CmsWorkflowStage } from '../../types/cms.types'
import type { CmsWorkflowItem } from '../../types/cmsWorkflow.types'
import { cmsWorkflowStageMeta } from '../../composables/useCmsPartnershipWorkflow'
import { getCmsInitials } from '../../utils/cmsFormat'
import { stageStyles } from './cmsWorkflow.styles'

interface Props {
  item: CmsWorkflowItem
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'move', stage: CmsWorkflowStage): void
  (e: 'reset' | 'details'): void
  (e: 'drag-start', event: DragEvent): void
}>()

const style = computed(() => stageStyles[props.item.stage])

const cardRef = ref<HTMLElement | null>(null)

const handleDragStart = (event: DragEvent) => {
  if (cardRef.value && event.dataTransfer) {
    event.dataTransfer.effectAllowed = 'move'
    event.dataTransfer.setDragImage(cardRef.value, 24, 24)
  }
  emit('drag-start', event)
}

const moveOptions = computed(() =>
  cmsWorkflowStageMeta
    .filter(meta => meta.stage !== props.item.stage)
    .map(meta => ({
      label: meta.label,
      dotClass: stageStyles[meta.stage].dotClass,
      onSelect: () => emit('move', meta.stage)
    }))
)
</script>

<template>
  <article
    ref="cardRef"
    class="group flex flex-col rounded-xl bg-white p-4 shadow-[0_1px_2px_rgba(0,0,0,0.04)] transition-shadow hover:shadow-md"
  >
    <div class="flex items-start justify-between gap-2.5">
      <div class="flex min-w-0 items-start gap-2.5">
        <span
          class="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-full border text-[11px] font-bold"
          :class="style.avatarClass"
        >
          {{ getCmsInitials(item.name) }}
        </span>
        <div class="min-w-0">
          <p
            class="truncate text-[13px] leading-5 font-semibold text-slate-900"
            :title="item.name"
          >
            {{ item.name }}
          </p>
          <p class="mt-0.5 truncate text-[11px] leading-4 text-slate-400">
            {{ item.id }}
          </p>
        </div>
      </div>

      <button
        type="button"
        draggable="true"
        class="-mt-1 -mr-1 inline-flex h-7 w-7 shrink-0 cursor-grab items-center justify-center rounded-md text-slate-300 transition-colors hover:bg-slate-100 hover:text-slate-500 active:cursor-grabbing"
        aria-label="Drag to move partner"
        @dragstart="handleDragStart"
        @click.stop
      >
        <UIcon
          name="i-lucide-grip-vertical"
          class="h-4 w-4"
        />
      </button>
    </div>

    <div class="mt-3 flex min-h-6 flex-wrap items-center gap-1.5">
      <span
        class="inline-flex items-center gap-1.5 rounded-full border px-2 py-0.5 text-[10px] font-semibold"
        :class="style.statusBadgeClass"
      >
        <span
          class="h-1.5 w-1.5 rounded-full"
          :class="style.dotClass"
        />
        {{ style.label }}
      </span>
      <span class="inline-flex max-w-full items-center truncate rounded-full bg-slate-100 px-2 py-0.5 text-[10px] font-medium text-slate-600">
        {{ item.category }}
      </span>
    </div>

    <div class="mt-auto pt-3.5">
      <div class="flex items-center justify-between gap-2 border-t border-slate-100 pt-3">
        <button
          type="button"
          class="inline-flex w-fit items-center gap-1.5 text-[11px] font-semibold text-blue-600 transition-colors hover:text-blue-700 hover:underline"
          @pointerdown.stop
          @mousedown.stop
          @click.stop="emit('details')"
        >
          <UIcon
            name="i-lucide-eye"
            class="h-3.5 w-3.5"
          />
          <span>Details &amp; Metadata</span>
        </button>

        <div class="flex items-center gap-1">
          <button
            v-if="item.isOverride"
            type="button"
            class="inline-flex h-7 w-7 items-center justify-center rounded-md text-slate-400 transition-colors hover:bg-slate-100 hover:text-slate-700"
            title="Reset to derived stage"
            aria-label="Reset to derived stage"
            @click="emit('reset')"
          >
            <UIcon
              name="i-lucide-rotate-ccw"
              class="h-3.5 w-3.5"
            />
          </button>

          <UDropdownMenu
            :items="moveOptions"
            :content="{ align: 'end' }"
          >
            <button
              type="button"
              class="inline-flex h-7 items-center gap-1 rounded-md px-2 text-[11px] font-medium text-slate-500 transition-colors hover:bg-slate-100 hover:text-slate-700"
              aria-label="Move partner stage"
            >
              <span>Move to…</span>
              <UIcon
                name="i-lucide-chevron-down"
                class="h-3 w-3 text-slate-400"
              />
            </button>

            <template #item-leading="{ item: option }">
              <span
                class="mx-1 inline-block h-1.5 w-1.5 rounded-full"
                :class="option.dotClass"
              />
            </template>
          </UDropdownMenu>
        </div>
      </div>
    </div>
  </article>
</template>
