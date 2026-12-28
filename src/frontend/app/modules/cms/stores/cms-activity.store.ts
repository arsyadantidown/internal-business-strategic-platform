import { defineStore } from 'pinia'
import { ref } from 'vue'
import { cmsActivityApi } from '../api/cms-activity.api'
import type { CmsActivityEntityType, CmsActivityItem } from '../types/cms-activity.types'

export const useCmsActivityStore = defineStore('cms-activity', () => {
  const recentActivities = ref<CmsActivityItem[]>([])
  const isLoading = ref(false)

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

  return {
    recentActivities,
    isLoading,
    fetchRecentActivities
  }
})
