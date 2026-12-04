<script setup lang="ts">
import { computed, ref } from 'vue'
import type { CmsWorkflowStage } from '../../types/cms.types'
import type { CmsWorkflowItem, CmsWorkflowViewMode } from '../../types/cmsWorkflow.types'
import {
  cmsWorkflowStageMeta,
  useCmsPartnershipWorkflow
} from '../../composables/useCmsPartnershipWorkflow'
import WorkflowPageHeader from './WorkflowPageHeader.vue'
import StageSummaryCard from './StageSummaryCard.vue'
import KanbanColumn from './KanbanColumn.vue'
import PartnerCard from './PartnerCard.vue'
import CmsWorkflowTable from './CmsWorkflowTable.vue'

const toast = useToast()

const {
  search,
  stageFilter,
  categoryFilter,
  categoryOptions,
  filteredItems,
  stageCounts,
  groupedItems,
  collaborationRows,
  moveStage,
  resetStage,
  exportPartnerDatabase,
  exportCollaborationHistory
} = useCmsPartnershipWorkflow()

const viewMode = ref<CmsWorkflowViewMode>('board')
const draggingItem = ref<CmsWorkflowItem | null>(null)
const dragOverStage = ref<CmsWorkflowStage | null>(null)

const hasFilters = computed(() =>
  Boolean(search.value.trim()) || stageFilter.value !== 'all' || categoryFilter.value !== 'all'
)

const boardStats = computed(() =>
  cmsWorkflowStageMeta.map(meta => ({
    stage: meta.stage,
    count: stageCounts.value[meta.stage]
  }))
)

const stageFilterOptions = [
  { label: 'All stages', value: 'all' },
  ...cmsWorkflowStageMeta.map(meta => ({
    label: meta.label,
    value: meta.stage
  }))
]

const categoryFilterOptions = computed(() => [
  { label: 'All categories', value: 'all' },
  ...categoryOptions.value.map(category => ({
    label: category,
    value: category
  }))
])

const totalPartners = computed(() =>
  Object.values(stageCounts.value).reduce((sum, count) => sum + count, 0)
)

const resetFilters = () => {
  search.value = ''
  stageFilter.value = 'all'
  categoryFilter.value = 'all'
}

const handleMove = (item: CmsWorkflowItem, stage: CmsWorkflowStage) => {
  if (!moveStage(item, stage)) return

  toast.add({
    title: 'Workflow stage updated',
    description: `${item.name} moved from ${item.stage} to ${stage}.`,
    color: 'success'
  })
}

const handleReset = (item: CmsWorkflowItem) => {
  if (!resetStage(item)) return

  toast.add({
    title: 'Stage override removed',
    description: `${item.name} now follows its partner status.`,
    color: 'neutral'
  })
}

const handleDragStart = (event: DragEvent, item: CmsWorkflowItem) => {
  draggingItem.value = item
  if (event.dataTransfer) {
    event.dataTransfer.effectAllowed = 'move'
    event.dataTransfer.setData('text/plain', item.id)
  }
}

const handleDragEnd = () => {
  draggingItem.value = null
  dragOverStage.value = null
}

const handleDrop = (stage: CmsWorkflowStage) => {
  dragOverStage.value = null
  const item = draggingItem.value
  draggingItem.value = null
  if (!item) return

  handleMove(item, stage)
}

const handleExportPartners = () => {
  const count = filteredItems.value.length
  exportPartnerDatabase()
  toast.add({
    title: 'Partner database exported',
    description: `${count} records were written to CSV.`,
    color: 'success'
  })
}

const handleExportCollaborations = () => {
  const count = collaborationRows.value.length
  exportCollaborationHistory()
  toast.add({
    title: 'Collaboration history exported',
    description: `${count} collaboration records were written to CSV.`,
    color: 'success'
  })
}
</script>

<template>
  <div class="space-y-5 pb-8">
    <WorkflowPageHeader
      @collaboration-history="handleExportCollaborations"
      @partner-database="handleExportPartners"
    />

    <section class="grid grid-cols-2 gap-4 lg:grid-cols-5">
      <button
        v-for="stat in boardStats"
        :key="stat.stage"
        type="button"
        class="rounded-xl text-left transition-shadow focus-visible:outline-none"
        :class="
          stageFilter === stat.stage
            ? 'ring-2 ring-primary/30 ring-offset-2 ring-offset-slate-50'
            : ''
        "
        @click="stageFilter = stageFilter === stat.stage ? 'all' : stat.stage"
      >
        <StageSummaryCard
          :stage="stat.stage"
          :count="stat.count"
        />
      </button>
    </section>

    <section class="flex flex-col gap-3 sm:flex-row sm:items-center">
      <UInput
        v-model="search"
        size="lg"
        leading-icon="i-lucide-search"
        placeholder="Search partner, ID, industry, expertise..."
        color="neutral"
        variant="outline"
        class="w-full flex-1"
        :ui="{
          base: 'h-10 rounded-lg bg-white text-sm shadow-sm'
        }"
      />

      <USelect
        v-model="stageFilter"
        :items="stageFilterOptions"
        size="lg"
        color="neutral"
        variant="outline"
        class="w-full sm:w-40"
        :ui="{
          base: 'h-10 rounded-lg bg-white text-sm shadow-sm'
        }"
        aria-label="Filter by workflow stage"
      />

      <USelect
        v-model="categoryFilter"
        :items="categoryFilterOptions"
        size="lg"
        color="neutral"
        variant="outline"
        class="w-full sm:w-44"
        :ui="{
          base: 'h-10 rounded-lg bg-white text-sm shadow-sm'
        }"
        aria-label="Filter by partner category"
      />

      <UButton
        v-if="hasFilters"
        variant="ghost"
        color="neutral"
        icon="i-lucide-x"
        label="Clear"
        class="h-10 shrink-0 rounded-lg text-slate-500"
        @click="resetFilters"
      />
    </section>

    <section class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <UButton
        color="primary"
        variant="solid"
        icon="i-lucide-plus"
        label="Add Card"
        size="lg"
        class="h-10 w-56 rounded-xl"
      />

      <div class="flex items-center justify-between gap-3 sm:justify-end">
        <span class="text-sm text-slate-400">
          {{ filteredItems.length }} of {{ totalPartners }} partners
        </span>
        <div class="flex items-center rounded-lg bg-slate-200/70 p-0.5">
          <button
            type="button"
            class="inline-flex h-8 items-center gap-1.5 rounded-md px-3 text-xs transition-colors"
            :class="
              viewMode === 'board'
                ? 'bg-white font-semibold text-blue-600 shadow-sm'
                : 'font-medium text-slate-600 hover:text-slate-800'
            "
            @click="viewMode = 'board'"
          >
            <UIcon
              name="i-lucide-columns-3"
              class="h-4 w-4"
            />
            Board
          </button>
          <button
            type="button"
            class="inline-flex h-8 items-center gap-1.5 rounded-md px-3 text-xs transition-colors"
            :class="
              viewMode === 'table'
                ? 'bg-white font-semibold text-blue-600 shadow-sm'
                : 'font-medium text-slate-600 hover:text-slate-800'
            "
            @click="viewMode = 'table'"
          >
            <UIcon
              name="i-lucide-table-2"
              class="h-4 w-4"
            />
            Table
          </button>
        </div>
      </div>
    </section>

    <section
      v-if="viewMode === 'board'"
      class="overflow-x-auto pb-4"
    >
      <div class="flex gap-4">
        <KanbanColumn
          v-for="meta in cmsWorkflowStageMeta"
          :key="meta.stage"
          :stage="meta.stage"
          :count="stageCounts[meta.stage]"
          :drag-over="dragOverStage === meta.stage"
          @dragover.prevent="dragOverStage = meta.stage"
          @dragleave="dragOverStage = null"
          @drop.prevent="handleDrop(meta.stage)"
        >
          <PartnerCard
            v-for="item in groupedItems[meta.stage]"
            :key="item.id"
            :item="item"
            :meta="meta"
            @drag-start="handleDragStart($event, item)"
            @dragend="handleDragEnd"
            @move="handleMove(item, $event)"
            @reset="handleReset(item)"
          />

          <div
            v-if="groupedItems[meta.stage].length === 0"
            class="flex flex-1 items-center justify-center rounded-xl border border-dashed border-slate-200 bg-white/50 px-3 py-10 text-center"
          >
            <p class="text-xs font-medium text-slate-400">
              Drop partners here
            </p>
          </div>
        </KanbanColumn>
      </div>
    </section>

    <CmsWorkflowTable
      v-else
      :items="filteredItems"
      @move="handleMove"
      @reset="handleReset"
    />

    <p class="flex items-start gap-1.5 px-1 text-xs leading-5 text-slate-400">
      <UIcon
        name="i-lucide-info"
        class="mt-0.5 h-3.5 w-3.5 shrink-0"
      />
      Workflow stage changes and export actions are recorded in the administrative audit trail.
      Stage overrides are stored in this browser; production workflows require backend persistence.
    </p>
  </div>
</template>
