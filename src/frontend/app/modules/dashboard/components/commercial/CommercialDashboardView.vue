<script setup lang="ts">
import { onMounted } from 'vue'
import { useCommercialDashboardStore } from '../../stores/commercial-dashboard.store'
import CommercialKpiCards from './CommercialKpiCards.vue'
import CommercialFunnelCard from './CommercialFunnelCard.vue'
import CommercialShareCards from './CommercialShareCards.vue'
import CommercialIndustryCard from './CommercialIndustryCard.vue'
import CommercialAccountManagerCard from './CommercialAccountManagerCard.vue'
import CommercialBottomGrid from './CommercialBottomGrid.vue'

const store = useCommercialDashboardStore()

const businessUnitOptions = [
  { label: 'All Business Units (ITMS, CSD, SI)', value: '' },
  { label: 'ITMS', value: 'ITMS' },
  { label: 'CSD', value: 'CSD' },
  { label: 'SI', value: 'SI' }
]

const handleYearChange = (event: Event) => {
  const val = (event.target as HTMLSelectElement).value
  store.filters.year = val ? Number(val) : null
  store.fetchDashboard()
}

const handleBusinessUnitChange = (event: Event) => {
  const val = (event.target as HTMLSelectElement).value
  store.filters.business_unit = val || null
  store.fetchDashboard()
}

onMounted(() => {
  store.fetchDashboard()
})
</script>

<template>
  <div class="space-y-5 pb-10">
    <!-- Header -->
    <div>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900">Commercial Dashboard</h1>
      <p class="mt-1 text-sm text-slate-500">
        Sales pipeline metrics, partnership prospects, and conversion performance
      </p>
    </div>

    <!-- Filters -->
    <div class="flex flex-wrap items-center gap-3">
      <div class="relative">
        <select
          :value="store.filters.year ?? ''"
          class="h-10 cursor-pointer appearance-none rounded-lg border border-slate-200 bg-white pr-9 pl-3.5 text-[13px] font-medium text-slate-700 shadow-2xs focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          @change="handleYearChange"
        >
          <option value="">All Years</option>
          <option v-for="year in store.availableYears" :key="year" :value="year">
            {{ year }}
          </option>
        </select>
        <UIcon
          name="i-lucide-calendar"
          class="pointer-events-none absolute top-1/2 right-3 h-4 w-4 -translate-y-1/2 text-slate-400"
        />
      </div>

      <div class="relative">
        <select
          :value="store.filters.business_unit ?? ''"
          class="h-10 cursor-pointer appearance-none rounded-lg border border-slate-200 bg-white pr-9 pl-3.5 text-[13px] font-medium text-slate-700 shadow-2xs focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          @change="handleBusinessUnitChange"
        >
          <option v-for="opt in businessUnitOptions" :key="opt.value" :value="opt.value">
            {{ opt.label }}
          </option>
        </select>
        <UIcon
          name="i-lucide-chevron-down"
          class="pointer-events-none absolute top-1/2 right-3 h-4 w-4 -translate-y-1/2 text-slate-400"
        />
      </div>

      <button
        type="button"
        class="inline-flex h-10 cursor-pointer items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 text-[13px] font-semibold text-slate-600 shadow-2xs transition-colors hover:bg-slate-50"
        @click="store.resetFilters()"
      >
        <UIcon name="i-lucide-rotate-ccw" class="h-4 w-4 text-slate-500" />
        <span>Reset</span>
      </button>
    </div>

    <!-- Error Banner -->
    <div
      v-if="store.errorMessage"
      class="flex items-center justify-between rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs font-medium text-rose-700"
    >
      <span>{{ store.errorMessage }}</span>
      <button
        type="button"
        class="cursor-pointer font-semibold underline"
        @click="store.fetchDashboard()"
      >
        Retry
      </button>
    </div>

    <!-- Loading Skeleton -->
    <div
      v-if="store.isLoading && !store.dashboard"
      class="flex min-h-[320px] items-center justify-center rounded-xl border border-slate-200/80 bg-white"
    >
      <div class="flex flex-col items-center gap-2">
        <UIcon name="i-lucide-loader-2" class="h-7 w-7 animate-spin text-blue-600" />
        <p class="text-xs font-medium text-slate-500">Loading commercial dashboard...</p>
      </div>
    </div>

    <!-- Main Dashboard Content -->
    <template v-else-if="store.dashboard">
      <CommercialKpiCards
        :summary="store.dashboard.summary"
        :financial-visible="store.dashboard.financial_visible"
      />

      <div class="grid grid-cols-1 gap-4 xl:grid-cols-12">
        <div class="xl:col-span-7">
          <CommercialFunnelCard
            :funnel="store.dashboard.funnel"
            :total-deals="store.dashboard.summary.total_deals"
            :financial-visible="store.dashboard.financial_visible"
          />
        </div>
        <div class="xl:col-span-5">
          <CommercialShareCards
            :business-units="store.dashboard.by_business_unit"
            :customer-types="store.dashboard.by_customer_type"
            :total-deals="store.dashboard.summary.total_deals"
            :financial-visible="store.dashboard.financial_visible"
          />
        </div>
      </div>

      <div class="grid grid-cols-1 gap-4 xl:grid-cols-2">
        <CommercialIndustryCard
          :industries="store.dashboard.by_industry"
          :financial-visible="store.dashboard.financial_visible"
        />
        <CommercialAccountManagerCard
          :managers="store.dashboard.by_account_manager"
          :financial-visible="store.dashboard.financial_visible"
        />
      </div>

      <CommercialBottomGrid
        :top-customers="store.dashboard.top_customers"
        :by-year="store.dashboard.by_year"
        :top-partners="store.dashboard.top_partners"
        :financial-visible="store.dashboard.financial_visible"
      />
    </template>
  </div>
</template>
