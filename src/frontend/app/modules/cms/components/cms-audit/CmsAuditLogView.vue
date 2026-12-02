<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import type { CmsActivityKind, CmsActivityType } from '../../types/cms.types'
import { useCmsAuditTrail } from '../../composables/useCmsAuditTrail'
import { downloadCmsCsv } from '../../utils/cmsExport'
import { formatCmsDateTime } from '../../utils/cmsFormat'
import CmsPagination from '../cms-list/CmsPagination.vue'
import CmsAuditHeader from './CmsAuditHeader.vue'
import CmsAuditStats from './CmsAuditStats.vue'
import CmsAuditToolbar from './CmsAuditToolbar.vue'
import CmsAuditTable from './CmsAuditTable.vue'

const toast = useToast()
const { activities, addActivity } = useCmsAuditTrail()

const search = ref('')
const dateFrom = ref('')
const dateTo = ref('')
const kindFilter = ref<'all' | CmsActivityKind>('all')
const typeFilter = ref<'all' | CmsActivityType>('all')
const currentPage = ref(1)
const pageSize = ref(10)

const filteredActivities = computed(() => {
  const query = search.value.trim().toLowerCase()

  return activities.value.filter((activity) => {
    if (kindFilter.value !== 'all' && activity.kind !== kindFilter.value) return false
    if (typeFilter.value !== 'all' && activity.type !== typeFilter.value) return false

    if (dateFrom.value) {
      const itemDate = activity.timestamp.slice(0, 10)
      if (itemDate < dateFrom.value) return false
    }

    if (dateTo.value) {
      const itemDate = activity.timestamp.slice(0, 10)
      if (itemDate > dateTo.value) return false
    }

    if (!query) return true

    return [
      activity.id,
      activity.contentTitle,
      activity.detail ?? '',
      activity.actor,
      activity.type,
      activity.kind
    ].some(value => value.toLowerCase().includes(query))
  })
})

const paginatedActivities = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  return filteredActivities.value.slice(start, start + pageSize.value)
})

const contentActivityCount = computed(() =>
  activities.value.filter(a => a.kind === 'portfolio' || a.kind === 'partnership').length
)

const workflowActivityCount = computed(() =>
  activities.value.filter(a => a.kind === 'workflow').length
)

const exportsCount = computed(() =>
  activities.value.filter(a => a.type === 'exported').length
)

watch([search, dateFrom, dateTo, kindFilter, typeFilter], () => {
  currentPage.value = 1
})

const handleExport = () => {
  const rows = filteredActivities.value.map(item => [
    item.id,
    formatCmsDateTime(item.timestamp),
    item.actor,
    item.kind,
    item.type,
    item.contentTitle,
    item.detail ?? ''
  ])

  downloadCmsCsv(
    `cms-audit-log-${new Date().toISOString().slice(0, 10)}.csv`,
    ['Entry ID', 'Timestamp', 'Actor', 'Module', 'Action', 'Subject', 'Detail'],
    rows
  )

  addActivity({
    type: 'exported',
    kind: 'workflow',
    contentId: 'audit-log',
    contentTitle: 'CMS Audit Log',
    detail: `Exported ${filteredActivities.value.length} audit entries to CSV`
  })

  toast.add({
    title: 'Audit log exported',
    description: `${filteredActivities.value.length} entries downloaded as CSV.`,
    color: 'success'
  })
}
</script>

<template>
  <div class="space-y-4">
    <CmsAuditHeader @export="handleExport" />

    <CmsAuditStats
      :total-entries="activities.length"
      :content-activity="contentActivityCount"
      :workflow-activity="workflowActivityCount"
      :exports-count="exportsCount"
    />

    <CmsAuditToolbar
      v-model:search="search"
      v-model:date-from="dateFrom"
      v-model:date-to="dateTo"
      v-model:kind-filter="kindFilter"
      v-model:type-filter="typeFilter"
      :total-matching="filteredActivities.length"
    />

    <CmsAuditTable :items="paginatedActivities">
      <template
        v-if="filteredActivities.length > 0"
        #footer
      >
        <CmsPagination
          :current-page="currentPage"
          :page-size="pageSize"
          :total-items="filteredActivities.length"
          item-label="entries"
          @update:current-page="currentPage = $event"
          @update:page-size="pageSize = $event; currentPage = 1"
        />
      </template>
    </CmsAuditTable>
  </div>
</template>
