<script setup lang="ts">
import { computed } from 'vue'
import { partners as allPartners } from './partnership.data'
import { downloadPartnersCsv, usePartnershipList } from './usePartnershipList'
import PartnershipPageHeader from './PartnershipPageHeader.vue'
import PartnershipFilters from './PartnershipFilters.vue'
import PartnershipTable from './PartnershipTable.vue'
import PartnershipPagination from './PartnershipPagination.vue'

const toast = useToast()

const { filters, currentPage, pageSize, filteredPartners, paginatedPartners, setPage, setPageSize, resetFilters } =
  usePartnershipList()

const totalResults = computed(() => filteredPartners.value.length)

const handleExport = (scope: 'filtered' | 'all') => {
  const rows = scope === 'filtered' ? filteredPartners.value : allPartners
  downloadPartnersCsv(rows, scope === 'filtered' ? 'partners-filtered' : 'partners-all')
  toast.add({
    title: 'Export ready',
    description: `${rows.length} partner(s) exported to CSV.`,
    color: 'success'
  })
}
</script>

<template>
  <div class="space-y-4 pb-10">
    <PartnershipPageHeader @export="handleExport" />

    <PartnershipFilters
      :model-value="filters"
      @update:model-value="(value) => (filters = value)"
      @reset="resetFilters"
    />

    <PartnershipTable :partners="paginatedPartners">
      <template v-if="totalResults > 0" #footer>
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
