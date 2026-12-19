import { defineStore } from 'pinia'
import { ref } from 'vue'
import { cmsPartnershipApi } from '../api/cms-partnership.api'
import type {
  PartnershipCategoryItem,
  PartnershipCreatePayload,
  PartnershipListItem,
  PartnershipListParams,
  PartnershipPagination,
  PartnershipDetailData
} from '../types/cms-partnership.types'

export const useCmsPartnershipStore = defineStore('cms-partnership', () => {
  const categories = ref<PartnershipCategoryItem[]>([])
  const isLoadingCategories = ref(false)
  const partnerships = ref<PartnershipListItem[]>([])
  const isLoadingPartnerships = ref(false)
  const isCreating = ref(false)
  const isDeleting = ref(false)
  const partnershipDetail = ref<PartnershipDetailData | null>(null)
  const isLoadingDetail = ref(false)

  const fetchPartnershipDetail = async (id: string) => {
    isLoadingDetail.value = true
    partnershipDetail.value = null
    try {
      partnershipDetail.value = await cmsPartnershipApi.getPartnershipDetail(id)
    } finally {
      isLoadingDetail.value = false
    }
  }

  const partnershipPagination = ref<PartnershipPagination>({
    page: 1,
    page_size: 10,
    total: 0,
    total_pages: 1
  })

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
  const fetchPartnerships = async (params?: PartnershipListParams) => {
    isLoadingPartnerships.value = true
    try {
      const result = await cmsPartnershipApi.getPartnerships(params)
      partnerships.value = result.items
      partnershipPagination.value = result.pagination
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
    deletePartnership,
    partnershipPagination,
    isLoadingDetail,
    partnershipDetail,
    fetchPartnershipDetail
  }
})
