<script setup lang="ts">
import { computed, ref } from 'vue'
import { partners as allPartners, partnershipStats } from './partnership.data'
import { downloadPartnersCsv, usePartnershipList } from './usePartnershipList'
import PartnershipPageHeader from './PartnershipPageHeader.vue'
import PartnershipStats from './PartnershipStats.vue'
import PartnershipFilters from './PartnershipFilters.vue'
import PartnershipMoreFilters from './PartnershipMoreFilters.vue'
import PartnershipTable from './PartnershipTable.vue'
import PartnershipPagination from './PartnershipPagination.vue'

const toast = useToast()

const {
  filters,
  advanced,
  currentPage,
  pageSize,
  filteredPartners,
  paginatedPartners,
  advancedActiveCount,
  setPage,
  setPageSize,
  resetFilters,
  resetAdvanced,
  applyAdvanced
} = usePartnershipList()

const isMoreFiltersOpen = ref(false)

const updateFilters = (value: typeof filters.value) => {
  filters.value = value
}

const toggleMoreFilters = () => {
  isMoreFiltersOpen.value = !isMoreFiltersOpen.value
}

const handleApplyAdvanced = (value: typeof advanced.value) => {
  applyAdvanced(value)
  isMoreFiltersOpen.value = false
  toast.add({
    title: 'Filters applied',
    description: `${filteredPartners.value.length} partner(s) match the current filters.`,
    color: 'primary'
  })
}

const handleResetAll = () => {
  resetFilters()
  resetAdvanced()
  isMoreFiltersOpen.value = false
}

const handleExport = (scope: 'filtered' | 'all') => {
  const rows = scope === 'filtered' ? filteredPartners.value : allPartners
  downloadPartnersCsv(rows, scope === 'filtered' ? 'partners-filtered' : 'partners-all')
  toast.add({
    title: 'Export ready',
    description: `${rows.length} partner(s) exported to CSV.`,
    color: 'success'
  })
}

const totalResults = computed(() => filteredPartners.value.length)
</script>

<template>
  <div class="space-y-4 pb-10">
    <PartnershipPageHeader
      @export="handleExport"
    />

    <PartnershipStats :stats="partnershipStats" />

    <PartnershipFilters
      :model-value="filters"
      :advanced-active-count="advancedActiveCount"
      @update:model-value="updateFilters"
      @toggle-more="toggleMoreFilters"
      @reset="handleResetAll"
    />

    <PartnershipMoreFilters
      v-if="isMoreFiltersOpen"
      :model-value="advanced"
      @apply="handleApplyAdvanced"
      @close="isMoreFiltersOpen = false"
    />

    <PartnershipTable :partners="paginatedPartners">
      <template
        v-if="totalResults > 0"
        #footer
      >
        <PartnershipPagination
          :current-page="currentPage"
          :page-size="pageSize"
          :total-items="totalResults"
          @update:current-page="setPage"
          @update:page-size="setPageSize"
        />
      </template>
    </PartnershipTable>
  </div>
</template>
