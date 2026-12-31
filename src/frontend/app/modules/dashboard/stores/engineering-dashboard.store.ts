import { defineStore } from 'pinia'
import { ref } from 'vue'
import { engineeringDashboardApi } from '../api/engineering.api'
import type {
  EngineeringDashboardData,
  EngineeringDashboardParams
} from '../types/engineering.types'

export const useEngineeringDashboardStore = defineStore('engineering-dashboard', () => {
  const dashboard = ref<EngineeringDashboardData | null>(null)
  const isLoading = ref(false)
  const errorMessage = ref<string | null>(null)

  const filters = ref<EngineeringDashboardParams>({
    year: null,
    business_unit: null
  })

  const fetchDashboard = async (overrideParams?: EngineeringDashboardParams) => {
    isLoading.value = true
    errorMessage.value = null
    const params = overrideParams ?? filters.value
    try {
      const res = await engineeringDashboardApi.getDashboard(params)
      if (res.success && res.data) {
        dashboard.value = res.data
      }
    } catch (err: unknown) {
      const errorObj = err as { response?: { data?: { message?: string } }; message?: string }
      errorMessage.value =
        errorObj?.response?.data?.message ||
        errorObj?.message ||
        'Gagal mengambil data engineering dashboard.'
    } finally {
      isLoading.value = false
    }
  }

  const resetFilters = async () => {
    filters.value = { year: null, business_unit: null }
    await fetchDashboard()
  }

  return {
    dashboard,
    isLoading,
    errorMessage,
    filters,
    fetchDashboard,
    resetFilters
  }
})
