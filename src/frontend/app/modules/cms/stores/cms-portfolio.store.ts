import { defineStore } from 'pinia'
import { ref } from 'vue'
import { projectApi } from '../api/project.api'
import type { PortfolioKpiData } from '../types/project.types'

export const useCmsPortfolioStore = defineStore('cms-portfolio', () => {
  const kpi = ref<PortfolioKpiData>({
    total_portfolio: 0,
    ongoing_portfolio: 0,
    featured_portfolio: 0,
    closed_portfolio: 0
  })
  const isLoadingKpi = ref(false)

  const fetchKpi = async () => {
    isLoadingKpi.value = true
    try {
      kpi.value = await projectApi.getKpi()
    } finally {
      isLoadingKpi.value = false
    }
  }

  return {
    kpi,
    isLoadingKpi,
    fetchKpi
  }
})
