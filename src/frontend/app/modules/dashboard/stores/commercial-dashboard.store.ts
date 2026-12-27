import { defineStore } from 'pinia'
import { ref } from 'vue'
import { commercialDashboardApi } from '../api/commercial.api'
import type { CommercialDashboardData, CommercialDashboardParams } from '../types/commercial.types'

export const toAmount = (val?: string | number | null): number => {
  const num = Number(val ?? 0)
  return Number.isFinite(num) ? num : 0
}

export const formatCompactRupiah = (val?: string | number | null): string => {
  const num = toAmount(val)
  if (num <= 0) return 'Rp 0'
  if (num >= 1e12) return `Rp ${(num / 1e12).toFixed(2).replace(/\.?0+$/, '')}T`
  if (num >= 1e9) return `Rp ${(num / 1e9).toFixed(2).replace(/\.?0+$/, '')}B`
  if (num >= 1e6) return `Rp ${(num / 1e6).toFixed(2).replace(/\.?0+$/, '')}M`
  if (num >= 1e3) return `Rp ${(num / 1e3).toFixed(1).replace(/\.0$/, '')}K`
  return `Rp ${num.toLocaleString('id-ID')}`
}

export const useCommercialDashboardStore = defineStore('commercial-dashboard', () => {
  const dashboard = ref<CommercialDashboardData | null>(null)
  const isLoading = ref(false)
  const errorMessage = ref<string | null>(null)
  const availableYears = ref<number[]>([])

  const filters = ref<CommercialDashboardParams>({
    year: null,
    business_unit: null
  })

  const fetchDashboard = async (overrideParams?: CommercialDashboardParams) => {
    isLoading.value = true
    errorMessage.value = null
    const params = overrideParams ?? filters.value
    try {
      const res = await commercialDashboardApi.getDashboard(params)
      if (res.success && res.data) {
        dashboard.value = res.data
        // Simpan daftar tahun dari response awal (saat filter year kosong)
        if (!params.year && res.data.by_year?.length) {
          availableYears.value = [...res.data.by_year]
            .map((item) => item.year)
            .sort((a, b) => b - a)
        }
      }
    } catch (err: unknown) {
      const errorObj = err as { response?: { data?: { message?: string } }; message?: string }
      errorMessage.value =
        errorObj?.response?.data?.message ||
        errorObj?.message ||
        'Gagal mengambil data commercial dashboard.'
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
    availableYears,
    filters,
    fetchDashboard,
    resetFilters
  }
})
