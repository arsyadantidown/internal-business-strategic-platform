import { defineStore } from 'pinia'
import { ref } from 'vue'
import { cmsPartnershipApi } from '../api/cms-partnership.api'
import type {
  PartnershipCategoryItem,
  PartnershipCreatePayload
} from '../types/cms-partnership.types'

export const useCmsPartnershipStore = defineStore('cms-partnership', () => {
  const categories = ref<PartnershipCategoryItem[]>([])
  const isLoadingCategories = ref(false)
  const isCreating = ref(false)

  const createPartnership = async (payload: PartnershipCreatePayload) => {
    isCreating.value = true
    try {
      return await cmsPartnershipApi.createPartnership(payload)
    } finally {
      isCreating.value = false
    }
  }

  const fetchCategories = async () => {
    isLoadingCategories.value = true
    try {
      categories.value = await cmsPartnershipApi.getCategories()
    } finally {
      isLoadingCategories.value = false
    }
  }

  return {
    isCreating,
    createPartnership,
    categories,
    isLoadingCategories,
    fetchCategories
  }
})
