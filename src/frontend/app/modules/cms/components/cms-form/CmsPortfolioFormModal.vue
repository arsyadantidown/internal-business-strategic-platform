<script setup lang="ts">
import { ref, reactive, computed, watch, onBeforeUnmount } from 'vue'
import type { CmsPortfolioContent } from '../../types/cms.types'
import { usePortfolioStore } from '~/modules/portofolio/stores/portofolio.store'
import { useMasterDataStore } from '~/modules/portofolio/stores/master-data.store'
import { projectApi } from '~/modules/cms/api/project.api'
import { cmsControlClass, cmsControlStateClass } from '../../utils/cmsForm'
import CmsFormField from './CmsFormField.vue'
import CmsRichTextEditor from './CmsRichTextEditor.vue'
import CmsUploadArea from './CmsUploadArea.vue'
import { useCmsPortfolioForm } from '../../composables/useCmsPortfolioForm'

interface Props {
  isOpen: boolean
  content: CmsPortfolioContent | null
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'save'): void
}>()

const toast = useToast()

// 1. Inisialisasi Stores
const portfolioStore = usePortfolioStore()
const masterDataStore = useMasterDataStore()

// 2. Inisialisasi Form State & Logic dari Composable
const {
  form,
  estimatedProfit,
  populateFormFromStore,
  preparePayloads,
  addPartner,
  removePartner,
  addSuccessMetric,
  removeSuccessMetric,
  revertSection
} = useCmsPortfolioForm()

// --- Tabs Navigasi Cepat ---
type TabKey = 'project' | 'customer-contract' | 'financials' | 'content-media'
const activeTab = ref<TabKey>('project')
const scrollContainerRef = ref<HTMLElement | null>(null)

const tabs: { key: TabKey; label: string; targetId: string }[] = [
  { key: 'project', label: 'Project Information', targetId: 'section-project-information' },
  {
    key: 'customer-contract',
    label: 'Customer & Contract',
    targetId: 'section-customer-information'
  },
  { key: 'financials', label: 'Financials & Metrics', targetId: 'section-financial-information' },
  { key: 'content-media', label: 'Content & Media', targetId: 'section-project-content' }
]

const scrollToSection = (tab: { key: TabKey; targetId: string }) => {
  activeTab.value = tab.key
  const el = document.getElementById(tab.targetId)
  if (el && scrollContainerRef.value) {
    el.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

const parsePointList = (text?: string | null): string[] => {
  if (!text) return ['']
  const items = text
    .split(/\s*\|\s*|\n/)
    .map((s) => s.trim())
    .filter(Boolean)
  return items.length > 0 ? items : ['']
}

const challengesList = ref<string[]>([''])
const solutionsList = ref<string[]>([''])
let isSyncingPoints = false

const addChallengeItem = () => {
  if (!allowEdit['project-content']) return
  challengesList.value.push('')
}

const removeChallengeItem = (index: number) => {
  if (!allowEdit['project-content']) return
  if (challengesList.value.length > 1) {
    challengesList.value.splice(index, 1)
  } else {
    challengesList.value[0] = ''
  }
}

const addSolutionItem = () => {
  if (!allowEdit['project-content']) return
  solutionsList.value.push('')
}

const removeSolutionItem = (index: number) => {
  if (!allowEdit['project-content']) return
  if (solutionsList.value.length > 1) {
    solutionsList.value.splice(index, 1)
  } else {
    solutionsList.value[0] = ''
  }
}

watch(
  () => form.project_challenges,
  (val) => {
    if (isSyncingPoints) return
    challengesList.value = parsePointList(val)
  },
  { immediate: true }
)

watch(
  () => form.project_solution,
  (val) => {
    if (isSyncingPoints) return
    solutionsList.value = parsePointList(val)
  },
  { immediate: true }
)

watch(
  challengesList,
  (list) => {
    isSyncingPoints = true
    form.project_challenges = list
      .map((s) => s.trim())
      .filter(Boolean)
      .join(' | ')
    isSyncingPoints = false
  },
  { deep: true }
)

watch(
  solutionsList,
  (list) => {
    isSyncingPoints = true
    form.project_solution = list
      .map((s) => s.trim())
      .filter(Boolean)
      .join(' | ')
    isSyncingPoints = false
  },
  { deep: true }
)

// Media local states
export interface DisplayMediaItem {
  id?: string
  file?: File
  category: string
  title: string
  previewUrl?: string
  isExisting: boolean
}

const featuredCover = ref<DisplayMediaItem | null>(null)
const galleryFiles = ref<DisplayMediaItem[]>([])
const caseStudyFile = ref<DisplayMediaItem | null>(null)
const supportingDocuments = ref<DisplayMediaItem[]>([])
const deletedFileIds = ref<string[]>([])
const submitProgressText = ref('')

// Hidden file input refs untuk tombol Change Image & Replace File
const coverInputRef = ref<HTMLInputElement | null>(null)
const caseStudyInputRef = ref<HTMLInputElement | null>(null)

const triggerCoverReplace = () => {
  if (!allowEdit['media-documents']) return
  coverInputRef.value?.click()
}

const onCoverReplaceChange = (event: Event) => {
  const input = event.target as HTMLInputElement
  if (input.files && input.files.length > 0) {
    handleCoverImage(Array.from(input.files))
    input.value = ''
  }
}

const triggerCaseStudyReplace = () => {
  if (!allowEdit['media-documents']) return
  caseStudyInputRef.value?.click()
}

const onCaseStudyReplaceChange = (event: Event) => {
  const input = event.target as HTMLInputElement
  if (input.files && input.files.length > 0) {
    handleCaseStudy(Array.from(input.files))
    input.value = ''
  }
}

const syncMediaFromDetail = (files: any[]) => {
  if (featuredCover.value?.previewUrl && !featuredCover.value.isExisting) {
    URL.revokeObjectURL(featuredCover.value.previewUrl)
  }
  galleryFiles.value.forEach((item) => {
    if (item.previewUrl && !item.isExisting) {
      URL.revokeObjectURL(item.previewUrl)
    }
  })

  featuredCover.value = null
  galleryFiles.value = []
  caseStudyFile.value = null
  supportingDocuments.value = []
  deletedFileIds.value = []

  if (!Array.isArray(files) || files.length === 0) return

  const coverItem = files.find(
    (f: any) =>
      f.file_category === 'image' && (f.file_title === 'Featured Cover' || f.sort_order === 0)
  )
  if (coverItem) {
    featuredCover.value = {
      id: coverItem.id,
      category: 'image',
      title: coverItem.file_title || 'Featured Cover',
      previewUrl: coverItem.file_url,
      isExisting: true
    }
  }

  const galleryItems = files.filter((f: any) => {
    if (f.file_category !== 'image') return false
    if (coverItem && f.id === coverItem.id) return false
    return true
  })
  galleryFiles.value = galleryItems.map((f: any) => ({
    id: f.id,
    category: 'image',
    title: f.file_title || f.file_name || 'Gallery Image',
    previewUrl: f.file_url,
    isExisting: true
  }))

  const caseItem = files.find((f: any) => f.file_category === 'case_study')
  if (caseItem) {
    caseStudyFile.value = {
      id: caseItem.id,
      category: 'case_study',
      title: caseItem.file_title || caseItem.file_name || 'Case Study (PDF)',
      previewUrl: caseItem.file_url,
      isExisting: true
    }
  }

  const docItems = files.filter((f: any) => f.file_category === 'document')
  supportingDocuments.value = docItems.map((f: any) => ({
    id: f.id,
    category: 'document',
    title: f.file_title || f.file_name || 'Supporting Document',
    previewUrl: f.file_url,
    isExisting: true
  }))
}

// Partner dropdown options
const partnerRoleOptions = [
  { value: 'principal', label: 'Principal' },
  { value: 'vendor', label: 'Vendor' }
]
const partnerList = ref<{ label: string; value: string }[]>([])

// Lazy load master data & partners
const loadOptionsOnDemand = async () => {
  masterDataStore.fetchAllMasterData()

  if (partnerList.value.length === 0) {
    try {
      const resPartners = await projectApi.getPartners()
      partnerList.value = (resPartners || []).map((p: any) => ({
        label: p.partner_name || p.name || '',
        value: p.id
      }))
    } catch (err) {
      console.error('Failed to load partners', err)
    }
  }
}

// Options dropdown Master Data
const businessUnitOptions = computed(() => masterDataStore.businessUnitOptions)
const projectStatusOptions = computed(() => masterDataStore.projectStatusOptions)
const industryOptions = computed(() => masterDataStore.industryOptions)
const companySizeOptions = computed(() => masterDataStore.companySizeOptions)
const customerTypeOptions = computed(() => masterDataStore.customerTypeOptions)
const legalStructureOptions = computed(() => masterDataStore.legalStructureOptions)
const productOptions = computed(() => masterDataStore.productOptions)
const techStackOptions = computed(() => {
  return (masterDataStore.techStacks || []).map((t: any) => ({
    label: t.tech_stack_name || t.name || '',
    value: t.id
  }))
})

// Label badge di header modal
const currentStatusLabel = computed(() => {
  const found = projectStatusOptions.value.find((o) => o.value === form.project_status_id)
  return found?.label || ''
})

const currentBusinessUnitLabel = computed(() => {
  const found = businessUnitOptions.value.find((o) => o.value === form.business_unit_id)
  return found?.label || ''
})

// State Allow Edit Checkbox (Default false)
const allowEdit = reactive<Record<string, boolean>>({
  'project-information': false,
  'customer-information': false,
  'contract-governance': false,
  'financial-information': false,
  'project-content': false,
  'products-tech-partners': false,
  'media-documents': false
})

// Deteksi jika user meng-uncheck section: otomatis revert isian section tersebut ke data asli!
watch(
  () => ({ ...allowEdit }),
  (newVal, oldVal) => {
    Object.keys(newVal).forEach((key) => {
      if (oldVal && oldVal[key] === true && newVal[key] === false) {
        revertSection(key)
        if (key === 'media-documents') {
          syncMediaFromDetail(form.existing_files)
        }
      }
    })
  }
)

const resetAllowEdit = () => {
  Object.keys(allowEdit).forEach((key) => {
    allowEdit[key] = false
  })
}

watch(
  () => props.isOpen,
  (isOpen) => {
    if (!isOpen) {
      resetAllowEdit()
      isYearOpen.value = false
      activeTab.value = 'project'
    }
  }
)

// --- Year Picker Popover State ---
const isYearOpen = ref(false)
const currentYear = new Date().getFullYear()
const yearPickerBase = ref(Math.floor((Number(form.year) || currentYear) / 12) * 12)

watch(
  () => form.year,
  (newYear) => {
    if (newYear) {
      yearPickerBase.value = Math.floor(Number(newYear) / 12) * 12
    }
  }
)

const displayedYears = computed(() => {
  const start = yearPickerBase.value
  return Array.from({ length: 12 }, (_, i) => start + i)
})

const prevYears = () => {
  yearPickerBase.value -= 12
}

const nextYears = () => {
  yearPickerBase.value += 12
}

const selectYear = (yr: number) => {
  form.year = String(yr)
  isYearOpen.value = false
}

watch(
  () => [props.isOpen, props.content],
  async ([isOpen, content]) => {
    if (isOpen) {
      loadOptionsOnDemand()

      if (content && typeof content === 'object' && 'id' in content && content.id) {
        const detail = await portfolioStore.fetchProjectDetail(content.id)
        if (detail) {
          populateFormFromStore(detail)
          syncMediaFromDetail(detail.files || [])
        }
      }
    }
  },
  { immediate: true }
)

// Toggle helpers untuk Products & Tech Stacks
const toggleProduct = (id: string) => {
  if (!allowEdit['products-tech-partners']) return
  const idx = form.product_ids.indexOf(id)
  if (idx === -1) form.product_ids.push(id)
  else form.product_ids.splice(idx, 1)
}

const toggleTechStack = (id: string) => {
  if (!allowEdit['products-tech-partners']) return
  const idx = form.tech_stack_ids.indexOf(id)
  if (idx === -1) form.tech_stack_ids.push(id)
  else form.tech_stack_ids.splice(idx, 1)
}

// Media handlers
const handleCoverImage = (files: File[]) => {
  if (!allowEdit['media-documents'] || !files.length || !files[0]) return
  const file = files[0]
  if (featuredCover.value) {
    if (featuredCover.value.id) {
      deletedFileIds.value.push(featuredCover.value.id)
    }
    if (featuredCover.value.previewUrl && !featuredCover.value.isExisting) {
      URL.revokeObjectURL(featuredCover.value.previewUrl)
    }
  }
  featuredCover.value = {
    file,
    category: 'image',
    title: file.name || 'Featured Cover',
    previewUrl: URL.createObjectURL(file),
    isExisting: false
  }
}

const removeCoverImage = () => {
  if (!allowEdit['media-documents']) return
  if (featuredCover.value) {
    if (featuredCover.value.id) {
      deletedFileIds.value.push(featuredCover.value.id)
    }
    if (featuredCover.value.previewUrl && !featuredCover.value.isExisting) {
      URL.revokeObjectURL(featuredCover.value.previewUrl)
    }
  }
  featuredCover.value = null
}

const handleGalleryImages = (files: File[]) => {
  if (!allowEdit['media-documents']) return
  files.forEach((file) => {
    galleryFiles.value.push({
      file,
      category: 'image',
      title: file.name,
      previewUrl: URL.createObjectURL(file),
      isExisting: false
    })
  })
}

const removeGalleryImage = (index: number) => {
  if (!allowEdit['media-documents']) return
  const item = galleryFiles.value[index]
  if (item) {
    if (item.id) {
      deletedFileIds.value.push(item.id)
    }
    if (item.previewUrl && !item.isExisting) {
      URL.revokeObjectURL(item.previewUrl)
    }
    galleryFiles.value.splice(index, 1)
  }
}

const handleCaseStudy = (files: File[]) => {
  if (!allowEdit['media-documents'] || !files.length || !files[0]) return
  const file = files[0]
  if (caseStudyFile.value) {
    if (caseStudyFile.value.id) {
      deletedFileIds.value.push(caseStudyFile.value.id)
    }
    if (caseStudyFile.value.previewUrl && !caseStudyFile.value.isExisting) {
      URL.revokeObjectURL(caseStudyFile.value.previewUrl)
    }
  }
  caseStudyFile.value = {
    file,
    category: 'case_study',
    title: file.name,
    previewUrl: URL.createObjectURL(file),
    isExisting: false
  }
}

const removeCaseStudy = () => {
  if (!allowEdit['media-documents']) return
  if (caseStudyFile.value) {
    if (caseStudyFile.value.id) {
      deletedFileIds.value.push(caseStudyFile.value.id)
    }
    if (caseStudyFile.value.previewUrl && !caseStudyFile.value.isExisting) {
      URL.revokeObjectURL(caseStudyFile.value.previewUrl)
    }
  }
  caseStudyFile.value = null
}

const handleSupportingDocuments = (files: File[]) => {
  if (!allowEdit['media-documents']) return
  files.forEach((file) => {
    supportingDocuments.value.push({
      file,
      category: 'document',
      title: file.name,
      previewUrl: undefined,
      isExisting: false
    })
  })
}

const removeSupportingDocument = (index: number) => {
  if (!allowEdit['media-documents']) return
  const item = supportingDocuments.value[index]
  if (item) {
    if (item.id) {
      deletedFileIds.value.push(item.id)
    }
    supportingDocuments.value.splice(index, 1)
  }
}

onBeforeUnmount(() => {
  if (featuredCover.value?.previewUrl && !featuredCover.value.isExisting) {
    URL.revokeObjectURL(featuredCover.value.previewUrl)
  }
  galleryFiles.value.forEach((i) => {
    if (i.previewUrl && !i.isExisting) {
      URL.revokeObjectURL(i.previewUrl)
    }
  })
  if (caseStudyFile.value?.previewUrl && !caseStudyFile.value.isExisting) {
    URL.revokeObjectURL(caseStudyFile.value.previewUrl)
  }
})

// Submitting state & Handler Save Changes
const isSubmitting = ref(false)

const handleSave = async () => {
  if (!props.content?.id) return

  const isMediaEnabled = allowEdit['media-documents']
  const tasks = preparePayloads(allowEdit)

  if (Object.keys(tasks).length === 0 && !isMediaEnabled) {
    toast.add({
      title: 'No Section Enabled',
      description: 'Please enable editing on at least one section before saving.',
      color: 'warning'
    })
    return
  }

  isSubmitting.value = true
  submitProgressText.value = 'Saving changes...'
  try {
    const projectId = props.content.id

    if (Object.keys(tasks).length > 0) {
      await portfolioStore.updateProjectSectional(projectId, tasks)
    }

    if (isMediaEnabled) {
      submitProgressText.value = 'Updating media & files...'

      if (deletedFileIds.value.length > 0) {
        submitProgressText.value = 'Cleaning up removed files...'
        for (const fileId of deletedFileIds.value) {
          try {
            await projectApi.deleteProjectFile(projectId, fileId)
          } catch (delErr) {
            console.warn(`Failed to delete file ${fileId}`, delErr)
          }
        }
      }

      if (featuredCover.value && !featuredCover.value.isExisting && featuredCover.value.file) {
        submitProgressText.value = 'Uploading featured cover...'
        await projectApi.uploadProjectFile(
          projectId,
          featuredCover.value.file,
          'image',
          'Featured Cover',
          undefined,
          0
        )
      }

      const newGalleries = galleryFiles.value.filter((g) => !g.isExisting && g.file)
      if (newGalleries.length > 0) {
        submitProgressText.value = `Uploading gallery (${newGalleries.length} images)...`
        for (let i = 0; i < newGalleries.length; i++) {
          const item = newGalleries[i]
          if (item?.file) {
            await projectApi.uploadProjectFile(
              projectId,
              item.file,
              'image',
              item.title || item.file.name,
              undefined,
              i + 1
            )
          }
        }
      }

      if (caseStudyFile.value && !caseStudyFile.value.isExisting && caseStudyFile.value.file) {
        submitProgressText.value = 'Uploading case study...'
        await projectApi.uploadProjectFile(
          projectId,
          caseStudyFile.value.file,
          'case_study',
          caseStudyFile.value.title || caseStudyFile.value.file.name,
          undefined,
          0
        )
      }

      const newDocs = supportingDocuments.value.filter((d) => !d.isExisting && d.file)
      if (newDocs.length > 0) {
        submitProgressText.value = `Uploading documents (${newDocs.length} files)...`
        for (let i = 0; i < newDocs.length; i++) {
          const item = newDocs[i]
          if (item?.file) {
            await projectApi.uploadProjectFile(
              projectId,
              item.file,
              'document',
              item.title || item.file.name,
              undefined,
              i
            )
          }
        }
      }

      await portfolioStore.fetchProjects()
    }

    toast.add({
      title: 'Changes Saved',
      description: 'Portfolio project and media assets updated successfully.',
      color: 'success'
    })

    emit('save')
    emit('close')
  } catch (err: any) {
    toast.add({
      title: 'Failed to Save',
      description: err?.response?.data?.message || err?.message || 'Something went wrong.',
      color: 'error'
    })
  } finally {
    isSubmitting.value = false
    submitProgressText.value = ''
  }
}
</script>

<template>
  <div
    v-if="isOpen"
    class="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-3 sm:p-5 backdrop-blur-xs font-sans"
    @click.self="emit('close')"
  >
    <div
      class="relative w-full max-w-6xl rounded-2xl border border-slate-200/80 bg-[#f6f8fc] shadow-2xl flex flex-col max-h-[94vh] overflow-hidden"
    >
      <!-- Modal Header (Royal Blue Gradient) -->
      <div
        class="relative shrink-0 bg-gradient-to-r from-[#0e2269] via-[#13339e] to-[#1d4ed8] px-6 py-4 text-white"
      >
        <button
          type="button"
          class="absolute right-5 top-4 rounded-lg p-1.5 text-white/75 hover:bg-white/10 hover:text-white transition-colors cursor-pointer"
          @click="emit('close')"
        >
          <UIcon name="i-lucide-x" class="h-5 w-5" />
        </button>

        <p class="text-[10px] font-semibold uppercase tracking-widest text-blue-200">
          {{ content ? `EDIT PORTFOLIO · ${form.project_code || '-'}` : 'ADD PORTFOLIO' }}
        </p>
        <h2 class="mt-0.5 text-xl font-bold tracking-tight text-white">
          {{ content ? 'Edit Portfolio Content' : 'Add Portfolio Content' }}
        </h2>
        <p class="mt-0.5 text-xs text-blue-100/80">
          Configure project information, governance, metrics, and supporting assets.
        </p>

        <!-- Status Badges Row -->
        <div class="mt-3 flex flex-wrap items-center gap-2">
          <span
            class="inline-flex items-center gap-1 rounded-full border border-amber-400/50 bg-amber-400/15 px-2.5 py-0.5 text-[11px] font-medium text-amber-200"
          >
            <UIcon name="i-lucide-pencil" class="h-3 w-3" />
            <span>Edit Mode</span>
          </span>

          <span
            v-if="form.is_featured"
            class="inline-flex items-center gap-1 rounded-full bg-amber-400/90 px-2.5 py-0.5 text-[11px] font-semibold text-amber-950"
          >
            <UIcon name="i-lucide-star" class="h-3 w-3" />
            <span>Featured Project</span>
          </span>

          <span
            v-if="currentStatusLabel"
            class="inline-flex items-center rounded-full bg-sky-500/30 border border-sky-300/30 px-2.5 py-0.5 text-[11px] font-medium text-sky-100"
          >
            {{ currentStatusLabel }}
          </span>

          <span
            v-if="currentBusinessUnitLabel"
            class="inline-flex items-center rounded-full bg-violet-500/35 border border-violet-300/30 px-2.5 py-0.5 text-[11px] font-medium text-violet-100"
          >
            {{ currentBusinessUnitLabel }}
          </span>
        </div>
      </div>

      <!-- Quick-Jump Tab Navigation -->
      <div
        class="shrink-0 flex items-center gap-6 overflow-x-auto border-b border-slate-200 bg-white px-6"
      >
        <button
          v-for="tab in tabs"
          :key="tab.key"
          type="button"
          class="whitespace-nowrap py-2.5 text-xs font-semibold border-b-2 transition-colors cursor-pointer"
          :class="
            activeTab === tab.key
              ? 'border-blue-600 text-blue-600'
              : 'border-transparent text-slate-500 hover:text-slate-800'
          "
          @click="scrollToSection(tab)"
        >
          {{ tab.label }}
        </button>
      </div>

      <!-- Modal Body (Scrollable Container) -->
      <div ref="scrollContainerRef" class="overflow-y-auto px-5 py-4 space-y-3.5 scroll-smooth">
        <!-- Loading State -->
        <div
          v-if="portfolioStore.isDetailLoading"
          class="flex flex-col items-center justify-center py-24 gap-3 rounded-xl border border-slate-200 bg-white"
        >
          <UIcon name="i-lucide-loader-2" class="h-8 w-8 animate-spin text-blue-600" />
          <p class="text-xs font-medium text-slate-500">Loading project detail from database...</p>
        </div>

        <template v-else>
          <!-- 1. PROJECT INFORMATION -->
          <section
            id="section-project-information"
            class="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs"
          >
            <div
              class="flex flex-wrap items-start justify-between gap-2 pb-3 mb-3 border-b border-slate-100"
            >
              <div class="flex items-start gap-2.5">
                <div
                  class="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-blue-600"
                >
                  <UIcon name="i-lucide-briefcase" class="h-4 w-4" />
                </div>
                <div>
                  <h3 class="text-xs font-bold text-slate-900">Project Information</h3>
                  <p class="text-[11px] text-slate-500">
                    Basic information, identification, and business unit assignment.
                  </p>
                </div>
              </div>

              <label
                class="inline-flex items-center gap-2 text-xs font-medium cursor-pointer select-none text-slate-500 hover:text-slate-800"
              >
                <input
                  v-model="allowEdit['project-information']"
                  type="checkbox"
                  class="h-3.5 w-3.5 rounded border-slate-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
                />
                <span :class="{ 'font-semibold text-blue-600': allowEdit['project-information'] }">
                  {{
                    allowEdit['project-information']
                      ? 'Editing enabled'
                      : 'Enable editing for this section'
                  }}
                </span>
              </label>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
              <CmsFormField label="Project Code" required>
                <input
                  v-model="form.project_code"
                  type="text"
                  placeholder="e.g. PRJ-2026-001"
                  :disabled="!allowEdit['project-information']"
                  class="h-9 font-mono disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="Project Name" required>
                <input
                  v-model="form.project_name"
                  type="text"
                  placeholder="e.g. Digital Banking Transformation"
                  :disabled="!allowEdit['project-information']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="Opportunity / Service Type">
                <input
                  v-model="form.opportunity"
                  type="text"
                  placeholder="e.g. Core Banking Upgrade"
                  :disabled="!allowEdit['project-information']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <!-- Year Picker Popover -->
              <CmsFormField label="Year" required>
                <div class="relative w-full">
                  <button
                    type="button"
                    :disabled="!allowEdit['project-information']"
                    class="flex h-9 w-full items-center justify-between rounded-lg border border-slate-200 bg-white px-3 text-xs text-slate-800 shadow-xs hover:border-slate-300 focus:border-blue-500 focus:outline-none transition-colors disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed disabled:border-slate-200"
                    :class="{ 'cursor-pointer': allowEdit['project-information'] }"
                    @click="allowEdit['project-information'] && (isYearOpen = !isYearOpen)"
                  >
                    <span
                      :class="{
                        'text-slate-400 font-normal': !form.year,
                        'font-medium font-mono text-slate-900': form.year
                      }"
                    >
                      {{ form.year || 'Select Year' }}
                    </span>
                    <UIcon name="i-lucide-calendar" class="h-4 w-4 text-slate-400" />
                  </button>

                  <div v-if="isYearOpen" class="fixed inset-0 z-40" @click="isYearOpen = false" />

                  <div
                    v-if="isYearOpen"
                    class="absolute right-0 top-full mt-1.5 z-50 w-64 rounded-xl border border-slate-200 bg-white p-3 shadow-2xl font-sans"
                  >
                    <div
                      class="flex items-center justify-between mb-3 pb-2 border-b border-slate-100"
                    >
                      <span class="text-xs font-bold text-slate-700 font-mono">
                        {{ displayedYears[0] }} – {{ displayedYears[displayedYears.length - 1] }}
                      </span>
                      <div class="flex items-center gap-1">
                        <button
                          type="button"
                          class="p-1 rounded-md text-slate-500 hover:text-slate-900 hover:bg-slate-100 cursor-pointer transition-colors"
                          @click.stop="prevYears"
                        >
                          <UIcon name="i-lucide-chevron-left" class="h-4 w-4" />
                        </button>
                        <button
                          type="button"
                          class="p-1 rounded-md text-slate-500 hover:text-slate-900 hover:bg-slate-100 cursor-pointer transition-colors"
                          @click.stop="nextYears"
                        >
                          <UIcon name="i-lucide-chevron-right" class="h-4 w-4" />
                        </button>
                      </div>
                    </div>

                    <div class="grid grid-cols-3 gap-1.5">
                      <button
                        v-for="yr in displayedYears"
                        :key="yr"
                        type="button"
                        class="py-2 text-xs rounded-lg font-medium transition-all cursor-pointer font-mono text-center"
                        :class="
                          Number(form.year) === yr
                            ? 'bg-blue-600 text-white font-bold shadow-xs'
                            : yr === currentYear
                              ? 'border border-blue-200 text-blue-600 bg-blue-50/50 hover:bg-blue-100'
                              : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
                        "
                        @click="selectYear(yr)"
                      >
                        {{ yr }}
                      </button>
                    </div>
                  </div>
                </div>
              </CmsFormField>

              <CmsFormField label="Business Unit" required>
                <select
                  v-model="form.business_unit_id"
                  :disabled="!allowEdit['project-information']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                >
                  <option value="">Select Business Unit</option>
                  <option v-for="opt in businessUnitOptions" :key="opt.value" :value="opt.value">
                    {{ opt.label }}
                  </option>
                </select>
              </CmsFormField>

              <CmsFormField label="Project Status" required>
                <select
                  v-model="form.project_status_id"
                  :disabled="!allowEdit['project-information']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                >
                  <option value="">Select Project Status</option>
                  <option v-for="opt in projectStatusOptions" :key="opt.value" :value="opt.value">
                    {{ opt.label }}
                  </option>
                </select>
              </CmsFormField>

              <!-- Mark as Featured Project -->
              <div class="sm:col-span-2 flex items-end pb-1">
                <label
                  class="inline-flex items-start gap-2.5 text-xs font-medium cursor-pointer select-none text-slate-700"
                  :class="{ 'opacity-60 cursor-not-allowed': !allowEdit['project-information'] }"
                >
                  <input
                    v-model="form.is_featured"
                    type="checkbox"
                    :disabled="!allowEdit['project-information']"
                    class="mt-0.5 h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500 cursor-pointer disabled:cursor-not-allowed"
                  />
                  <span class="flex flex-col">
                    <span class="flex items-center gap-1.5 font-semibold text-slate-800">
                      <UIcon name="i-lucide-star" class="h-3.5 w-3.5 text-amber-500" />
                      <span>Mark as Featured Project</span>
                    </span>
                    <span class="text-[11px] text-slate-400 font-normal">
                      Displays highlighted on top showcases &amp; hero banners
                    </span>
                  </span>
                </label>
              </div>
            </div>
          </section>

          <!-- 2. CUSTOMER INFORMATION -->
          <section
            id="section-customer-information"
            class="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs"
          >
            <div
              class="flex flex-wrap items-start justify-between gap-2 pb-3 mb-3 border-b border-slate-100"
            >
              <div class="flex items-start gap-2.5">
                <div
                  class="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-blue-600"
                >
                  <UIcon name="i-lucide-building-2" class="h-4 w-4" />
                </div>
                <div>
                  <h3 class="text-xs font-bold text-slate-900">Customer Information</h3>
                  <p class="text-[11px] text-slate-500">
                    Client identity, classification, and organization size.
                  </p>
                </div>
              </div>

              <label
                class="inline-flex items-center gap-2 text-xs font-medium cursor-pointer select-none text-slate-500 hover:text-slate-800"
              >
                <input
                  v-model="allowEdit['customer-information']"
                  type="checkbox"
                  class="h-3.5 w-3.5 rounded border-slate-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
                />
                <span :class="{ 'font-semibold text-blue-600': allowEdit['customer-information'] }">
                  {{
                    allowEdit['customer-information']
                      ? 'Editing enabled'
                      : 'Enable editing for this section'
                  }}
                </span>
              </label>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
              <CmsFormField label="Customer Name" required>
                <input
                  v-model="form.customer.customer_name"
                  type="text"
                  placeholder="e.g. Bank Central Asia"
                  :disabled="!allowEdit['customer-information']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="Customer Location">
                <input
                  v-model="form.customer.customer_location"
                  type="text"
                  placeholder="e.g. Jakarta, Indonesia"
                  :disabled="!allowEdit['customer-information']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="Annual Revenue">
                <input
                  v-model="form.customer.annual_revenue"
                  type="text"
                  placeholder="e.g. 115T"
                  :disabled="!allowEdit['customer-information']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="Industry" required>
                <select
                  v-model="form.customer.industry_id"
                  :disabled="!allowEdit['customer-information']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                >
                  <option value="">Select Industry</option>
                  <option v-for="opt in industryOptions" :key="opt.value" :value="opt.value">
                    {{ opt.label }}
                  </option>
                </select>
              </CmsFormField>

              <CmsFormField label="Company Size">
                <select
                  v-model="form.customer.company_size_id"
                  :disabled="!allowEdit['customer-information']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                >
                  <option value="">Select Company Size</option>
                  <option v-for="opt in companySizeOptions" :key="opt.value" :value="opt.value">
                    {{ opt.label }}
                  </option>
                </select>
              </CmsFormField>

              <CmsFormField label="Customer Type">
                <select
                  v-model="form.customer.customer_type_id"
                  :disabled="!allowEdit['customer-information']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                >
                  <option value="">Select Customer Type</option>
                  <option v-for="opt in customerTypeOptions" :key="opt.value" :value="opt.value">
                    {{ opt.label }}
                  </option>
                </select>
              </CmsFormField>

              <CmsFormField label="Legal Structure">
                <select
                  v-model="form.customer.legal_structure_id"
                  :disabled="!allowEdit['customer-information']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                >
                  <option value="">Select Legal Structure</option>
                  <option v-for="opt in legalStructureOptions" :key="opt.value" :value="opt.value">
                    {{ opt.label }}
                  </option>
                </select>
              </CmsFormField>
            </div>
          </section>

          <!-- 3. CONTRACT & GOVERNANCE -->
          <section
            id="section-contract-governance"
            class="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs"
          >
            <div
              class="flex flex-wrap items-start justify-between gap-2 pb-3 mb-3 border-b border-slate-100"
            >
              <div class="flex items-start gap-2.5">
                <div
                  class="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-blue-600"
                >
                  <UIcon name="i-lucide-scroll-text" class="h-4 w-4" />
                </div>
                <div>
                  <h3 class="text-xs font-bold text-slate-900">Contract &amp; Governance</h3>
                  <p class="text-[11px] text-slate-500">
                    Contract metadata, period, and project management personnel.
                  </p>
                </div>
              </div>

              <label
                class="inline-flex items-center gap-2 text-xs font-medium cursor-pointer select-none text-slate-500 hover:text-slate-800"
              >
                <input
                  v-model="allowEdit['contract-governance']"
                  type="checkbox"
                  class="h-3.5 w-3.5 rounded border-slate-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
                />
                <span :class="{ 'font-semibold text-blue-600': allowEdit['contract-governance'] }">
                  {{
                    allowEdit['contract-governance']
                      ? 'Editing enabled'
                      : 'Enable editing for this section'
                  }}
                </span>
              </label>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
              <CmsFormField label="Contract Name">
                <input
                  v-model="form.contract_name"
                  type="text"
                  placeholder="Contract title"
                  :disabled="!allowEdit['contract-governance']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="Contract Number">
                <input
                  v-model="form.contract_number"
                  type="text"
                  placeholder="CTR/2026/001"
                  :disabled="!allowEdit['contract-governance']"
                  class="h-9 font-mono disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="Start Date" required>
                <input
                  v-model="form.start_date"
                  type="date"
                  :disabled="!allowEdit['contract-governance']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="End Date" required>
                <input
                  v-model="form.end_date"
                  type="date"
                  :disabled="!allowEdit['contract-governance']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="Project Manager">
                <input
                  v-model="form.project_manager"
                  type="text"
                  placeholder="Name of Project Manager"
                  :disabled="!allowEdit['contract-governance']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="Account Manager">
                <input
                  v-model="form.account_manager"
                  type="text"
                  placeholder="Name of Account Manager"
                  :disabled="!allowEdit['contract-governance']"
                  class="h-9 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>
            </div>
          </section>

          <!-- 4. FINANCIAL INFORMATION -->
          <section
            id="section-financial-information"
            class="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs"
          >
            <div
              class="flex flex-wrap items-start justify-between gap-2 pb-3 mb-3 border-b border-slate-100"
            >
              <div class="flex items-start gap-2.5">
                <div
                  class="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-blue-600"
                >
                  <UIcon name="i-lucide-wallet" class="h-4 w-4" />
                </div>
                <div>
                  <h3 class="text-xs font-bold text-slate-900">Financial Information</h3>
                  <p class="text-[11px] text-slate-500">
                    Budget, contract values, COGS, and estimated margins.
                  </p>
                </div>
              </div>

              <label
                class="inline-flex items-center gap-2 text-xs font-medium cursor-pointer select-none text-slate-500 hover:text-slate-800"
              >
                <input
                  v-model="allowEdit['financial-information']"
                  type="checkbox"
                  class="h-3.5 w-3.5 rounded border-slate-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
                />
                <span
                  :class="{ 'font-semibold text-blue-600': allowEdit['financial-information'] }"
                >
                  {{
                    allowEdit['financial-information']
                      ? 'Editing enabled'
                      : 'Enable editing for this section'
                  }}
                </span>
              </label>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
              <CmsFormField label="Value Before Tax (IDR)" required>
                <input
                  v-model.number="form.value_before_tax"
                  type="number"
                  placeholder="0"
                  :disabled="!allowEdit['financial-information']"
                  class="h-9 font-mono disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="Carry Over Value (IDR)">
                <input
                  v-model.number="form.carry_over_value"
                  type="number"
                  placeholder="0"
                  :disabled="!allowEdit['financial-information']"
                  class="h-9 font-mono disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="COGS (IDR)" required>
                <input
                  v-model.number="form.financial.cogs"
                  type="number"
                  placeholder="0"
                  :disabled="!allowEdit['financial-information']"
                  class="h-9 font-mono disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="Operational Cost (IDR)" required>
                <input
                  v-model.number="form.financial.operational_cost"
                  type="number"
                  placeholder="0"
                  :disabled="!allowEdit['financial-information']"
                  class="h-9 font-mono disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>
            </div>

            <div
              class="mt-3 rounded-lg border border-slate-100 bg-slate-50 px-3.5 py-2 flex items-center justify-between text-xs"
            >
              <span class="font-medium text-slate-600">Estimated Net Profit:</span>
              <span class="font-bold font-mono text-slate-900">
                Rp {{ (estimatedProfit || 0).toLocaleString('id-ID') }}
              </span>
            </div>
          </section>

          <!-- 5. PROJECT CONTENT & CASE STUDY -->
          <section
            id="section-project-content"
            class="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs"
          >
            <div
              class="flex flex-wrap items-start justify-between gap-2 pb-3 mb-3 border-b border-slate-100"
            >
              <div class="flex items-start gap-2.5">
                <div
                  class="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-blue-600"
                >
                  <UIcon name="i-lucide-file-text" class="h-4 w-4" />
                </div>
                <div>
                  <h3 class="text-xs font-bold text-slate-900">Project Content &amp; Case Study</h3>
                  <p class="text-[11px] text-slate-500">
                    Objectives, background narrative, challenges, and solutions.
                  </p>
                </div>
              </div>

              <label
                class="inline-flex items-center gap-2 text-xs font-medium cursor-pointer select-none text-slate-500 hover:text-slate-800"
              >
                <input
                  v-model="allowEdit['project-content']"
                  type="checkbox"
                  class="h-3.5 w-3.5 rounded border-slate-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
                />
                <span :class="{ 'font-semibold text-blue-600': allowEdit['project-content'] }">
                  {{
                    allowEdit['project-content']
                      ? 'Editing enabled'
                      : 'Enable editing for this section'
                  }}
                </span>
              </label>
            </div>

            <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
              <!-- Kolom Kiri -->
              <div class="space-y-3.5">
                <CmsFormField label="Project Objective" required>
                  <textarea
                    v-model="form.project_objective"
                    rows="2"
                    placeholder="Brief statement of project goals"
                    :disabled="!allowEdit['project-content']"
                    class="py-2 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                    :class="[cmsControlClass, cmsControlStateClass(false)]"
                  />
                </CmsFormField>

                <CmsFormField label="Project Description">
                  <div
                    :class="{
                      'pointer-events-none opacity-60 bg-slate-50/80 rounded-lg cursor-not-allowed':
                        !allowEdit['project-content']
                    }"
                  >
                    <CmsRichTextEditor v-model="form.project_description" />
                  </div>
                </CmsFormField>
              </div>

              <!-- Kolom Kanan -->
              <div class="space-y-3">
                <CmsFormField label="Background">
                  <textarea
                    v-model="form.project_background"
                    rows="2"
                    placeholder="Context leading to the project"
                    :disabled="!allowEdit['project-content']"
                    class="py-2 disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                    :class="[cmsControlClass, cmsControlStateClass(false)]"
                  />
                </CmsFormField>

                <!-- Challenges -->
                <CmsFormField label="Challenges">
                  <div class="space-y-1.5">
                    <div
                      v-for="(_, idx) in challengesList"
                      :key="idx"
                      class="flex items-center gap-2"
                    >
                      <input
                        v-model="challengesList[idx]"
                        type="text"
                        placeholder="e.g. High latency during peak transaction hours"
                        :disabled="!allowEdit['project-content']"
                        class="h-8 flex-1 text-xs rounded-lg border border-slate-200 bg-white px-2.5 focus:border-blue-500 focus:outline-none disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                      />
                      <button
                        v-if="idx === challengesList.length - 1"
                        type="button"
                        :disabled="!allowEdit['project-content']"
                        class="inline-flex h-8 shrink-0 items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 text-[11px] font-semibold text-slate-700 hover:bg-slate-50 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                        @click="addChallengeItem"
                      >
                        <UIcon name="i-lucide-plus" class="h-3 w-3" />
                        <span>Add Challenge</span>
                      </button>
                      <button
                        type="button"
                        :disabled="!allowEdit['project-content']"
                        class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-slate-400 hover:bg-rose-50 hover:text-rose-600 transition-colors cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                        @click="removeChallengeItem(idx)"
                      >
                        <UIcon name="i-lucide-trash-2" class="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </div>
                </CmsFormField>

                <!-- Solution -->
                <CmsFormField label="Solution">
                  <div class="space-y-1.5">
                    <div
                      v-for="(_, idx) in solutionsList"
                      :key="idx"
                      class="flex items-center gap-2"
                    >
                      <input
                        v-model="solutionsList[idx]"
                        type="text"
                        placeholder="e.g. Implemented event-driven microservices architecture"
                        :disabled="!allowEdit['project-content']"
                        class="h-8 flex-1 text-xs rounded-lg border border-slate-200 bg-white px-2.5 focus:border-blue-500 focus:outline-none disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                      />
                      <button
                        v-if="idx === solutionsList.length - 1"
                        type="button"
                        :disabled="!allowEdit['project-content']"
                        class="inline-flex h-8 shrink-0 items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 text-[11px] font-semibold text-slate-700 hover:bg-slate-50 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                        @click="addSolutionItem"
                      >
                        <UIcon name="i-lucide-plus" class="h-3 w-3" />
                        <span>Add Solution Point</span>
                      </button>
                      <button
                        type="button"
                        :disabled="!allowEdit['project-content']"
                        class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-slate-400 hover:bg-rose-50 hover:text-rose-600 transition-colors cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                        @click="removeSolutionItem(idx)"
                      >
                        <UIcon name="i-lucide-trash-2" class="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </div>
                </CmsFormField>

                <!-- Success Metrics -->
                <CmsFormField label="Success Metrics">
                  <div class="space-y-1.5">
                    <div
                      v-for="(metric, idx) in form.success_metrics"
                      :key="idx"
                      class="flex items-center gap-2"
                    >
                      <input
                        v-model="metric.success_metric_value"
                        type="text"
                        placeholder="e.g. 10%"
                        :disabled="!allowEdit['project-content']"
                        class="h-8 w-24 shrink-0 text-xs rounded-lg border border-slate-200 bg-white px-2.5 focus:border-blue-500 focus:outline-none disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                      />
                      <input
                        v-model="metric.success_metric_label"
                        type="text"
                        placeholder="Metric description"
                        :disabled="!allowEdit['project-content']"
                        class="h-8 flex-1 text-xs rounded-lg border border-slate-200 bg-white px-2.5 focus:border-blue-500 focus:outline-none disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                      />
                      <button
                        type="button"
                        :disabled="!allowEdit['project-content']"
                        class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-slate-400 hover:bg-rose-50 hover:text-rose-600 transition-colors cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                        @click="removeSuccessMetric(idx)"
                      >
                        <UIcon name="i-lucide-trash-2" class="h-3.5 w-3.5" />
                      </button>
                    </div>

                    <div class="flex items-center justify-between pt-0.5">
                      <p
                        v-if="!form.success_metrics.length"
                        class="text-[11px] text-slate-400 italic"
                      >
                        No success metrics added yet.
                      </p>
                      <span v-else />
                      <button
                        type="button"
                        :disabled="!allowEdit['project-content']"
                        class="inline-flex h-7 items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 text-[11px] font-semibold text-slate-700 hover:bg-slate-50 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                        @click="addSuccessMetric"
                      >
                        <UIcon name="i-lucide-plus" class="h-3 w-3" />
                        <span>Add Metric</span>
                      </button>
                    </div>
                  </div>
                </CmsFormField>
              </div>
            </div>
          </section>

          <!-- 6. PRODUCTS, TECHNOLOGIES & PARTNERS -->
          <section
            id="section-products-tech-partners"
            class="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs"
          >
            <div
              class="flex flex-wrap items-start justify-between gap-2 pb-3 mb-3 border-b border-slate-100"
            >
              <div class="flex items-start gap-2.5">
                <div
                  class="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-blue-600"
                >
                  <UIcon name="i-lucide-layers" class="h-4 w-4" />
                </div>
                <div>
                  <h3 class="text-xs font-bold text-slate-900">
                    Products, Technologies &amp; Partners
                  </h3>
                  <p class="text-[11px] text-slate-500">
                    Associate company products, technology stacks, and collaborating vendors.
                  </p>
                </div>
              </div>

              <label
                class="inline-flex items-center gap-2 text-xs font-medium cursor-pointer select-none text-slate-500 hover:text-slate-800"
              >
                <input
                  v-model="allowEdit['products-tech-partners']"
                  type="checkbox"
                  class="h-3.5 w-3.5 rounded border-slate-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
                />
                <span
                  :class="{ 'font-semibold text-blue-600': allowEdit['products-tech-partners'] }"
                >
                  {{
                    allowEdit['products-tech-partners']
                      ? 'Editing enabled'
                      : 'Enable editing for this section'
                  }}
                </span>
              </label>
            </div>

            <div class="space-y-3.5">
              <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
                <CmsFormField label="Associated Products">
                  <div class="flex flex-wrap gap-1.5">
                    <button
                      v-for="prod in productOptions"
                      :key="prod.value"
                      type="button"
                      :disabled="!allowEdit['products-tech-partners']"
                      class="rounded-md px-2.5 py-1 text-[11px] font-medium border cursor-pointer transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
                      :class="
                        form.product_ids.includes(prod.value)
                          ? 'border-blue-300 bg-blue-50 text-blue-700 font-semibold'
                          : 'border-slate-200 bg-white text-slate-600 hover:bg-slate-50'
                      "
                      @click="toggleProduct(prod.value)"
                    >
                      {{ prod.label }}
                    </button>
                  </div>
                </CmsFormField>

                <CmsFormField label="Tech Stacks">
                  <div class="flex flex-wrap gap-1.5">
                    <button
                      v-for="tech in techStackOptions"
                      :key="tech.value"
                      type="button"
                      :disabled="!allowEdit['products-tech-partners']"
                      class="rounded-md px-2.5 py-1 text-[11px] font-medium border cursor-pointer transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
                      :class="
                        form.tech_stack_ids.includes(tech.value)
                          ? 'border-blue-300 bg-blue-50 text-blue-700 font-semibold'
                          : 'border-slate-200 bg-white text-slate-600 hover:bg-slate-50'
                      "
                      @click="toggleTechStack(tech.value)"
                    >
                      {{ tech.label }}
                    </button>
                  </div>
                </CmsFormField>
              </div>

              <!-- INVOLVED PARTNERS (Role / Vendor di KIRI, Nama Partner di KANAN) -->
              <CmsFormField label="Involved Partners">
                <div class="space-y-2">
                  <div
                    v-for="(partner, idx) in form.partners"
                    :key="idx"
                    class="flex flex-wrap sm:flex-nowrap items-center gap-2"
                  >
                    <!-- Dropdown 1 (KIRI): Pilih Role (Principal / Vendor) -->
                    <select
                      v-model="partner.partner_role"
                      :disabled="!allowEdit['products-tech-partners']"
                      class="h-8 w-full sm:w-32 shrink-0 text-xs rounded-lg border border-slate-200 bg-white px-2.5 focus:border-blue-500 focus:outline-none disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                    >
                      <option
                        v-for="role in partnerRoleOptions"
                        :key="role.value"
                        :value="role.value"
                      >
                        {{ role.label }}
                      </option>
                    </select>

                    <!-- Dropdown 2 (KANAN): Pilih Nama Partner -->
                    <select
                      v-model="partner.partner_id"
                      :disabled="!allowEdit['products-tech-partners']"
                      class="h-8 flex-1 text-xs rounded-lg border border-slate-200 bg-white px-2.5 focus:border-blue-500 focus:outline-none disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                    >
                      <option value="">Select Partner</option>
                      <option v-for="p in partnerList" :key="p.value" :value="p.value">
                        {{ p.label }}
                      </option>
                    </select>

                    <input
                      v-model="partner.partner_contribution"
                      type="text"
                      placeholder="Contribution note..."
                      :disabled="!allowEdit['products-tech-partners']"
                      class="h-8 flex-1 text-xs rounded-lg border border-slate-200 bg-white px-2.5 focus:border-blue-500 focus:outline-none disabled:bg-slate-50 disabled:text-slate-500 disabled:cursor-not-allowed"
                    />

                    <button
                      type="button"
                      :disabled="!allowEdit['products-tech-partners']"
                      class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-slate-400 hover:bg-rose-50 hover:text-rose-600 transition-colors cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                      @click="removePartner(idx)"
                    >
                      <UIcon name="i-lucide-trash-2" class="h-3.5 w-3.5" />
                    </button>
                  </div>

                  <div class="flex items-center justify-between pt-0.5">
                    <p v-if="!form.partners.length" class="text-[11px] text-slate-400 italic">
                      No partners added yet.
                    </p>
                    <span v-else />
                    <button
                      type="button"
                      :disabled="!allowEdit['products-tech-partners']"
                      class="inline-flex h-7 items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 text-[11px] font-semibold text-slate-700 hover:bg-slate-50 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                      @click="addPartner"
                    >
                      <UIcon name="i-lucide-plus" class="h-3 w-3" />
                      <span>Add Partner</span>
                    </button>
                  </div>
                </div>
              </CmsFormField>
            </div>
          </section>

          <!-- 7. MEDIA & DOCUMENTS -->
          <section
            id="section-media-documents"
            class="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs"
          >
            <div
              class="flex flex-wrap items-start justify-between gap-2 pb-3 mb-3 border-b border-slate-100"
            >
              <div class="flex items-start gap-2.5">
                <div
                  class="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-blue-600"
                >
                  <UIcon name="i-lucide-image" class="h-4 w-4" />
                </div>
                <div>
                  <h3 class="text-xs font-bold text-slate-900">Media &amp; Documents</h3>
                  <p class="text-[11px] text-slate-500">
                    Visual assets, gallery, downloadable case studies, and documents.
                  </p>
                </div>
              </div>

              <label
                class="inline-flex items-center gap-2 text-xs font-medium cursor-pointer select-none text-slate-500 hover:text-slate-800"
              >
                <input
                  v-model="allowEdit['media-documents']"
                  type="checkbox"
                  class="h-3.5 w-3.5 rounded border-slate-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
                />
                <span :class="{ 'font-semibold text-blue-600': allowEdit['media-documents'] }">
                  {{
                    allowEdit['media-documents']
                      ? 'Editing enabled'
                      : 'Enable editing for this section'
                  }}
                </span>
              </label>
            </div>

            <div
              class="grid grid-cols-1 lg:grid-cols-2 gap-4"
              :class="{
                'opacity-60 select-none': !allowEdit['media-documents']
              }"
            >
              <!-- Kolom Kiri: Featured Cover & Case Study -->
              <div class="space-y-3.5">
                <!-- Featured Cover -->
                <CmsFormField
                  label="Featured Cover Image"
                  hint="Primary visual shown on cards & hero header"
                >
                  <input
                    ref="coverInputRef"
                    type="file"
                    accept="image/*"
                    class="hidden"
                    :disabled="!allowEdit['media-documents']"
                    @change="onCoverReplaceChange"
                  />

                  <div
                    :class="{
                      'pointer-events-none cursor-not-allowed': !allowEdit['media-documents']
                    }"
                  >
                    <div
                      v-if="featuredCover"
                      class="overflow-hidden rounded-xl border border-slate-200 bg-slate-50"
                    >
                      <div class="relative bg-slate-100">
                        <img
                          :src="featuredCover.previewUrl"
                          alt="Cover"
                          class="h-36 w-full object-cover"
                        />
                        <button
                          type="button"
                          :disabled="!allowEdit['media-documents']"
                          class="absolute top-2 right-2 rounded-md bg-slate-900/70 p-1 text-white hover:bg-rose-600 transition-colors cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                          @click="removeCoverImage"
                        >
                          <UIcon name="i-lucide-trash-2" class="h-3.5 w-3.5" />
                        </button>
                      </div>
                      <div
                        class="flex items-center justify-between gap-2 px-3 py-2 border-t border-slate-200 bg-white"
                      >
                        <span class="text-[11px] text-slate-600 truncate">
                          {{ featuredCover.title }}
                        </span>
                        <button
                          type="button"
                          :disabled="!allowEdit['media-documents']"
                          class="inline-flex shrink-0 items-center gap-1 rounded-md border border-slate-200 bg-white px-2 py-1 text-[11px] font-medium text-slate-700 hover:bg-slate-50 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                          @click="triggerCoverReplace"
                        >
                          <UIcon name="i-lucide-refresh-cw" class="h-3 w-3" />
                          <span>Change Image</span>
                        </button>
                      </div>
                    </div>
                    <CmsUploadArea
                      v-else
                      label="Upload Cover Image"
                      hint="PNG, JPG up to 10MB"
                      accept="image/*"
                      @files="handleCoverImage"
                    />
                  </div>
                </CmsFormField>

                <!-- Case Study PDF -->
                <CmsFormField label="Case Study (PDF)">
                  <input
                    ref="caseStudyInputRef"
                    type="file"
                    accept=".pdf,application/pdf"
                    class="hidden"
                    :disabled="!allowEdit['media-documents']"
                    @change="onCaseStudyReplaceChange"
                  />

                  <div
                    :class="{
                      'pointer-events-none cursor-not-allowed': !allowEdit['media-documents']
                    }"
                  >
                    <div
                      v-if="caseStudyFile"
                      class="flex items-center justify-between gap-2 p-2.5 rounded-xl bg-slate-50 border border-slate-200"
                    >
                      <div
                        class="flex items-center gap-2 text-xs font-medium text-slate-700 truncate"
                      >
                        <UIcon name="i-lucide-file-text" class="h-4 w-4 shrink-0 text-rose-500" />
                        <span class="truncate">{{ caseStudyFile.title }}</span>
                      </div>
                      <div class="flex items-center gap-1.5 shrink-0">
                        <button
                          type="button"
                          :disabled="!allowEdit['media-documents']"
                          class="text-slate-400 hover:text-rose-600 p-1 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                          @click="removeCaseStudy"
                        >
                          <UIcon name="i-lucide-x" class="h-3.5 w-3.5" />
                        </button>
                        <button
                          type="button"
                          :disabled="!allowEdit['media-documents']"
                          class="inline-flex items-center gap-1 rounded-md border border-slate-200 bg-white px-2 py-1 text-[11px] font-medium text-slate-700 hover:bg-slate-50 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                          @click="triggerCaseStudyReplace"
                        >
                          <UIcon name="i-lucide-refresh-cw" class="h-3 w-3" />
                          <span>Replace File</span>
                        </button>
                      </div>
                    </div>
                    <CmsUploadArea
                      v-else
                      label="Upload Case Study PDF"
                      hint="PDF up to 25MB"
                      accept=".pdf,application/pdf"
                      @files="handleCaseStudy"
                    />
                  </div>
                </CmsFormField>
              </div>

              <!-- Kolom Kanan: Gallery Images & Supporting Documents -->
              <div class="space-y-3.5">
                <!-- Gallery Images -->
                <CmsFormField label="Gallery Images" hint="Additional screenshots and media">
                  <div
                    class="space-y-2.5"
                    :class="{
                      'pointer-events-none cursor-not-allowed': !allowEdit['media-documents']
                    }"
                  >
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                      <div
                        v-for="(img, idx) in galleryFiles"
                        :key="idx"
                        class="relative overflow-hidden rounded-lg border border-slate-200 bg-slate-100 h-24"
                      >
                        <img
                          :src="img.previewUrl"
                          :alt="img.title"
                          class="h-full w-full object-cover"
                        />
                        <button
                          type="button"
                          :disabled="!allowEdit['media-documents']"
                          class="absolute top-1.5 right-1.5 rounded-full bg-white/90 p-0.5 text-slate-600 shadow-xs hover:bg-rose-600 hover:text-white transition-colors cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                          @click="removeGalleryImage(idx)"
                        >
                          <UIcon name="i-lucide-x" class="h-3.5 w-3.5" />
                        </button>
                      </div>

                      <CmsUploadArea
                        label="Add Gallery Images"
                        hint="PNG, JPG up to 10 MB"
                        accept="image/*"
                        multiple
                        @files="handleGalleryImages"
                      />
                    </div>
                  </div>
                </CmsFormField>

                <!-- Supporting Documents -->
                <CmsFormField label="Supporting Documents">
                  <div
                    class="space-y-2"
                    :class="{
                      'pointer-events-none cursor-not-allowed': !allowEdit['media-documents']
                    }"
                  >
                    <CmsUploadArea
                      label="Add Supporting Documents"
                      hint="PDF, DOCX, XLSX up to 25MB"
                      multiple
                      @files="handleSupportingDocuments"
                    />

                    <div v-if="supportingDocuments.length" class="space-y-1.5">
                      <div
                        v-for="(doc, idx) in supportingDocuments"
                        :key="idx"
                        class="flex items-center justify-between gap-2 px-3 py-2 rounded-lg bg-slate-50 border border-slate-200 text-xs"
                      >
                        <div class="flex items-center gap-2 text-slate-700 truncate">
                          <UIcon
                            name="i-lucide-paperclip"
                            class="h-3.5 w-3.5 shrink-0 text-slate-400"
                          />
                          <span class="truncate">{{ doc.title }}</span>
                        </div>
                        <button
                          type="button"
                          :disabled="!allowEdit['media-documents']"
                          class="text-slate-400 hover:text-rose-600 shrink-0 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                          @click="removeSupportingDocument(idx)"
                        >
                          <UIcon name="i-lucide-x" class="h-3.5 w-3.5" />
                        </button>
                      </div>
                    </div>
                  </div>
                </CmsFormField>
              </div>
            </div>
          </section>
        </template>
      </div>

      <!-- Modal Footer -->
      <div
        class="flex items-center justify-end gap-2.5 border-t border-slate-200 bg-white px-6 py-3.5 shrink-0"
      >
        <button
          type="button"
          class="rounded-lg border border-slate-200 bg-white px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 cursor-pointer"
          @click="emit('close')"
        >
          Batal
        </button>
        <button
          type="button"
          :disabled="isSubmitting || portfolioStore.isDetailLoading"
          class="rounded-lg bg-blue-600 px-5 py-2 text-xs font-semibold text-white shadow-xs hover:bg-blue-700 cursor-pointer disabled:opacity-50"
          @click="handleSave"
        >
          {{ isSubmitting ? submitProgressText || 'Menyimpan...' : 'Simpan Perubahan' }}
        </button>
      </div>
    </div>
  </div>
</template>
