import { apiClient } from '~/api/client'
import { ENDPOINTS } from '~/api/endpoints'
import type {
  CommercialDashboardParams,
  CommercialDashboardResponse
} from '../types/commercial.types'

export const commercialDashboardApi = {
  /**
   * GET /api/v1/commercial-dashboard
   */
  async getDashboard(params?: CommercialDashboardParams): Promise<CommercialDashboardResponse> {
    const cleanParams: Record<string, string | number> = {}
    if (params?.year) cleanParams.year = params.year
    if (params?.business_unit) cleanParams.business_unit = params.business_unit

    const response = await apiClient.get<CommercialDashboardResponse>(
      ENDPOINTS.DASHBOARD.COMMERCIAL,
      { params: cleanParams }
    )
    return response.data
  }
}
