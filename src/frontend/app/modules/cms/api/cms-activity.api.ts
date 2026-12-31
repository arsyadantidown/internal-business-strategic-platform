import { apiClient } from '~/api/client'
import { ENDPOINTS } from '~/api/endpoints'
import type {
  CmsActivityItem,
  CmsActivityPagination,
  CmsActivityParams,
  CmsActivityResponse
} from '../types/cms-activity.types'

export const cmsActivityApi = {
  async getActivities(
    params?: CmsActivityParams
  ): Promise<{ items: CmsActivityItem[]; pagination: CmsActivityPagination }> {
    const cleanParams: Record<string, string | number> = {}
    if (params?.page) cleanParams.page = params.page
    if (params?.page_size) cleanParams.page_size = params.page_size
    if (params?.action) cleanParams.action = params.action
    if (params?.entity_type) cleanParams.entity_type = params.entity_type

    const response = await apiClient.get<CmsActivityResponse>(ENDPOINTS.ACTIVITIES.BASE, {
      params: cleanParams
    })
    return (
      response.data.data || {
        items: [],
        pagination: { page: 1, page_size: 4, total: 0, total_pages: 1 }
      }
    )
  }
}
