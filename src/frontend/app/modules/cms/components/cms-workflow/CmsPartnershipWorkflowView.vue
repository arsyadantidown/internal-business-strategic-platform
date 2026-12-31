<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { CmsWorkflowStage } from '../../types/cms.types'
import type {
  CmsPartnerProfileInput,
  CmsWorkflowItem,
  CmsWorkflowViewMode
} from '../../types/cmsWorkflow.types'
import {
  cmsWorkflowStageMeta,
  useCmsPartnershipWorkflow
} from '../../composables/useCmsPartnershipWorkflow'
import WorkflowPageHeader from './WorkflowPageHeader.vue'
import StageSummaryCard from './StageSummaryCard.vue'
import KanbanColumn from './KanbanColumn.vue'
import PartnerCard from './PartnerCard.vue'
import CmsWorkflowTable from './CmsWorkflowTable.vue'
import PartnerDetailsModal from './PartnerDetailsModal.vue'
import PartnerEditModal from './PartnerEditModal.vue'

const toast = useToast()

const {
  search,
  stageFilter,
  categoryFilter,
  categoryOptions,
  items,
  filteredItems,
  stageCounts,
  groupedItems,
  collaborationRows,
  moveStage,
  resetStage,
  updatePartnerProfile,
  exportPartnerDatabase,
  exportCollaborationHistory
} = useCmsPartnershipWorkflow()

const viewMode = ref<CmsWorkflowViewMode>('board')
const draggingItem = ref<CmsWorkflowItem | null>(null)
const dragOverStage = ref<CmsWorkflowStage | null>(null)

const activePartnerId = ref<string | null>(null)
const partnerModalMode = ref<'details' | 'edit' | null>(null)

const activePartner = computed(() =>
  items.value.find(item => item.id === activePartnerId.value) ?? null
)

const openDetails = (item: CmsWorkflowItem) => {
  activePartnerId.value = item.id
  partnerModalMode.value = 'details'
}

const openEdit = () => {
  if (!activePartner.value) return
  partnerModalMode.value = 'edit'
}

const closePartnerModal = () => {
  partnerModalMode.value = null
  activePartnerId.value = null
}

const backToDetails = () => {
  if (!activePartner.value) {
    closePartnerModal()
    return
  }
  partnerModalMode.value = 'details'
}

const handleSaveProfile = (payload: CmsPartnerProfileInput, stage: CmsWorkflowStage) => {
  const target = activePartner.value
  if (!target) return

  const stageChanged = target.stage !== stage
  if (!updatePartnerProfile(target.id, payload, stage)) return

  toast.add({
    title: 'Partner details updated',
    description: stageChanged
      ? `${payload.name} was saved and moved to ${stage}.`
      : `${payload.name} details were saved.`,
    color: 'success'
  })

  partnerModalMode.value = 'details'
}

const boardScroll = ref<HTMLElement | null>(null)
const canScrollLeft = ref(false)
const canScrollRight = ref(false)

const syncBoardScroll = () => {
  const el = boardScroll.value
  if (!el) {
    canScrollLeft.value = false
    canScrollRight.value = false
    return
  }

  const maxScroll = el.scrollWidth - el.clientWidth
  canScrollLeft.value = el.scrollLeft > 4
  canScrollRight.value = maxScroll > 4 && el.scrollLeft < maxScroll - 4
}

let boardResizeObserver: ResizeObserver | null = null

const observeBoard = () => {
  boardResizeObserver?.disconnect()
  if (!boardScroll.value) return

  boardResizeObserver = new ResizeObserver(syncBoardScroll)
  boardResizeObserver.observe(boardScroll.value)
}

onMounted(() => {
  window.addEventListener('resize', syncBoardScroll)
  nextTick(() => {
    observeBoard()
    syncBoardScroll()
  })
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', syncBoardScroll)
  boardResizeObserver?.disconnect()
})

watch(viewMode, () => {
  nextTick(() => {
    observeBoard()
    syncBoardScroll()
  })
})

watch(filteredItems, () => {
  nextTick(syncBoardScroll)
})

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
  <div class="space-y-3 pb-6">
    <WorkflowPageHeader
      @collaboration-history="handleExportCollaborations"
      @partner-database="handleExportPartners"
    />

    <section class="grid grid-cols-2 gap-3 lg:grid-cols-5">
      <button
        v-for="stat in boardStats"
        :key="stat.stage"
        type="button"
        class="h-full rounded-xl text-left transition-all focus-visible:outline-none"
        :class="
          stageFilter === stat.stage
            ? 'ring-2 ring-blue-500/30 ring-offset-2 ring-offset-slate-50'
            : 'hover:-translate-y-px'
        "
        @click="stageFilter = stageFilter === stat.stage ? 'all' : stat.stage"
      >
        <StageSummaryCard
          :stage="stat.stage"
          :count="stat.count"
        />
      </button>
    </section>

    <section class="flex flex-col gap-2.5 pt-1 sm:flex-row sm:items-center">
      <UInput
        v-model="search"
        size="md"
        leading-icon="i-lucide-search"
        placeholder="Search partner, ID, industry, expertise..."
        color="neutral"
        variant="outline"
        class="w-full flex-1"
        :ui="{
          base: 'h-9 rounded-lg bg-slate-50 text-sm shadow-none ring-slate-200/60'
        }"
      />

      <USelect
        v-model="stageFilter"
        :items="stageFilterOptions"
        size="md"
        color="neutral"
        variant="outline"
        class="w-full sm:w-40"
        :ui="{
          base: 'h-9 rounded-lg bg-slate-50 text-sm shadow-none ring-slate-200/60'
        }"
        aria-label="Filter by workflow stage"
      />

      <USelect
        v-model="categoryFilter"
        :items="categoryFilterOptions"
        size="md"
        color="neutral"
        variant="outline"
        class="w-full sm:w-44"
        :ui="{
          base: 'h-9 rounded-lg bg-slate-50 text-sm shadow-none ring-slate-200/60'
        }"
        aria-label="Filter by partner category"
      />

      <UButton
        v-if="hasFilters"
        variant="ghost"
        color="neutral"
        icon="i-lucide-x"
        label="Clear"
        class="h-9 shrink-0 rounded-lg text-slate-500"
        @click="resetFilters"
      />
    </section>

    <section class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <UButton
        color="primary"
        variant="solid"
        icon="i-lucide-plus"
        label="Add Card"
        size="md"
        class="h-9 w-full rounded-lg sm:w-56"
      />

      <div class="flex items-center justify-between gap-3 sm:justify-end">
        <span class="text-[13px] text-slate-400">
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
      class="relative"
    >
      <div
        ref="boardScroll"
        data-board-scroll
        class="snap-x snap-proximity overflow-x-auto pb-3"
        @scroll.passive="syncBoardScroll"
      >
        <div class="flex min-w-max gap-4 pr-8">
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
              @drag-start="handleDragStart($event, item)"
              @dragend="handleDragEnd"
              @move="handleMove(item, $event)"
              @reset="handleReset(item)"
              @details="openDetails(item)"
            />

            <div
              v-if="groupedItems[meta.stage].length === 0"
              class="flex flex-1 items-center justify-center rounded-xl border border-dashed border-slate-200/80 bg-white/40 px-3 py-10 text-center"
            >
              <p class="text-xs font-medium text-slate-400">
                Drop partners here
              </p>
            </div>
          </KanbanColumn>
        </div>
      </div>

      <div
        v-show="canScrollLeft"
        class="pointer-events-none absolute inset-y-0 left-0 w-10 bg-gradient-to-r from-slate-50 to-transparent"
      />
      <div
        v-show="canScrollRight"
        class="pointer-events-none absolute inset-y-0 right-0 w-12 bg-gradient-to-l from-slate-50 via-slate-50/60 to-transparent"
      />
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

    <PartnerDetailsModal
      v-if="partnerModalMode === 'details'"
      :is-open="Boolean(activePartner)"
      :item="activePartner"
      @close="closePartnerModal"
      @edit="openEdit"
    />

    <PartnerEditModal
      v-else-if="partnerModalMode === 'edit'"
      :is-open="Boolean(activePartner)"
      :item="activePartner"
      @close="backToDetails"
      @save="handleSaveProfile"
    />
  </div>
</template>

<style scoped>
[data-board-scroll] {
  scrollbar-width: thin;
  scrollbar-color: var(--color-slate-300) transparent;
}

[data-board-scroll]::-webkit-scrollbar {
  height: 8px;
}

[data-board-scroll]::-webkit-scrollbar-track {
  background: transparent;
}

[data-board-scroll]::-webkit-scrollbar-thumb {
  border-radius: 9999px;
  background-color: var(--color-slate-300);
}

[data-board-scroll]::-webkit-scrollbar-thumb:hover {
  background-color: var(--color-slate-400);
}
</style>
