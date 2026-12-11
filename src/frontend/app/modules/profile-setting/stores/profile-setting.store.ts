import { defineStore } from 'pinia'
import { ref } from 'vue'
import { useAuthStore } from '~/modules/auth/stores/auth.store'
import {
  profileSettingApi,
  type ChangePasswordPayload,
  type UpdateProfilePayload
} from '../api/profile-setting.api'

export const useProfileSettingStore = defineStore('profile-setting', () => {
  const authStore = useAuthStore()
  const isUpdatingPassword = ref(false)
  const isUpdatingProfile = ref(false)

  const changePassword = async (payload: ChangePasswordPayload) => {
    isUpdatingPassword.value = true
    try {
      return await profileSettingApi.changePassword(payload)
    } finally {
      isUpdatingPassword.value = false
    }
  }

  const updateProfile = async (payload: UpdateProfilePayload) => {
    isUpdatingProfile.value = true
    try {
      const res = await profileSettingApi.updateProfile(payload)
      await authStore.fetchCurrentUser() // Refresh user data after profile update
      return res
    } finally {
      isUpdatingProfile.value = false
    }
  }

  return {
    isUpdatingPassword,
    isUpdatingProfile,
    changePassword,
    updateProfile
  }
})
