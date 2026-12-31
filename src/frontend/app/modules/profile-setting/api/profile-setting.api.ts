import { apiClient } from '~/api/client'
import { ENDPOINTS } from '~/api/endpoints'

export interface ChangePasswordPayload {
  old_password: string
  new_password: string
}

export interface ChangePasswordResponse {
  message?: string
}

export interface UpdateProfilePayload {
  full_name: string
}

export interface UpdateProfileResponse {
  message?: string
  full_name?: string
}

export interface RequestEmailChangePayload {
  new_email: string
}

export interface RequestEmailChangeResponse {
  message?: string
  data?: {
    new_email: string
  }
}

export interface VerifyEmailChangePayload {
  otp: string
}

export interface VerifyEmailChangeResponse {
  message?: string
}
export interface ProfilePhotoResponse {
  message?: string
  photo_url?: string | null
}

export const profileSettingApi = {
  async changePassword(payload: ChangePasswordPayload): Promise<ChangePasswordResponse> {
    const response = await apiClient.post<ChangePasswordResponse>(
      ENDPOINTS.AUTH.CHANGE_PASSWORD,
      payload
    )
    return response.data
  },

  async updateProfile(payload: UpdateProfilePayload): Promise<UpdateProfileResponse> {
    const response = await apiClient.patch<UpdateProfileResponse>(ENDPOINTS.AUTH.ME, payload)
    return response.data
  },
  async requestEmailChange(
    payload: RequestEmailChangePayload
  ): Promise<RequestEmailChangeResponse> {
    const response = await apiClient.post<RequestEmailChangeResponse>(
      ENDPOINTS.AUTH.REQUEST_EMAIL_CHANGE,
      payload
    )
    return response.data
  },

  async verifyEmailChange(payload: VerifyEmailChangePayload): Promise<VerifyEmailChangeResponse> {
    const response = await apiClient.post<VerifyEmailChangeResponse>(
      ENDPOINTS.AUTH.VERIFY_EMAIL_CHANGE,
      payload
    )
    return response.data
  },
  async uploadPhoto(file: File): Promise<ProfilePhotoResponse> {
    const formData = new FormData()
    formData.append('file', file)

    const response = await apiClient.put<ProfilePhotoResponse>(ENDPOINTS.AUTH.PHOTO, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    return response.data
  },

  async deletePhoto(): Promise<ProfilePhotoResponse> {
    const response = await apiClient.delete<ProfilePhotoResponse>(ENDPOINTS.AUTH.PHOTO)
    return response.data
  }
}
