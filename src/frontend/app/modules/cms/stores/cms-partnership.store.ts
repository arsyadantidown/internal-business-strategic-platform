import { defineStore } from 'pinia'
import { ref } from 'vue'
import { cmsPartnershipApi } from '../api/cms-partnership.api'
import type {
  PartnershipCategoryItem,
  PartnershipCreatePayload,
  PartnershipListItem
} from '../types/cms-partnership.types'

export const useCmsPartnershipStore = defineStore('cms-partnership', () => {
  const categories = ref<PartnershipCategoryItem[]>([])
  const isLoadingCategories = ref(false)
  const partnerships = ref<PartnershipListItem[]>([])
  const isLoadingPartnerships = ref(false)
  const isCreating = ref(false)
  const isDeleting = ref(false)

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
  const fetchPartnerships = async () => {
    isLoadingPartnerships.value = true
    try {
      partnerships.value = await cmsPartnershipApi.getPartnerships()
    } finally {
      isLoadingPartnerships.value = false
    }
  }

  const deletePartnership = async (id: string) => {
    isDeleting.value = true
    try {
      const response = await cmsPartnershipApi.deletePartnership(id)
      partnerships.value = partnerships.value.filter((item) => item.id !== id)
      return response
    } finally {
      isDeleting.value = false
    }
  }

  return {
    isCreating,
    createPartnership,
    categories,
    isLoadingCategories,
    fetchCategories,
    partnerships,
    isLoadingPartnerships,
    fetchPartnerships,
    isDeleting,
    deletePartnership
  }
})
