import { defineStore } from 'pinia'
import { ref } from 'vue'
import { profileSettingApi, type ChangePasswordPayload } from '../api/profile-setting.api'

export const useProfileSettingStore = defineStore('profile-setting', () => {
  const isUpdatingPassword = ref(false)

  const changePassword = async (payload: ChangePasswordPayload) => {
    isUpdatingPassword.value = true
    try {
      return await profileSettingApi.changePassword(payload)
    } finally {
      isUpdatingPassword.value = false
    }
  }

  return {
    isUpdatingPassword,
    changePassword
  }
})
