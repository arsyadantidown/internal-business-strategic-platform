import { defineStore } from 'pinia'
import { ref } from 'vue'
import { cmsActivityApi } from '../api/cms-activity.api'
import type {
  CmsActivityEntityType,
  CmsActivityItem,
  CmsActivityPagination,
  CmsActivityParams
} from '../types/cms-activity.types'

export const useCmsActivityStore = defineStore('cms-activity', () => {
  // State khusus card Recent Activity (4 item terbaru)
  const recentActivities = ref<CmsActivityItem[]>([])
  const isLoading = ref(false)

  // State khusus tabel Audit Log (dengan pagination & filter API)
  const items = ref<CmsActivityItem[]>([])
  const isLoadingTable = ref(false)
  const pagination = ref<CmsActivityPagination>({
    page: 1,
    page_size: 10,
    total: 0,
    total_pages: 1
  })

  const fetchRecentActivities = async (entityType: CmsActivityEntityType, limit = 4) => {
    isLoading.value = true
    try {
      const result = await cmsActivityApi.getActivities({
        page: 1,
        page_size: limit,
        entity_type: entityType
      })
      recentActivities.value = (result.items || []).slice(0, limit)
    } catch {
      recentActivities.value = []
    } finally {
      isLoading.value = false
    }
  }

  const fetchActivities = async (params?: CmsActivityParams) => {
    isLoadingTable.value = true
    try {
      const result = await cmsActivityApi.getActivities(params)
      items.value = result.items || []
      pagination.value = result.pagination || {
        page: params?.page ?? 1,
        page_size: params?.page_size ?? 10,
        total: 0,
        total_pages: 1
      }
    } catch {
      items.value = []
    } finally {
      isLoadingTable.value = false
    }
  }

  return {
    recentActivities,
    isLoading,
    fetchRecentActivities,
    items,
    isLoadingTable,
    pagination,
    fetchActivities
  }
})
