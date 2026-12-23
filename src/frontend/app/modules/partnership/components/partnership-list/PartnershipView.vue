<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useCmsPartnershipStore } from '~/modules/cms/stores/cms-partnership.store'
import type {
  PartnershipExportParams,
  PartnershipListParams
} from '~/modules/cms/types/cms-partnership.types'
import type { PartnershipApiFilterState } from './PartnershipFilters.vue'
import PartnershipPageHeader from './PartnershipPageHeader.vue'
import PartnershipFilters from './PartnershipFilters.vue'
import PartnershipTable from './PartnershipTable.vue'
import PartnershipPagination from './PartnershipPagination.vue'

const toast = useToast()
const cmsPartnershipStore = useCmsPartnershipStore()

const filters = ref<PartnershipApiFilterState>({
  search: '',
  includeInactive: false,
  completionStatus: ''
})

const currentPage = ref(1)
const pageSize = ref(10)
const isResetting = ref(false)
let searchDebounceTimer: ReturnType<typeof setTimeout> | null = null

const buildListParams = (): PartnershipListParams => {
  const params: PartnershipListParams = {
    page: currentPage.value,
    page_size: pageSize.value,
    include_inactive: filters.value.includeInactive
  }
  const keyword = filters.value.search.trim()
  if (keyword) params.search = keyword
  if (filters.value.completionStatus) {
    params.completion_status = filters.value.completionStatus
  }
  return params
}

const loadPartners = async () => {
  await cmsPartnershipStore.fetchPartnerships(buildListParams())
}

// Hapus searchDebounceTimer, ganti kedua watch menjadi 1 watch ini saja:
watch(
  () => [filters.value.search, filters.value.includeInactive, filters.value.completionStatus],
  () => {
    if (isResetting.value) return
    currentPage.value = 1
    loadPartners()
  }
)

const setPage = (page: number) => {
  currentPage.value = page
  loadPartners()
}

const setPageSize = (size: number) => {
  pageSize.value = size
  currentPage.value = 1
  loadPartners()
}

const resetFilters = () => {
  if (searchDebounceTimer) {
    clearTimeout(searchDebounceTimer)
    searchDebounceTimer = null
  }
  isResetting.value = true
  filters.value = {
    search: '',
    includeInactive: false,
    completionStatus: ''
  }
  currentPage.value = 1
  loadPartners()
  // Lepas guard setelah watcher tick selesai
  queueMicrotask(() => {
    isResetting.value = false
  })
}

const handleExport = async () => {
  const params: PartnershipExportParams = {
    include_inactive: filters.value.includeInactive,
    search: filters.value.search.trim() || null,
    completion_status: filters.value.completionStatus || null
  }
  try {
    await cmsPartnershipStore.exportPartnerships(params)
    toast.add({
      title: 'Export berhasil',
      description: 'Data partnership berhasil diunduh ke file Excel.',
      color: 'success'
    })
  } catch {
    toast.add({
      title: 'Export gagal',
      description: 'Terjadi kesalahan saat mengunduh file Excel.',
      color: 'error'
    })
  }
}

onMounted(() => {
  loadPartners()
})

onBeforeUnmount(() => {
  if (searchDebounceTimer) clearTimeout(searchDebounceTimer)
})
</script>

<template>
  <div class="space-y-4 pb-10">
    <PartnershipPageHeader :is-exporting="cmsPartnershipStore.isExporting" @export="handleExport" />

    <PartnershipFilters
      :model-value="filters"
      @update:model-value="(value) => (filters = value)"
      @reset="resetFilters"
    />

    <PartnershipTable
      :partners="cmsPartnershipStore.partnerships"
      :is-loading="cmsPartnershipStore.isLoadingPartnerships"
    >
      <template v-if="cmsPartnershipStore.partnershipPagination.total > 0" #footer>
        <PartnershipPagination
          :current-page="cmsPartnershipStore.partnershipPagination.page"
          :page-size="cmsPartnershipStore.partnershipPagination.page_size"
          :total-items="cmsPartnershipStore.partnershipPagination.total"
          @update:current-page="setPage"
          @update:page-size="setPageSize"
        />
      </template>
    </PartnershipTable>
  </div>
</template>
