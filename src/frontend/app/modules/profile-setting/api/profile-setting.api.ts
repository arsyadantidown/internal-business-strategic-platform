import { apiClient } from '~/api/client'
import { ENDPOINTS } from '~/api/endpoints'

export interface ChangePasswordPayload {
  old_password: string
  new_password: string
}

export interface ChangePasswordResponse {
  message?: string
}

export const profileSettingApi = {
  async changePassword(payload: ChangePasswordPayload): Promise<ChangePasswordResponse> {
    const response = await apiClient.post<ChangePasswordResponse>(
      ENDPOINTS.AUTH.CHANGE_PASSWORD,
      payload
    )
    return response.data
  }
}
