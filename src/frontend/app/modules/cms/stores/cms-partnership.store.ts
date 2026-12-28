import { defineStore } from 'pinia'
import { ref } from 'vue'
import { cmsPartnershipApi } from '../api/cms-partnership.api'
import type {
  PartnershipCategoryItem,
  PartnershipCreatePayload,
  PartnershipListItem,
  PartnershipListParams,
  PartnershipPagination,
  PartnershipDetailData,
  PartnershipUpdatePayload,
  PartnershipExportParams,
  PartnershipKpiData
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
  const isUpdating = ref(false)
  const deletingDocumentIds = ref<string[]>([])
  const uploadingDocumentId = ref<string | null>(null)
  const downloadingDocumentId = ref<string | null>(null)
  const isExporting = ref(false)
  const kpi = ref<PartnershipKpiData>({
    total_partnerships: 0,
    active_partnerships: 0,
    inactive_partnerships: 0,
    completed_partnerships: 0,
    incomplete_partnerships: 0
  })
  const isLoadingKpi = ref(false)

  const fetchKpi = async () => {
    isLoadingKpi.value = true
    try {
      kpi.value = await cmsPartnershipApi.getKpi()
    } finally {
      isLoadingKpi.value = false
    }
  }

  const exportPartnerships = async (params?: PartnershipExportParams) => {
    isExporting.value = true
    try {
      const blob = await cmsPartnershipApi.exportPartnerships(params)
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      const dateStr = new Date().toISOString().slice(0, 10)
      link.href = url
      link.download = `partnerships-export-${dateStr}.xlsx`
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } finally {
      isExporting.value = false
    }
  }
  const downloadDocumentFile = async (
    partnershipId: string,
    documentId: string,
    fileName?: string | null
  ) => {
    downloadingDocumentId.value = documentId
    try {
      const blob = await cmsPartnershipApi.downloadDocumentFile(partnershipId, documentId)
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = fileName || 'document.pdf'
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } finally {
      downloadingDocumentId.value = null
    }
  }

  const uploadDocumentFile = async (partnershipId: string, documentId: string, file: File) => {
    uploadingDocumentId.value = documentId
    try {
      const response = await cmsPartnershipApi.uploadDocumentFile(partnershipId, documentId, file)
      if (
        response.data &&
        partnershipDetail.value &&
        partnershipDetail.value.id === partnershipId
      ) {
        partnershipDetail.value = {
          ...partnershipDetail.value,
          contract: {
            ...partnershipDetail.value.contract,
            documents: partnershipDetail.value.contract.documents.map((doc) =>
              doc.id === documentId ? response.data! : doc
            )
          }
        }
      }
      return response
    } finally {
      uploadingDocumentId.value = null
    }
  }

  const deleteDocumentFile = async (partnershipId: string, documentId: string) => {
    if (!deletingDocumentIds.value.includes(documentId)) {
      deletingDocumentIds.value = [...deletingDocumentIds.value, documentId]
    }
    try {
      const response = await cmsPartnershipApi.deleteDocumentFile(partnershipId, documentId)
      if (partnershipDetail.value && partnershipDetail.value.id === partnershipId) {
        partnershipDetail.value = {
          ...partnershipDetail.value,
          contract: {
            ...partnershipDetail.value.contract,
            documents: partnershipDetail.value.contract.documents.filter(
              (doc) => doc.id !== documentId
            )
          }
        }
      }
      return response
    } finally {
      deletingDocumentIds.value = deletingDocumentIds.value.filter((id) => id !== documentId)
    }
  }
  const updatePartnership = async (id: string, payload: PartnershipUpdatePayload) => {
    isUpdating.value = true
    try {
      const response = await cmsPartnershipApi.updatePartnership(id, payload)
      // Hanya timpa partnershipDetail jika response benar-benar punya struktur detail lengkap
      if (response.data && response.data.contract?.documents) {
        partnershipDetail.value = response.data
      }
      return response
    } finally {
      isUpdating.value = false
    }
  }

  const fetchPartnershipDetail = async (id: string, options?: { silent?: boolean }) => {
    const isSilent = options?.silent === true
    if (!isSilent) {
      isLoadingDetail.value = true
      partnershipDetail.value = null
    }
    try {
      partnershipDetail.value = await cmsPartnershipApi.getPartnershipDetail(id)
    } finally {
      if (!isSilent) {
        isLoadingDetail.value = false
      }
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

  const togglePartnershipActive = async (id: string, isActive: boolean) => {
    isUpdating.value = true
    try {
      const response = await cmsPartnershipApi.togglePartnershipActive(id, isActive)
      partnerships.value = partnerships.value.map((item) =>
        item.id === id ? { ...item, is_active: isActive } : item
      )
      return response
    } finally {
      isUpdating.value = false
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
    fetchPartnershipDetail,
    isUpdating,
    updatePartnership,
    togglePartnershipActive,
    deletingDocumentIds,
    deleteDocumentFile,
    uploadingDocumentId,
    uploadDocumentFile,
    downloadingDocumentId,
    downloadDocumentFile,
    isExporting,
    exportPartnerships,
    kpi,
    isLoadingKpi,
    fetchKpi
  }
})
