import { apiClient } from '~/api/client'
import { ENDPOINTS } from '~/api/endpoints'
import type {
  PartnershipCategoriesResponse,
  PartnershipCategoryItem,
  PartnershipCreatePayload,
  PartnershipCreateResponse
} from '../types/cms-partnership.types'

export const cmsPartnershipApi = {
  async getCategories(): Promise<PartnershipCategoryItem[]> {
    const response = await apiClient.get<PartnershipCategoriesResponse>(
      ENDPOINTS.PARTNERSHIPS.CATEGORIES
    )
    return response.data.data || []
  },
  async createPartnership(payload: PartnershipCreatePayload): Promise<PartnershipCreateResponse> {
    const response = await apiClient.post<PartnershipCreateResponse>(
      ENDPOINTS.PARTNERSHIPS.BASE,
      payload
    )
    return response.data
  }
}
