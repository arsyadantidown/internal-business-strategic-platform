import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useCmsPartnershipStore } from '../stores/cms-partnership.store'
import { useProductStore } from '~/modules/product/stores/product.store'
import { usePortfolioStore } from '~/modules/portofolio/stores/portofolio.store'
import { useCustomerStore } from '~/modules/customer/stores/customer.store'

import type {
  PartnershipCreatePayload,
  PartnershipDocumentPayload
} from '../types/cms-partnership.types'

import type {
  CmsContentSaveAction,
  CmsFilterOption,
  CmsFormErrors,
  CmsPartnershipCategory,
  CmsPartnershipFormValues,
  CmsPartnerType
} from '../types/cms.types'
import { cmsCurrentActor } from '../data/cms.data'
import {
  cmsPartnershipTypeMap,
  getPrimaryContactLabel,
  getRegisterStatusOptions,
  getSecondaryContactLabel,
  isPrimaryContactRequired as computePrimaryContactRequired,
  showBusinessDescription,
  showCoreSolutionCategory,
  showInitiativesSection,
  showPartnerLabel,
  showProductDescription,
  showSecondaryCompanyName,
  showSecondaryContact
} from '../data/partnership.data'
import { partnershipLookupApi } from '../api/partnershipLookup.api'
import { useCmsContent } from '../components/cms-list/useCmsContent'

export interface CmsPartnershipContact {
  name: string
  salutation: string
  position: string
  companyName: string
  phone: string
  email: string
}

export interface CmsPartnershipInitiative {
  projectName: string
  productIds: string[]
  endUserId: string
  contractLead: string
}

export interface CmsPartnershipAddForm {
  partnerCategory: string
  partnerType: string
  companyBrand: string
  companyLegalName: string
  businessDescription: string
  productDescription: string
  coreSolutionCategory: string
  partnerLabel: string
  city: string
  country: string
  website: string
  registerStatus: string
  autoRenewal: boolean
  startDate: string
  endDate: string
  newRenewal: string
  exclusivityStatus: string
  nda: string
  ndaLink: string
  pks: string
  pksLink: string
  primaryContact: CmsPartnershipContact
  secondaryContact: CmsPartnershipContact
  folderLink: string
  notes: string
  initiative: CmsPartnershipInitiative
  author: string
  visibility: string
}

const emptyContact = (): CmsPartnershipContact => ({
  name: '',
  salutation: '',
  position: '',
  companyName: '',
  phone: '',
  email: ''
})

const emptyInitiative = (): CmsPartnershipInitiative => ({
  projectName: '',
  productIds: [],
  endUserId: '',
  contractLead: ''
})

const emptyForm = (): CmsPartnershipAddForm => ({
  partnerCategory: '',
  partnerType: '',
  companyBrand: '',
  companyLegalName: '',
  businessDescription: '',
  productDescription: '',
  coreSolutionCategory: '',
  partnerLabel: '',
  city: '',
  country: '',
  website: '',
  registerStatus: '',
  autoRenewal: false,
  startDate: '',
  endDate: '',
  newRenewal: '',
  exclusivityStatus: '',
  nda: '',
  ndaLink: '',
  pks: '',
  pksLink: '',
  primaryContact: emptyContact(),
  secondaryContact: emptyContact(),
  folderLink: '',
  notes: '',
  initiative: emptyInitiative(),
  author: cmsCurrentActor,
  visibility: 'Internal'
})

const saveActionPast: Record<CmsContentSaveAction, string> = {
  draft: 'saved as a draft',
  schedule: 'scheduled for publication',
  publish: 'published'
}

const sanitizePhoneInput = (value: string) => value.replace(/[^\d\s+-]/g, '')

export function useCmsPartnershipAdd() {
  const toast = useToast()
  const { createContent, resetFilters, setPage } = useCmsContent('partnership')

  const form = reactive<CmsPartnershipAddForm>(emptyForm())
  const errors = ref<CmsFormErrors>({})
  const customerOptions = ref<CmsFilterOption[]>([])

  const isLoadingOptions = ref(false)
  const ndaFile = ref<File | null>(null)
  const pksFile = ref<File | null>(null)
  const partnershipStore = useCmsPartnershipStore()

  const MAX_AGREEMENT_FILE_SIZE_BYTES = 10 * 1024 * 1024 // 10 MB

  const setAgreementFile = (type: 'nda' | 'pks', file: File | null) => {
    if (file && file.size > MAX_AGREEMENT_FILE_SIZE_BYTES) {
      toast.add({
        title: 'File terlalu besar',
        description: `Ukuran file ${type.toUpperCase()} maksimal 10 MB.`,
        color: 'warning'
      })
      return
    }

    if (type === 'nda') {
      ndaFile.value = file
    } else {
      pksFile.value = file
    }
  }

  const clearAgreementFile = (type: 'nda' | 'pks') => {
    setAgreementFile(type, null)
  }
  const productStore = useProductStore()
  const portofolioStore = usePortfolioStore()
  const customerStore = useCustomerStore()
  const projectPage = ref(1)

  const endUserOptions = computed(() => customerStore.customerNameOptions)

  const isLoadingCustomers = computed(() => customerStore.isLoadingNames)

  watch(
    () => form.initiative.projectName,
    (newProjectId) => {
      if (!newProjectId) return
      const selectedProject = portofolioStore.projects.find((p) => p.id === newProjectId)
      if (selectedProject?.client) {
        const matched = customerStore.customerNameOptions.find(
          (opt) => opt.label.toLowerCase() === selectedProject.client.toLowerCase()
        )
        form.initiative.endUserId = matched ? matched.value : ''
      }
    }
  )

  const loadProjectOptions = async (page = 1) => {
    projectPage.value = page
    await portofolioStore.fetchProjects({ page, page_size: 10 })
  }

  const projectOptions = computed(() =>
    portofolioStore.projects.map((p) => ({
      label: p.title,
      value: p.id
    }))
  )

  const projectTotalPages = computed(() => portofolioStore.totalPages || 1)
  const isLoadingProjects = computed(() => portofolioStore.isLoading)

  onMounted(async () => {
    if (partnershipStore.categories.length === 0) {
      partnershipStore.fetchCategories()
    }
    if (productStore.allItems.length === 0) {
      await productStore.fetchProducts()
    }
    if (customerStore.customerNameOptions.length === 0) {
      await customerStore.fetchCustomerNameOptions()
    }
    await loadProjectOptions(1)
  })

  const productOptions = computed(() =>
    productStore.allItems.map((item) => ({
      label: item.productName,
      value: item.id
    }))
  )
  // Opsi dropdown Partner Category
  const partnerCategoryOptions = computed(() =>
    partnershipStore.categories.map((cat) => ({
      label: cat.name,
      value: cat.name
    }))
  )

  // Opsi dropdown Partner Type (terfilter berdasarkan category yang dipilih)
  const partnerTypeOptions = computed(() => {
    const selectedCat = partnershipStore.categories.find((cat) => cat.name === form.partnerCategory)
    return (selectedCat?.partner_types || []).map((type) => ({
      label: type.name,
      value: type.name
    }))
  })

  // UUID partner_type_id yang siap dikirim ke POST /api/v1/partnerships
  const selectedPartnerTypeId = computed(() => {
    const selectedCat = partnershipStore.categories.find((cat) => cat.name === form.partnerCategory)
    const matchedType = selectedCat?.partner_types.find((type) => type.name === form.partnerType)
    return matchedType?.id ?? ''
  })

  const availablePartnerTypeOptions = computed<CmsFilterOption[]>(() => {
    const types = cmsPartnershipTypeMap[form.partnerCategory] ?? []
    return types.map((value) => ({ label: value, value }))
  })

  const registerStatusOptions = computed<CmsFilterOption[]>(() =>
    getRegisterStatusOptions(form.partnerType)
  )

  const showBusinessDescriptionField = computed(() => showBusinessDescription(form.partnerType))
  const showProductDescriptionField = computed(() => showProductDescription(form.partnerType))
  const showCoreSolutionCategoryField = computed(() => showCoreSolutionCategory(form.partnerType))
  const showPartnerLabelField = computed(() => showPartnerLabel(form.partnerType))
  const showSecondaryContactField = computed(() => showSecondaryContact(form.partnerType))
  const showSecondaryCompanyNameField = computed(() => showSecondaryCompanyName(form.partnerType))
  const showInitiatives = computed(() => showInitiativesSection(form.partnerType))

  const primaryContactLabel = computed(() => getPrimaryContactLabel(form.partnerType))
  const secondaryContactLabel = computed(() => getSecondaryContactLabel(form.partnerType))
  const isPrimaryContactRequired = computed(() =>
    computePrimaryContactRequired(form.partnerType, form.registerStatus)
  )

  const isContractPeriodDisabled = computed(() => form.autoRenewal)

  const documentationStatus = computed(() => {
    const missing: string[] = []
    if (!form.autoRenewal && (!form.startDate || !form.endDate)) {
      missing.push('Contract period (Start/End Date)')
    }
    if (form.nda === 'No' && form.pks === 'No') {
      missing.push('NDA or PKS agreement')
    }
    if (form.nda === 'Yes' && !form.ndaLink.trim()) {
      missing.push('NDA link')
    }
    if (form.pks === 'Yes' && !form.pksLink.trim()) {
      missing.push('PKS link')
    }
    if (!form.folderLink.trim()) {
      missing.push('Folder Link')
    }
    return { complete: missing.length === 0, missing }
  })

  const clearError = (field: string) => {
    if (!errors.value[field]) return
    errors.value = { ...errors.value, [field]: undefined }
  }

  const clearErrors = (fields: string[]) => {
    const current = errors.value
    if (!fields.some((field) => current[field])) return
    const next = { ...current }
    fields.forEach((field) => {
      if (next[field]) next[field] = undefined
    })
    errors.value = next
  }

  const resetInitiative = () => {
    form.initiative.projectName = ''
    form.initiative.productIds = []
    form.initiative.endUserId = ''
    form.initiative.contractLead = ''
    clearErrors(['projectName', 'productIds', 'endUserId', 'contractLead'])
  }

  const resetSecondaryContact = () => {
    Object.assign(form.secondaryContact, emptyContact())
  }

  // Clears fields that are hidden by the current partner type so stale values
  // never leak into form state (and hidden fields are never validated).
  const pruneTypeSpecificFields = () => {
    if (!showBusinessDescriptionField.value) form.businessDescription = ''
    if (!showProductDescriptionField.value) form.productDescription = ''
    if (!showCoreSolutionCategoryField.value) {
      form.coreSolutionCategory = ''
      clearErrors(['coreSolutionCategory'])
    }
    if (!showPartnerLabelField.value) {
      form.partnerLabel = ''
      clearErrors(['partnerLabel'])
    }
    if (!showSecondaryContactField.value) {
      resetSecondaryContact()
    } else if (!showSecondaryCompanyNameField.value) {
      form.secondaryContact.companyName = ''
    }
    if (!showInitiatives.value) resetInitiative()

    // "Partner With Distributor" is exclusive to Technology Partner.
    if (
      form.registerStatus === 'Partner With Distributor' &&
      !showSecondaryCompanyNameField.value
    ) {
      form.registerStatus = ''
      clearError('registerStatus')
    }
  }

  const handlePartnerCategoryChange = () => {
    form.partnerType = ''
    clearErrors(['partnerType'])
    pruneTypeSpecificFields()
  }

  const handlePartnerTypeChange = () => {
    clearError('partnerType')
    pruneTypeSpecificFields()
  }

  const handleRegisterStatusChange = () => {
    clearError('registerStatus')
  }

  const handleAutoRenewalChange = () => {
    if (!form.autoRenewal) return
    form.startDate = ''
    form.endDate = ''
    clearErrors(['startDate', 'endDate'])
  }

  const applyDuration = (years: number) => {
    if (form.autoRenewal) return
    const base = form.startDate || new Date().toISOString().slice(0, 10)
    const [year, month, day] = base.split('-').map(Number)
    if (!year || !month || !day) return
    const target = new Date(Date.UTC(year + years, month - 1, day))
    form.endDate = target.toISOString().slice(0, 10)
    clearError('endDate')
  }

  const handlePhoneInput = (event: Event, target: CmsPartnershipContact) => {
    const input = event.target as HTMLInputElement
    const cleaned = sanitizePhoneInput(input.value)
    input.value = cleaned
    target.phone = cleaned
  }

  watch(
    () => form.nda,
    (value) => {
      if (value === 'Yes') return
      form.ndaLink = ''
      ndaFile.value = null
      clearErrors(['ndaLink'])
    }
  )

  watch(
    () => form.pks,
    (value) => {
      if (value === 'Yes') return
      form.pksLink = ''
      pksFile.value = null
      clearErrors(['pksLink'])
    }
  )

  const resetForm = () => {
    Object.assign(form, emptyForm())
    ndaFile.value = null
    pksFile.value = null
    errors.value = {}
  }

  const validate = () => {
    const next: CmsFormErrors = {}

    if (!form.partnerCategory) {
      next.partnerCategory = 'Please select a partner category.'
    }
    if (!form.partnerType) {
      next.partnerType = 'Please select a partner type.'
    }
    if (!form.companyBrand.trim()) {
      next.companyBrand = 'Company brand is required.'
    }
    if (!form.companyLegalName.trim()) {
      next.companyLegalName = 'Company legal name is required.'
    }
    if (!form.autoRenewal && form.startDate && form.endDate && form.endDate < form.startDate) {
      next.endDate = 'End Date cannot be before Start Date.'
    }
    if (isPrimaryContactRequired.value) {
      if (!form.primaryContact.name.trim()) {
        next.primaryName = 'Name is required.'
      }
      if (!form.primaryContact.phone.trim()) {
        next.primaryPhone = 'Phone number is required.'
      }
      if (!form.primaryContact.email.trim()) {
        next.primaryEmail = 'Email is required.'
      } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.primaryContact.email.trim())) {
        next.primaryEmail = 'Enter a valid email address.'
      }
    }

    errors.value = next
    return Object.keys(next).length === 0
  }

  // The submit service still expects the original payload shape, so the new
  // form state is mapped into it here without touching the service itself.
  const buildLegacyPayload = (action: CmsContentSaveAction): CmsPartnershipFormValues => ({
    title: form.companyBrand.trim() || form.companyLegalName.trim(),
    summary:
      form.businessDescription.trim() ||
      form.productDescription.trim() ||
      form.coreSolutionCategory.trim(),
    status: action === 'publish' ? 'Published' : action === 'schedule' ? 'Scheduled' : 'Draft',
    author: form.author || cmsCurrentActor,
    featured: false,
    publishedAt: action === 'publish' ? new Date().toISOString() : '',
    scheduledAt: '',
    category: (form.partnerCategory || 'Technology Partner') as CmsPartnershipCategory,
    partnerType: (form.partnerType || 'Strategic Partner') as CmsPartnerType,
    industry: '',
    location: [form.city, form.country].filter(Boolean).join(', '),
    website: form.website,
    expertise: [],
    solutions: [],
    overview: form.businessDescription || form.productDescription || form.coreSolutionCategory,
    collaborationScope: '',
    benefits: [],
    logo: '',
    relatedPortfolio: [],
    visibility: 'Internal'
  })

  const buildCreatePayload = (): PartnershipCreatePayload => {
    const documents: PartnershipDocumentPayload[] = []
    if (form.nda === 'Yes') {
      documents.push({
        document_type: 'NDA',
        file_url: form.ndaLink?.trim() || null,
        notes: null
      })
    }
    if (form.pks === 'Yes') {
      documents.push({
        document_type: 'PKS',
        file_url: form.pksLink?.trim() || null,
        notes: null
      })
    }

    const contract_periods =
      !form.autoRenewal && form.startDate && form.endDate
        ? [
            {
              start_date: form.startDate,
              end_date: form.endDate,
              contract_type: (form.newRenewal || 'NEW') as 'NEW' | 'RENEWAL',
              exclusivity_status: (form.exclusivityStatus || 'NON_EXCLUSIVE') as
                | 'NON_EXCLUSIVE'
                | 'PROJECT_BASED_EXCLUSIVITY'
                | 'EXCLUSIVE'
            }
          ]
        : []

    const initiatives =
      showInitiatives.value && form.initiative.projectName && form.initiative.endUserId
        ? [
            {
              project_id: form.initiative.projectName,
              product_id: form.initiative.productIds[0] || null,
              end_user_id: form.initiative.endUserId,
              contract_lead: (form.initiative.contractLead || 'PARTNER') as 'PARTNER' | 'BANGUNINDO'
            }
          ]
        : []

    return {
      partner_type_id: selectedPartnerTypeId.value,
      company_brand: form.companyBrand.trim(),
      company_legal_name: form.companyLegalName.trim(),
      city: form.city.trim() || null,
      country: form.country.trim() || null,
      website: form.website.trim() || null,
      resources: {
        folder_link: form.folderLink.trim() || null,
        notes: form.notes?.trim() || null
      },
      register_status: form.registerStatus,
      business_description: showBusinessDescriptionField.value
        ? form.businessDescription.trim() || null
        : null,
      core_solution_category: showCoreSolutionCategoryField.value
        ? form.coreSolutionCategory.trim() || null
        : null,
      partner_label: showPartnerLabelField.value ? form.partnerLabel.trim() || null : null,
      product: showProductDescriptionField.value ? form.productDescription.trim() || null : null,
      primary_contact: {
        name: form.primaryContact.name.trim() || '-',
        honorific: form.primaryContact.salutation.trim() || null,
        position: form.primaryContact.position.trim() || null,
        phone_number: form.primaryContact.phone.trim() || null,
        email: form.primaryContact.email.trim() || null
      },
      secondary_contact:
        showSecondaryContactField.value && form.secondaryContact.name.trim()
          ? {
              name: form.secondaryContact.name.trim(),
              honorific: form.secondaryContact.salutation.trim() || null,
              position: form.secondaryContact.position.trim() || null,
              phone_number: form.secondaryContact.phone.trim() || null,
              email: form.secondaryContact.email.trim() || null
            }
          : null,
      contract_periods,

      documents,
      initiatives
    }
  }

  const isSubmitting = computed(() => partnershipStore.isCreating)

  const uploadCreatedDocuments = async (
    partnershipId: string,
    createdDocuments: Array<{ id: string; document_type: string }>
  ) => {
    const tasks: Array<{ type: 'NDA' | 'PKS'; promise: Promise<unknown> }> = []

    if (form.nda === 'Yes' && ndaFile.value) {
      const ndaDoc = createdDocuments.find((doc) => doc.document_type === 'NDA')
      if (ndaDoc?.id) {
        tasks.push({
          type: 'NDA',
          promise: partnershipStore.uploadDocumentFile(partnershipId, ndaDoc.id, ndaFile.value)
        })
      }
    }

    if (form.pks === 'Yes' && pksFile.value) {
      const pksDoc = createdDocuments.find((doc) => doc.document_type === 'PKS')
      if (pksDoc?.id) {
        tasks.push({
          type: 'PKS',
          promise: partnershipStore.uploadDocumentFile(partnershipId, pksDoc.id, pksFile.value)
        })
      }
    }

    if (tasks.length === 0) return []

    const results = await Promise.allSettled(tasks.map((task) => task.promise))
    return tasks
      .filter((_, index) => results[index]?.status === 'rejected')
      .map((task) => task.type)
  }

  const submitPartnership = async (_action: CmsContentSaveAction) => {
    if (!validate()) return false

    if (!selectedPartnerTypeId.value) {
      toast.add({
        title: 'Validasi gagal',
        description: 'Partner Type tidak valid atau belum dipilih.',
        color: 'warning'
      })
      return false
    }

    try {
      const payload = buildCreatePayload()
      const res = await partnershipStore.createPartnership(payload)

      const partnershipId = res?.data?.id
      const createdDocs = res?.data?.documents ?? []

      const failedUploads = partnershipId
        ? await uploadCreatedDocuments(partnershipId, createdDocs)
        : []

      if (failedUploads.length > 0) {
        toast.add({
          title: 'Partnership dibuat, sebagian file gagal diunggah',
          description: `Data partnership tersimpan, namun file ${failedUploads.join(' & ')} gagal diunggah. Anda dapat mengunggah ulang lewat menu Edit.`,
          color: 'warning'
        })
      } else {
        toast.add({
          title: 'Berhasil',
          description: res?.message || 'Partnership berhasil dibuat.',
          color: 'success'
        })
      }

      return true
    } catch (err: any) {
      const detail =
        err?.response?.data?.detail ||
        err?.response?.data?.message ||
        err?.message ||
        'Gagal membuat partnership.'
      toast.add({
        title: 'Gagal menyimpan partnership',
        description: typeof detail === 'string' ? detail : JSON.stringify(detail),
        color: 'error'
      })
      return false
    }
  }

  return {
    form,
    errors,

    customerOptions,

    ndaFile,
    pksFile,
    setAgreementFile,
    clearAgreementFile,
    availablePartnerTypeOptions,
    registerStatusOptions,
    showBusinessDescriptionField,
    showProductDescriptionField,
    showCoreSolutionCategoryField,
    showPartnerLabelField,
    showSecondaryContactField,
    showSecondaryCompanyNameField,
    showInitiatives,
    primaryContactLabel,
    secondaryContactLabel,
    isPrimaryContactRequired,
    isContractPeriodDisabled,
    documentationStatus,
    clearError,
    handlePartnerCategoryChange,
    handlePartnerTypeChange,
    handleRegisterStatusChange,
    handleAutoRenewalChange,
    applyDuration,
    handlePhoneInput,

    validate,
    submitPartnership,
    partnerCategoryOptions,
    partnerTypeOptions,
    selectedPartnerTypeId,
    isLoadingCategories: computed(() => partnershipStore.isLoadingCategories),
    productOptions,
    isLoadingOptions: computed(() => productStore.isLoading),
    projectOptions,
    projectPage,
    projectTotalPages,
    isLoadingProjects,
    loadProjectOptions,
    endUserOptions,
    isLoadingCustomers,
    isSubmitting
  }
}
