import { apiClient } from '~/api/client'
import { ENDPOINTS } from '~/api/endpoints'
import type {
  EngineeringDashboardParams,
  EngineeringDashboardResponse
} from '../types/engineering.types'

export const engineeringDashboardApi = {
  /**
   * GET /api/v1/engineering-dashboard
   */
  async getDashboard(params?: EngineeringDashboardParams): Promise<EngineeringDashboardResponse> {
    const cleanParams: Record<string, string | number> = {}
    if (params?.year) cleanParams.year = params.year
    if (params?.business_unit) cleanParams.business_unit = params.business_unit

    const response = await apiClient.get<EngineeringDashboardResponse>(
      ENDPOINTS.DASHBOARD.ENGINEERING,
      { params: cleanParams }
    )
    return response.data
  }
}
