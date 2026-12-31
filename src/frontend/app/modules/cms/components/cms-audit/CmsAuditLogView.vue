<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useCmsActivityStore } from '../../stores/cms-activity.store'
import type { CmsActivityAction, CmsActivityEntityType } from '../../types/cms-activity.types'
import { downloadCmsCsv } from '../../utils/cmsExport'
import { formatCmsDateTime } from '../../utils/cmsFormat'
import CmsPagination from '../cms-list/CmsPagination.vue'
import CmsAuditHeader from './CmsAuditHeader.vue'
import CmsAuditStats from './CmsAuditStats.vue'
import CmsAuditToolbar from './CmsAuditToolbar.vue'
import CmsAuditTable from './CmsAuditTable.vue'

const toast = useToast()
const activityStore = useCmsActivityStore()

const search = ref('')
const dateFrom = ref('')
const dateTo = ref('')
const entityTypeFilter = ref<'' | CmsActivityEntityType>('')
const actionFilter = ref<'' | CmsActivityAction>('')
const currentPage = ref(1)
const pageSize = ref(10)

const loadActivities = () => {
  activityStore.fetchActivities({
    page: currentPage.value,
    page_size: pageSize.value,
    entity_type: entityTypeFilter.value || null,
    action: actionFilter.value || null
  })
}

// Dropdown filter API -> reset ke page 1 dan hit API 1x
watch([entityTypeFilter, actionFilter], () => {
  currentPage.value = 1
  loadActivities()
})

const handlePageChange = (page: number) => {
  currentPage.value = page
  loadActivities()
}

const handlePageSizeChange = (size: number) => {
  pageSize.value = size
  currentPage.value = 1
  loadActivities()
}

// Filter tambahan client-side (search & date) untuk halaman yang sedang tampil
const displayedItems = computed(() => {
  const query = search.value.trim().toLowerCase()
  return activityStore.items.filter((item) => {
    if (dateFrom.value && item.date.slice(0, 10) < dateFrom.value) return false
    if (dateTo.value && item.date.slice(0, 10) > dateTo.value) return false
    if (!query) return true
    return [
      item.id,
      item.entity?.name ?? '',
      item.actor?.name ?? '',
      item.action,
      item.entity_type
    ].some((v) => v.toLowerCase().includes(query))
  })
})

const contentActivityCount = computed(
  () =>
    activityStore.items.filter(
      (a) => a.entity_type === 'PROJECT' || a.entity_type === 'PARTNERSHIP'
    ).length
)

const exportsCount = computed(
  () => activityStore.items.filter((a) => a.action === 'EXPORTED').length
)

const handleExport = () => {
  const rows = displayedItems.value.map((item) => [
    item.id,
    formatCmsDateTime(item.date),
    item.actor?.name ?? '',
    item.entity_type,
    item.action,
    item.entity?.name ?? ''
  ])

  downloadCmsCsv(
    `cms-audit-log-${new Date().toISOString().slice(0, 10)}.csv`,
    ['Entry ID', 'Timestamp', 'Actor', 'Module', 'Action', 'Subject'],
    rows
  )

  toast.add({
    title: 'Audit log exported',
    description: `${displayedItems.value.length} entries downloaded as CSV.`,
    color: 'success'
  })
}

onMounted(() => {
  loadActivities()
})
</script>

<template>
  <div class="space-y-4">
    <CmsAuditHeader @export="handleExport" />

    <CmsAuditStats
      :total-entries="activityStore.pagination.total"
      :content-activity="contentActivityCount"
      :workflow-activity="0"
      :exports-count="exportsCount"
    />

    <CmsAuditToolbar
      v-model:search="search"
      v-model:date-from="dateFrom"
      v-model:date-to="dateTo"
      v-model:entity-type-filter="entityTypeFilter"
      v-model:action-filter="actionFilter"
      :total-matching="activityStore.pagination.total"
    />

    <CmsAuditTable :items="displayedItems" :is-loading="activityStore.isLoadingTable">
      <template v-if="activityStore.pagination.total > 0" #footer>
        <CmsPagination
          :current-page="activityStore.pagination.page"
          :page-size="activityStore.pagination.page_size"
          :total-items="activityStore.pagination.total"
          item-label="entries"
          @update:current-page="handlePageChange"
          @update:page-size="handlePageSizeChange"
        />
      </template>
    </CmsAuditTable>
  </div>
</template>
