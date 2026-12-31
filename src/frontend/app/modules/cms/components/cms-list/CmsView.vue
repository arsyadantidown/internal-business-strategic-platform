<script setup lang="ts">
import { computed, ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

import { usePortfolioStore } from '~/modules/portofolio/stores/portofolio.store'
import { useCmsActivityStore } from '../../stores/cms-activity.store'
import type { CmsActivityEntityType } from '../../types/cms-activity.types'

import type {
  CmsContent,
  CmsContentKind,
  CmsContentSaveAction,
  CmsFilters,
  CmsPartnershipFormValues,
  CmsPortfolioFormValues
} from '../../types/cms.types'
import { useCmsContent } from './useCmsContent'
import CmsPageHeader from './CmsPageHeader.vue'
import CmsStats from './CmsStats.vue'
import CmsRecentActivity from './CmsRecentActivity.vue'
import CmsContentPanel from './CmsContentPanel.vue'
import CmsPortfolioFormModal from '../cms-form/CmsPortfolioFormModal.vue'
import CmsPartnershipFormModal from '../cms-form/CmsPartnershipFormModal.vue'
import CmsContentDetailModal from '../cms-detail/CmsContentDetailModal.vue'
import CmsPartnershipDetailModal from '../cms-detail/CmsPartnershipDetailModal.vue'
import { useCmsPartnershipStore } from '../../stores/cms-partnership.store'
import { useCmsPortfolioStore } from '../../stores/cms-portfolio.store'
import CmsDeleteDialog from '../cms-delete/CmsDeleteDialog.vue'
import CmsPortfolioImportModal from '../cms-form/CmsPortfolioImportModal.vue'
import CmsPartnershipEditModal from '../cms-form/CmsPartnershipEditModal.vue'
import type {
  PartnershipDetailData,
  PartnershipUpdatePayload
} from '../../types/cms-partnership.types'

interface Props {
  initialKind?: CmsContentKind
}

const props = withDefaults(defineProps<Props>(), {
  initialKind: 'portfolio'
})

const toast = useToast()
const router = useRouter()
const portfolioStore = usePortfolioStore()
const {
  activeKind,
  activities,
  filters,
  currentPage,
  pageSize,
  stats,
  paginatedContents,
  totalResults,
  totalContents,
  isLoading,
  createContent,
  updateContent,
  deleteContent,
  setFilters,
  resetFilters,
  setPage,
  setPageSize
} = useCmsContent(props.initialKind)

const isPortfolioFormOpen = ref(false)
const isPartnershipFormOpen = ref(false)
const isDetailOpen = ref(false)

const isDeleteOpen = ref(false)
const selectedContent = ref<CmsContent | null>(null)
const editingContent = ref<CmsContent | null>(null)
const isImportModalOpen = ref(false)

const cmsActivityStore = useCmsActivityStore()

const activityEntityType = computed<CmsActivityEntityType>(() =>
  activeKind.value === 'partnership' ? 'PARTNERSHIP' : 'PROJECT'
)

const refreshRecentActivities = () => {
  cmsActivityStore.fetchRecentActivities(activityEntityType.value, 4)
}

const partnershipStore = useCmsPartnershipStore()
const cmsPortfolioStore = useCmsPortfolioStore()
const isPartnershipDetailOpen = ref(false)

const isPartnershipEditOpen = ref(false)
const editingPartnershipDetail = ref<PartnershipDetailData | null>(null)

const editingPortfolio = computed(() =>
  editingContent.value?.kind === 'portfolio' ? editingContent.value : null
)

const editingPartnership = computed(() =>
  editingContent.value?.kind === 'partnership' ? editingContent.value : null
)

const kpiStats = computed<CmsStat[]>(() => {
  if (activeKind.value === 'partnership') {
    const k = partnershipStore.kpi
    return [
      {
        key: 'total-partnerships',
        label: 'Total Partnerships',
        value: k.total_partnerships,
        hint: 'All registered partners',
        icon: 'i-lucide-handshake',
        tone: 'blue'
      },
      {
        key: 'active-partnerships',
        label: 'Active',
        value: k.active_partnerships,
        hint: 'Currently active partners',
        icon: 'i-lucide-circle-check-big',
        tone: 'emerald'
      },
      {
        key: 'inactive-partnerships',
        label: 'Inactive',
        value: k.inactive_partnerships,
        hint: 'Deactivated partners',
        icon: 'i-lucide-circle-off',
        tone: 'slate'
      },
      {
        key: 'completed-partnerships',
        label: 'Completed',
        value: k.completed_partnerships,
        hint: 'All required data filled',
        icon: 'i-lucide-shield-check',
        tone: 'blue'
      },
      {
        key: 'incomplete-partnerships',
        label: 'Incomplete',
        value: k.incomplete_partnerships,
        hint: 'Needs data completion',
        icon: 'i-lucide-alert-triangle',
        tone: 'rose'
      }
    ]
  }

  const p = cmsPortfolioStore.kpi
  return [
    {
      key: 'total-portfolio',
      label: 'Total Portfolio',
      value: p.total_portfolio,
      hint: 'All recorded projects',
      icon: 'i-lucide-briefcase',
      tone: 'blue'
    },
    {
      key: 'ongoing-portfolio',
      label: 'On Going',
      value: p.ongoing_portfolio,
      hint: 'Projects in progress',
      icon: 'i-lucide-clock',
      tone: 'amber'
    },
    {
      key: 'featured-portfolio',
      label: 'Featured',
      value: p.featured_portfolio,
      hint: 'Highlighted projects',
      icon: 'i-lucide-star',
      tone: 'blue'
    },
    {
      key: 'closed-portfolio',
      label: 'Closed',
      value: p.closed_portfolio,
      hint: 'Completed projects',
      icon: 'i-lucide-check-circle-2',
      tone: 'emerald'
    }
  ]
})

const isLoadingKpi = computed(() =>
  activeKind.value === 'partnership'
    ? partnershipStore.isLoadingKpi
    : cmsPortfolioStore.isLoadingKpi
)

onMounted(() => {
  if (activeKind.value === 'partnership') {
    partnershipStore.fetchKpi()
  } else {
    cmsPortfolioStore.fetchKpi()
  }
  refreshRecentActivities()
})
const openCreate = () => {
  editingContent.value = null
  router.push({
    query: {
      ...router.currentRoute.value.query,
      mode: 'add'
    }
  })
}
const openDetail = (content: CmsContent) => {
  if (content.kind === 'partnership') {
    isPartnershipDetailOpen.value = true
    partnershipStore.fetchPartnershipDetail(content.id)
    return
  }
  selectedContent.value = content
  isDetailOpen.value = true
}

const openEdit = async (content: CmsContent) => {
  editingContent.value = content
  isDetailOpen.value = false

  if (content.kind === 'portfolio') {
    isPortfolioFormOpen.value = true
    return
  }

  // Partnership: ambil data detail terbaru dari API lalu buka modal edit
  await partnershipStore.fetchPartnershipDetail(content.id)
  editingPartnershipDetail.value = partnershipStore.partnershipDetail
  isPartnershipEditOpen.value = true
}

const openEditFromDetail = (detail: PartnershipDetailData) => {
  isPartnershipDetailOpen.value = false
  editingPartnershipDetail.value = detail
  isPartnershipEditOpen.value = true
}

const handleSubmitPartnershipEdit = async ({
  id,
  data
}: {
  id: string
  data: PartnershipUpdatePayload
}) => {
  try {
    await partnershipStore.updatePartnership(id, data)
    toast.add({
      title: 'Partnership updated',
      description: 'Data partnership berhasil diperbarui.',
      color: 'success'
    })
    isPartnershipEditOpen.value = false
    editingPartnershipDetail.value = null
    await partnershipStore.fetchPartnerships({
      page: currentPage.value,
      page_size: pageSize.value,
      search: filters.value.search ? filters.value.search.trim() : undefined
    })
    await partnershipStore.fetchKpi()
    refreshRecentActivities()
  } catch (error: any) {
    toast.add({
      title: 'Update failed',
      description: error?.response?.data?.message || 'Gagal memperbarui data partnership.',
      color: 'error'
    })
  }
}

const openRequestDelete = (content: CmsContent) => {
  selectedContent.value = content
  isDeleteOpen.value = true
}

const saveActionPast: Record<CmsContentSaveAction, string> = {
  draft: 'saved as a draft',
  schedule: 'scheduled for publication',
  publish: 'published'
}

// Cukup refresh list data setelah modal sukses menyimpan
const handleSavePortfolio = () => {
  // Ambil data terbaru dengan mempertahankan halaman & pageSize yang sedang aktif
  portfolioStore.fetchProjects({
    page: currentPage.value,
    page_size: pageSize.value,
    search: filters.value.search ? filters.value.search.trim() : undefined,
    is_featured: filters.value.isFeatured !== undefined ? filters.value.isFeatured : undefined,
    industry_id: filters.value.industryId || undefined,
    project_status_id: filters.value.projectStatusId || undefined,
    year: filters.value.year ? Number(filters.value.year) : undefined,
    company_size_id: filters.value.companySizeId || undefined,
    customer_type_id: filters.value.customerTypeId || undefined,
    legal_structure_id: filters.value.legalStructureId || undefined,
    business_unit_id: filters.value.businessUnitId || undefined,
    tech_stack_id:
      filters.value.databaseId ||
      filters.value.backendStackId ||
      filters.value.frontendStackId ||
      undefined
  })
  cmsPortfolioStore.fetchKpi()
  refreshRecentActivities()
  isPortfolioFormOpen.value = false
  editingContent.value = null
}

const handleSavePartnership = (values: CmsPartnershipFormValues, action: CmsContentSaveAction) => {
  if (editingPartnership.value) {
    const updated = updateContent('partnership', editingPartnership.value.id, values)

    if (updated) {
      toast.add({
        title: 'Partnership content updated',
        description: `"${updated.title}" was ${saveActionPast[action]} successfully.`,
        color: 'success'
      })
    } else {
      toast.add({
        title: 'Update failed',
        description: 'The selected partnership content could not be found.',
        color: 'error'
      })
    }
  } else {
    const created = createContent('partnership', values)
    resetFilters()
    setPage(1)
    toast.add({
      title: 'Partnership content created',
      description: `"${created.title}" was ${saveActionPast[action]} successfully.`,
      color: 'success'
    })
  }

  isPartnershipFormOpen.value = false
  editingContent.value = null
}

const handleDeleteConfirm = async () => {
  const target = selectedContent.value
  if (!target) return
  // 1. Jika yang dihapus adalah konten Portfolio -> Panggil Backend API via Store
  if (target.kind === 'portfolio') {
    try {
      await portfolioStore.deleteProject(target.id)
      // Hapus juga dari audit trail CMS & state lokal
      deleteContent(target.kind, target.id)

      toast.add({
        title: 'Project deleted',
        description: `"${target.title}" has been permanently removed from the database.`,
        color: 'success'
      })
      cmsPortfolioStore.fetchKpi()
      refreshRecentActivities()
    } catch (error: any) {
      toast.add({
        title: 'Delete failed',
        description: error?.response?.data?.message || 'Failed to delete project from server.',
        color: 'error'
      })
    }
  } else {
    const deleted = await deleteContent(target.kind, target.id)
    if (deleted) {
      partnershipStore.fetchKpi()
      refreshRecentActivities()
      toast.add({
        title: 'Content deleted',
        description: `"${deleted.title}" has been removed from the library.`,
        color: 'success'
      })
    }
  }
  isDeleteOpen.value = false
  selectedContent.value = null
}

const handleFilters = (value: CmsFilters) => {
  setFilters(value)
}

const handleResetFilters = () => {
  resetFilters()
}

const handleDetailClose = () => {
  isDetailOpen.value = false
}

const handleDeleteClose = () => {
  isDeleteOpen.value = false
  selectedContent.value = null
}

const closePortfolioForm = () => {
  isPortfolioFormOpen.value = false
  editingContent.value = null
}

const closePartnershipForm = () => {
  isPartnershipFormOpen.value = false
  editingContent.value = null
}

const handleTogglePartnershipActive = async (content: CmsContent) => {
  if (content.kind !== 'partnership') return
  const nextActive = content.activeStatus !== 'Active'

  try {
    await partnershipStore.togglePartnershipActive(content.id, nextActive)
    partnershipStore.fetchKpi()
    refreshRecentActivities()
    toast.add({
      title: nextActive ? 'Partnership activated' : 'Partnership deactivated',
      description: `"${content.title}" berhasil di-${nextActive ? 'aktifkan' : 'nonaktifkan'}.`,
      color: 'success'
    })
  } catch (error: any) {
    toast.add({
      title: 'Update status failed',
      description: error?.response?.data?.message || 'Gagal mengubah status aktif partnership.',
      color: 'error'
    })
  }
}
</script>

<template>
  <div class="space-y-4 pb-8">
    <CmsPageHeader
      :kind="activeKind"
      @add-content="openCreate"
      @import-content="isImportModalOpen = true"
    />
    <CmsStats :stats="kpiStats" :is-loading="isLoadingKpi" />

    <CmsRecentActivity
      :activities="cmsActivityStore.recentActivities"
      :entity-type="activityEntityType"
      :is-loading="cmsActivityStore.isLoading"
    />

    <CmsContentPanel
      :kind="activeKind"
      :contents="paginatedContents"
      :filters="filters"
      :total-results="totalResults"
      :total-contents="totalContents"
      :current-page="currentPage"
      :page-size="pageSize"
      :is-loading="isLoading"
      @update:filters="handleFilters"
      @update:current-page="setPage"
      @update:page-size="setPageSize"
      @reset="handleResetFilters"
      @view="openDetail"
      @edit="openEdit"
      @delete="openRequestDelete"
      @toggle-active="handleTogglePartnershipActive"
    />

    <CmsPortfolioFormModal
      :is-open="isPortfolioFormOpen"
      :content="editingPortfolio"
      @close="closePortfolioForm"
      @save="handleSavePortfolio"
    />

    <CmsPartnershipFormModal
      :is-open="isPartnershipFormOpen"
      :content="editingPartnership"
      @close="closePartnershipForm"
      @save="handleSavePartnership"
    />
    <!-- Modal Import Projects -->
    <CmsPortfolioImportModal
      :is-open="isImportModalOpen"
      @close="isImportModalOpen = false"
      @success="
        () => {
          portfolioStore.fetchProjects()
          cmsPortfolioStore.fetchKpi()
          refreshRecentActivities()
        }
      "
    />

    <CmsContentDetailModal
      :is-open="isDetailOpen"
      :content="selectedContent"
      @close="handleDetailClose"
      @edit="openEdit"
    />

    <CmsPartnershipDetailModal
      :open="isPartnershipDetailOpen"
      :detail="partnershipStore.partnershipDetail"
      :is-loading="partnershipStore.isLoadingDetail"
      @close="isPartnershipDetailOpen = false"
      @edit="openEditFromDetail"
    />

    <CmsPartnershipEditModal
      :open="isPartnershipEditOpen"
      :detail="editingPartnershipDetail"
      :is-submitting="partnershipStore.isUpdating"
      @close="isPartnershipEditOpen = false"
      @submit="handleSubmitPartnershipEdit"
    />
    <CmsDeleteDialog
      :is-open="isDeleteOpen"
      :content="selectedContent"
      @close="handleDeleteClose"
      @confirm="handleDeleteConfirm"
    />
  </div>
</template>
