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
  PartnershipUpdateResponse,
  PartnershipExportParams,
  PartnershipDocumentUploadResponse,
  PartnershipKpiData,
  PartnershipKpiResponse
} from '../types/cms-partnership.types'

export const cmsPartnershipApi = {
  async getKpi(): Promise<PartnershipKpiData> {
    const response = await apiClient.get<PartnershipKpiResponse>(ENDPOINTS.PARTNERSHIPS.KPI)
    return response.data.data
  },
  async exportPartnerships(params?: PartnershipExportParams): Promise<Blob> {
    const response = await apiClient.get<Blob>(ENDPOINTS.PARTNERSHIPS.EXPORT, {
      params,
      responseType: 'blob'
    })
    return response.data
  },
  async downloadDocumentFile(partnershipId: string, documentId: string): Promise<Blob> {
    const response = await apiClient.get<Blob>(
      ENDPOINTS.PARTNERSHIPS.DOWNLOAD_DOCUMENT_FILE(partnershipId, documentId),
      { responseType: 'blob' }
    )
    return response.data
  },
  async uploadDocumentFile(
    partnershipId: string,
    documentId: string,
    file: File
  ): Promise<PartnershipDocumentUploadResponse> {
    const formData = new FormData()
    formData.append('file', file)

    const response = await apiClient.post<PartnershipDocumentUploadResponse>(
      ENDPOINTS.PARTNERSHIPS.UPLOAD_DOCUMENT_FILE(partnershipId, documentId),
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      }
    )
    return response.data
  },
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
