import { defineStore } from 'pinia'
import { ref } from 'vue'
import { useAuthStore } from '~/modules/auth/stores/auth.store'
import {
  profileSettingApi,
  type ChangePasswordPayload,
  type RequestEmailChangePayload,
  type UpdateProfilePayload,
  type VerifyEmailChangePayload
} from '../api/profile-setting.api'

export const useProfileSettingStore = defineStore('profile-setting', () => {
  const authStore = useAuthStore()
  const isUpdatingPassword = ref(false)
  const isUpdatingProfile = ref(false)
  const isRequestingEmailChange = ref(false)
  const isVerifyingEmailChange = ref(false)
  const isUpdatingPhoto = ref(false)
  const isDeletingPhoto = ref(false)

  const uploadPhoto = async (file: File) => {
    isUpdatingPhoto.value = true
    try {
      const res = await profileSettingApi.uploadPhoto(file)
      await authStore.fetchCurrentUser()
      return res
    } finally {
      isUpdatingPhoto.value = false
    }
  }

  const deletePhoto = async () => {
    isDeletingPhoto.value = true
    try {
      const res = await profileSettingApi.deletePhoto()
      await authStore.fetchCurrentUser()
      return res
    } finally {
      isDeletingPhoto.value = false
    }
  }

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
      await authStore.fetchCurrentUser()
      return res
    } finally {
      isUpdatingProfile.value = false
    }
  }

  const requestEmailChange = async (payload: RequestEmailChangePayload) => {
    isRequestingEmailChange.value = true
    try {
      return await profileSettingApi.requestEmailChange(payload)
    } finally {
      isRequestingEmailChange.value = false
    }
  }

  const verifyEmailChange = async (payload: VerifyEmailChangePayload) => {
    isVerifyingEmailChange.value = true
    try {
      const res = await profileSettingApi.verifyEmailChange(payload)
      await authStore.fetchCurrentUser()
      return res
    } finally {
      isVerifyingEmailChange.value = false
    }
  }

  return {
    isUpdatingPassword,
    isUpdatingProfile,
    isRequestingEmailChange,
    isVerifyingEmailChange,
    isUpdatingPhoto,
    isDeletingPhoto,
    uploadPhoto,
    deletePhoto,
    changePassword,
    updateProfile,
    requestEmailChange,
    verifyEmailChange
  }
})
