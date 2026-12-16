import { apiClient } from '~/api/client'
import { ENDPOINTS } from '~/api/endpoints'
import type {
  PartnershipCategoriesResponse,
  PartnershipCategoryItem
} from '../types/cms-partnership.types'

export const cmsPartnershipApi = {
  async getCategories(): Promise<PartnershipCategoryItem[]> {
    const response = await apiClient.get<PartnershipCategoriesResponse>(
      ENDPOINTS.PARTNERSHIPS.CATEGORIES
    )
    return response.data.data || []
  }
}
