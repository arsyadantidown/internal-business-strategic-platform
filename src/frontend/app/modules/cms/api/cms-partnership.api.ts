import { apiClient } from '~/api/client'
import { ENDPOINTS } from '~/api/endpoints'
import type {
  PartnershipCategoriesResponse,
  PartnershipCategoryItem,
  PartnershipCreatePayload,
  PartnershipCreateResponse,
  PartnershipListItem,
  PartnershipListResponse,
  PartnershipDeleteResponse,
  PartnershipDocumentDeleteResponse,
  PartnershipListParams,
  PartnershipPagination,
  PartnershipDetailData,
  PartnershipDetailResponse,
  PartnershipUpdatePayload,
  PartnershipUpdateResponse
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
  },
  async getPartnerships(
    params?: PartnershipListParams
  ): Promise<{ items: PartnershipListItem[]; pagination: PartnershipPagination }> {
    const response = await apiClient.get<PartnershipListResponse>(ENDPOINTS.PARTNERSHIPS.BASE, {
      params
    })
    return (
      response.data.data || {
        items: [],
        pagination: { page: 1, page_size: 10, total: 0, total_pages: 1 }
      }
    )
  },
  async getPartnershipDetail(id: string): Promise<PartnershipDetailData> {
    const response = await apiClient.get<PartnershipDetailResponse>(
      ENDPOINTS.PARTNERSHIPS.DETAIL(id)
    )
    return response.data.data
  },

  async updatePartnership(
    id: string,
    payload: PartnershipUpdatePayload
  ): Promise<PartnershipUpdateResponse> {
    const response = await apiClient.patch<PartnershipUpdateResponse>(
      ENDPOINTS.PARTNERSHIPS.DETAIL(id),
      payload
    )
    return response.data
  },

  async togglePartnershipActive(id: string, isActive: boolean): Promise<PartnershipUpdateResponse> {
    const response = await apiClient.patch<PartnershipUpdateResponse>(
      ENDPOINTS.PARTNERSHIPS.DETAIL(id),
      { is_active: isActive }
    )
    return response.data
  },

  async deletePartnership(id: string): Promise<PartnershipDeleteResponse> {
    const response = await apiClient.delete<PartnershipDeleteResponse>(
      ENDPOINTS.PARTNERSHIPS.DETAIL(id)
    )
    return response.data
  },
  async deleteDocumentFile(
    partnershipId: string,
    documentId: string
  ): Promise<PartnershipDocumentDeleteResponse> {
    const response = await apiClient.delete<PartnershipDocumentDeleteResponse>(
      ENDPOINTS.PARTNERSHIPS.DELETE_DOCUMENT_FILE(partnershipId, documentId)
    )
    return response.data
  }
}
