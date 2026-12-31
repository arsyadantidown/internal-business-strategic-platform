<script setup lang="ts">
import { onMounted } from 'vue'
import { useEngineeringDashboardStore } from '../../stores/engineering-dashboard.store'
import EngineeringHeader from './EngineeringHeader.vue'
import TechnicalProjectMetrics from './TechnicalProjectMetrics.vue'
import PortfolioExecutionStatus from './PortfolioExecutionStatus.vue'
import FeaturedPortfolioSection from './FeaturedPortfolioSection.vue'
import InternalResourceUtilization from './InternalResourceUtilization.vue'
import PortfolioCategoryOverview from './PortfolioCategoryOverview.vue'

const store = useEngineeringDashboardStore()

const handleYearChange = async (year: number | null) => {
  store.filters.year = year
  await store.fetchDashboard()
}

const handleBusinessUnitChange = async (businessUnit: string | null) => {
  store.filters.business_unit = businessUnit
  await store.fetchDashboard()
}

const handleReset = async () => {
  await store.resetFilters()
}

onMounted(async () => {
  await store.fetchDashboard()
})
</script>

<template>
  <div class="space-y-4">
    <!-- Header & Filters -->
    <EngineeringHeader
      :year="store.filters.year ?? null"
      :business-unit="store.filters.business_unit ?? null"
      :as-of="store.dashboard?.as_of"
      :is-loading="store.isLoading"
      @update:year="handleYearChange"
      @update:business-unit="handleBusinessUnitChange"
      @reset="handleReset"
    />

    <!-- Error Banner -->
    <div
      v-if="store.errorMessage"
      class="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs font-medium text-rose-700"
    >
      <UIcon name="i-lucide-alert-circle" class="h-4 w-4 shrink-0 text-rose-500" />
      <span>{{ store.errorMessage }}</span>
    </div>

    <!-- Loading State -->
    <div
      v-if="store.isLoading && !store.dashboard"
      class="flex flex-col items-center justify-center gap-2 rounded-2xl border border-slate-200 bg-white py-24"
    >
      <UIcon name="i-lucide-loader-2" class="h-7 w-7 animate-spin text-blue-600" />
      <p class="text-xs font-medium text-slate-500">Loading engineering dashboard...</p>
    </div>

    <template v-else-if="store.dashboard">
      <!-- Row 1: 4 KPI Cards -->
      <TechnicalProjectMetrics :summary="store.dashboard.summary" />

      <!-- Row 2: Status Chart | Featured Portfolio | Resource Utilization -->
      <div class="grid grid-cols-1 gap-4 lg:grid-cols-12">
        <div class="lg:col-span-4">
          <PortfolioExecutionStatus
            :status-counts="store.dashboard.status_counts"
            :total-projects="store.dashboard.summary.total_projects"
            :active-projects="store.dashboard.summary.active_projects"
            :overdue-projects="store.dashboard.summary.overdue_projects"
          />
        </div>

        <div class="lg:col-span-4">
          <FeaturedPortfolioSection :items="store.dashboard.featured_portfolio" />
        </div>

        <div class="lg:col-span-4">
          <InternalResourceUtilization :data="store.dashboard.internal_resource_utilization" />
        </div>
      </div>

      <!-- Row 3: Projects by Industry Vertical -->
      <PortfolioCategoryOverview
        :items="store.dashboard.by_industry"
        :total-projects="store.dashboard.summary.total_projects"
      />
    </template>
  </div>
</template>
