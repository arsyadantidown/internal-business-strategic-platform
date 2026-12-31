<script setup lang="ts">
import { useToast } from '#imports'
import { computed, reactive, ref, watch, onMounted } from 'vue'
import { useProductStore } from '~/modules/product/stores/product.store'
import { usePortfolioStore } from '~/modules/portofolio/stores/portofolio.store'
import { useCustomerStore } from '~/modules/customer/stores/customer.store'
import CmsProductPicker from './CmsProductPicker.vue'
import type {
  PartnershipContactPayload,
  PartnershipContractPeriodPayload,
  PartnershipDetailData,
  PartnershipDocumentPayload,
  PartnershipInitiativePayload,
  PartnershipUpdatePayload
} from '../../types/cms-partnership.types'
import { useCmsPartnershipStore } from '../../stores/cms-partnership.store'
import {
  cmsContractLeadOptions,
  cmsExclusivityStatusOptions,
  cmsNewRenewalOptions,
  cmsRegisterStatusOptions,
  getPrimaryContactLabel,
  getSecondaryContactLabel,
  showBusinessDescription,
  showCoreSolutionCategory,
  showInitiativesSection,
  showPartnerLabel,
  showProductDescription,
  showSecondaryCompanyName,
  showSecondaryContact
} from '../../data/partnership.data'

type EditTab = 'overview' | 'contract' | 'initiatives' | 'contacts'

interface Props {
  open: boolean
  detail: PartnershipDetailData | null
  isSubmitting?: boolean
}

const props = defineProps<Props>()

const partnershipStore = useCmsPartnershipStore()
const productStore = useProductStore()
const portofolioStore = usePortfolioStore()
const customerStore = useCustomerStore()

const projectPage = ref(1)
const projectTotalPages = computed(() => portofolioStore.totalPages || 1)
const isLoadingProjects = computed(() => portofolioStore.isLoading)
const isLoadingProducts = computed(() => productStore.isLoading)
const isLoadingCustomers = computed(() => customerStore.isLoadingNames)

const projectOptions = computed(() =>
  portofolioStore.projects.map((p) => ({
    label: p.title,
    value: p.id
  }))
)

const productOptions = computed(() =>
  productStore.allItems.map((item) => ({
    label: item.productName,
    value: item.id
  }))
)

const endUserOptions = computed(() => customerStore.customerNameOptions)

const loadProjectOptions = async (page = 1) => {
  projectPage.value = page
  await portofolioStore.fetchProjects({ page, page_size: 10 })
}

// Auto-isi End User ketika Project diubah (sama seperti CmsPartnershipAddView)
const handleInitiativeProjectChange = (init: { project_id: string; end_user_id: string }) => {
  const selectedProject = portofolioStore.projects.find((p) => p.id === init.project_id)
  if (!selectedProject?.client) return
  const matched = customerStore.customerNameOptions.find(
    (opt) => opt.label.toLowerCase() === selectedProject.client.toLowerCase()
  )
  init.end_user_id = matched ? matched.value : ''
}

const addInitiative = () => {
  form.initiatives.push({
    id: `new-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
    project_id: '',
    product_ids: [],
    end_user_id: '',
    contract_lead: 'PARTNER'
  })
}

const removeInitiative = (index: number) => {
  form.initiatives.splice(index, 1)
}

onMounted(async () => {
  if (productStore.allItems.length === 0) {
    await productStore.fetchProducts()
  }
  if (customerStore.customerNameOptions.length === 0) {
    await customerStore.fetchCustomerNameOptions()
  }
  await loadProjectOptions(1)
})

const deletedDocumentIds = ref<string[]>([])

const currentDocuments = computed(() => {
  if (partnershipStore.partnershipDetail?.id === props.detail?.id) {
    return partnershipStore.partnershipDetail.contract.documents
  }
  return props.detail?.contract.documents ?? []
})

const apiDocuments = computed(() =>
  currentDocuments.value.filter(
    (doc) => Boolean(doc.file_name || doc.file_url) && !deletedDocumentIds.value.includes(doc.id)
  )
)
const isDeletingDocument = (documentId: string) =>
  partnershipStore.deletingDocumentIds.includes(documentId)

const toast = useToast()

const handleDeleteDocumentFile = async (documentId: string) => {
  if (!props.detail) return
  validationError.value = null
  try {
    await partnershipStore.deleteDocumentFile(props.detail.id, documentId)
    if (!deletedDocumentIds.value.includes(documentId)) {
      deletedDocumentIds.value = [...deletedDocumentIds.value, documentId]
    }
    toast.add({
      title: 'Berhasil',
      description: 'Dokumen berhasil dihapus.',
      color: 'success'
    })
  } catch (error) {
    const message = error instanceof Error ? error.message : 'Gagal menghapus file dokumen.'
    validationError.value = message
    toast.add({
      title: 'Gagal menghapus dokumen',
      description: message,
      color: 'error'
    })
  }
}

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'submit', payload: { id: string; data: PartnershipUpdatePayload }): void
}>()

const activeTab = ref<EditTab>('overview')
const validationError = ref<string | null>(null)

const form = reactive({
  // Basic Info
  company_brand: '',
  company_legal_name: '',
  city: '',
  country: '',
  website: '',
  folder_link: '',
  resources_notes: '',
  register_status: 'On Progress',
  business_description: '',
  core_solution_category: '',
  partner_label: '',
  product: '',

  // Contract Period (UI ready - menunggu endpoint PATCH terpisah)
  start_date: '',
  end_date: '',
  contract_type: 'NEW',
  exclusivity_status: 'NON_EXCLUSIVE',

  // Documents (NDA & PKS)
  has_nda: false,
  nda_file_url: '',
  has_pks: false,
  pks_file_url: '',

  // Initiatives (UI ready - menunggu endpoint PATCH terpisah)
  initiatives: [] as Array<{
    id: string
    project_id: string
    product_ids: string[]
    end_user_id: string
    contract_lead: string
  }>,

  // Primary Contact (UI ready - menunggu endpoint PATCH terpisah)
  primary_contact: {
    name: '',
    honorific: '',
    position: '',
    phone_number: '',
    email: ''
  },

  // Secondary Contact (UI ready - menunggu endpoint PATCH terpisah)
  secondary_contact: {
    name: '',
    honorific: '',
    company_name: '',
    position: '',
    phone_number: '',
    email: ''
  },

  // Notes
  notes: ''
})

const partnerTypeName = computed(() => props.detail?.partner_identity.partner_type.name || '')
const partnerCategoryName = computed(
  () => props.detail?.partner_identity.partner_category.name || ''
)
const isComplete = computed(() => props.detail?.completion_status?.status === 'COMPLETE')

const isInitiativeVisible = computed(() => showInitiativesSection(partnerTypeName.value))
const isSecondaryVisible = computed(() => showSecondaryContact(partnerTypeName.value))

const tabs = computed(() => {
  const list: Array<{ key: EditTab; label: string }> = [
    { key: 'overview', label: 'Overview' },
    { key: 'contract', label: 'Contract & Legal' }
  ]
  if (isInitiativeVisible.value) {
    list.push({ key: 'initiatives', label: 'Initiatives' })
  }
  list.push({ key: 'contacts', label: 'Contacts & Docs' })
  return list
})

const showSection = (tab: Exclude<EditTab, 'overview'>) =>
  activeTab.value === 'overview' || activeTab.value === tab

const hydrateForm = (detail: PartnershipDetailData | null) => {
  validationError.value = null
  activeTab.value = 'overview'
  if (!detail) return

  const period = detail.contract.periods[0]
  const ndaDoc = detail.contract.documents.find((d) => d.document_type === 'NDA')
  const pksDoc = detail.contract.documents.find((d) => d.document_type === 'PKS')

  form.company_brand = detail.partner_identity.company_brand || ''
  form.company_legal_name = detail.partner_identity.company_legal_name || ''
  form.city = detail.partner_identity.city || ''
  form.country = detail.partner_identity.country || ''
  form.website = detail.partner_identity.website || ''
  form.folder_link = detail.resources.folder_link || ''
  form.resources_notes = detail.resources.notes || ''
  form.resources_notes = detail.resources.notes || ''
  form.register_status = detail.partnership_status.register_status || 'On Progress'
  form.business_description = detail.partner_identity.business_description || ''
  form.core_solution_category = detail.partner_identity.core_solution_category || ''
  form.partner_label = detail.partner_identity.partner_label || ''
  form.product = detail.partner_identity.product || ''

  form.start_date = period?.start_date || ''
  form.end_date = period?.end_date || ''
  form.contract_type = period?.contract_type || 'NEW'
  form.exclusivity_status = period?.exclusivity_status || 'NON_EXCLUSIVE'

  form.has_nda = Boolean(ndaDoc && (ndaDoc.file_url || ndaDoc.file_name))
  form.nda_file_url = ndaDoc?.file_url || ''
  form.has_pks = Boolean(pksDoc && (pksDoc.file_url || pksDoc.file_name))
  form.pks_file_url = pksDoc?.file_url || ''

  form.initiatives = detail.initiatives.map((item) => ({
    id: item.id,
    project_id: item.project.id || '',
    product_ids: item.product?.id ? [item.product.id] : [],
    end_user_id: item.end_user.id || '',
    contract_lead: item.contract_lead || 'PARTNER'
  }))

  // Jika kosong pada tipe Reseller / Implementation, langsung tampilkan 1 form kosong
  if (isInitiativeVisible.value && form.initiatives.length === 0) {
    form.initiatives.push({
      id: `new-${Date.now()}`,
      project_id: '',
      product_ids: [],
      end_user_id: '',
      contract_lead: 'PARTNER'
    })
  }

  form.primary_contact = {
    name: detail.contacts.primary?.name || '',
    honorific: detail.contacts.primary?.honorific || '',
    position: detail.contacts.primary?.position || '',
    phone_number: detail.contacts.primary?.phone_number || '',
    email: detail.contacts.primary?.email || ''
  }

  form.secondary_contact = {
    name: detail.contacts.secondary?.name || '',
    honorific: detail.contacts.secondary?.honorific || '',
    company_name: detail.contacts.secondary?.company_name || '',
    position: detail.contacts.secondary?.position || '',
    phone_number: detail.contacts.secondary?.phone_number || '',
    email: detail.contacts.secondary?.email || ''
  }

  form.notes = ndaDoc?.notes || pksDoc?.notes || ''

  isNdaRemoved.value = false
  isPksRemoved.value = false
  deletedDocumentIds.value = []
}

watch(
  () => [props.open, props.detail],
  ([isOpen, nextDetail]) => {
    if (isOpen) {
      hydrateForm(nextDetail as PartnershipDetailData | null)
    }
  },
  { immediate: true }
)

const nullIfEmpty = (val: string) => {
  const trimmed = val.trim()
  return trimmed === '' ? null : trimmed
}

const existingNdaDoc = computed(() => {
  const doc = currentDocuments.value.find((d) => d.document_type === 'NDA') ?? null
  return doc && !deletedDocumentIds.value.includes(doc.id) ? doc : null
})
const existingPksDoc = computed(() => {
  const doc = currentDocuments.value.find((d) => d.document_type === 'PKS') ?? null
  return doc && !deletedDocumentIds.value.includes(doc.id) ? doc : null
})

const isNdaRemoved = ref(false)
const isPksRemoved = ref(false)

const isUploadingDocument = (documentId: string) =>
  partnershipStore.uploadingDocumentId === documentId

const handleUploadDocumentFile = async (event: Event, documentType: 'NDA' | 'PKS') => {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file || !props.detail) return

  validationError.value = null

  try {
    const prevIds = new Set(currentDocuments.value.map((d) => d.id))
    const fileUrl =
      documentType === 'NDA' ? nullIfEmpty(form.nda_file_url) : nullIfEmpty(form.pks_file_url)

    // 1. Selalu buat record dokumen baru via PATCH agar membawa link terbaru & tidak menimpa record lama
    const res = await partnershipStore.updatePartnership(props.detail.id, {
      documents: [
        {
          document_type: documentType,
          file_url: fileUrl,
          notes: nullIfEmpty(form.notes)
        }
      ]
    })

    // 2. Ambil daftar dokumen terbaru dengan aman (fallback fetchDetail jika response PATCH tidak punya contract.documents)
    let docs = res.data?.contract?.documents
    if (!docs) {
      await partnershipStore.fetchPartnershipDetail(props.detail.id, { silent: true })
      docs = partnershipStore.partnershipDetail?.contract?.documents ?? []
    }

    // 3. Prioritaskan ID dokumen baru yang belum ada sebelumnya
    const matchingDocs = docs.filter((d) => d.document_type === documentType)
    const newDoc =
      matchingDocs.find((d) => !prevIds.has(d.id)) ?? matchingDocs[matchingDocs.length - 1]
    const targetDocId = newDoc?.id

    if (!targetDocId) {
      throw new Error(`ID dokumen ${documentType} tidak ditemukan dari server.`)
    }

    // 4. Upload file ke ID dokumen yang baru dibuat
    await partnershipStore.uploadDocumentFile(props.detail.id, targetDocId, file)
    deletedDocumentIds.value = deletedDocumentIds.value.filter((id) => id !== targetDocId)

    // Refresh detail agar list dokumen selalu sinkron
    await partnershipStore.fetchPartnershipDetail(props.detail.id, { silent: true })
    toast.add({
      title: 'Berhasil',
      description: `File ${documentType} berhasil diunggah.`,
      color: 'success'
    })
  } catch (error) {
    const message =
      error instanceof Error ? error.message : `Gagal mengunggah file ${documentType}.`
    validationError.value = message
    toast.add({
      title: `Gagal mengunggah file ${documentType}`,
      description: message,
      color: 'error'
    })
  } finally {
    input.value = ''
  }
}

const isDownloadingDocument = (documentId: string) =>
  partnershipStore.downloadingDocumentId === documentId

const handleDownloadDocumentFile = async (
  documentId: string,
  fileName?: string | null,
  documentType?: string
) => {
  if (!props.detail) return
  validationError.value = null
  try {
    await partnershipStore.downloadDocumentFile(
      props.detail.id,
      documentId,
      fileName || `dokumen-${documentType?.toLowerCase() || 'partnership'}.pdf`
    )
  } catch (error) {
    const message = error instanceof Error ? error.message : 'Gagal mengunduh file dokumen.'
    validationError.value = message
    toast.add({
      title: 'Gagal mengunduh dokumen',
      description: message,
      color: 'error'
    })
  }
}

const clearNdaDoc = () => {
  form.nda_file_url = ''
  isNdaRemoved.value = true
}

const clearPksDoc = () => {
  form.pks_file_url = ''
  isPksRemoved.value = true
}

const handleSubmit = () => {
  if (!props.detail) return
  validationError.value = null

  if (!form.company_brand.trim() || !form.company_legal_name.trim()) {
    validationError.value = 'Company Brand dan Company Legal Name wajib diisi.'
    return
  }

  if (form.has_nda && !form.nda_file_url.trim() && !existingNdaDoc.value?.file_name) {
    validationError.value = 'Data masih kosong, harap lengkapi link atau file dokumen NDA.'
    return
  }

  if (form.has_pks && !form.pks_file_url.trim() && !existingPksDoc.value?.file_name) {
    validationError.value = 'Data masih kosong, harap lengkapi link atau file dokumen PKS.'
    return
  }

  const orig = props.detail.partner_identity
  const origStatus = props.detail.partnership_status.register_status
  const origFolderLink = props.detail.resources.folder_link || null

  const payload: PartnershipUpdatePayload = {}

  const setIfChanged = <K extends keyof PartnershipUpdatePayload>(
    key: K,
    nextVal: PartnershipUpdatePayload[K],
    prevVal: PartnershipUpdatePayload[K]
  ) => {
    if (nextVal !== prevVal) {
      payload[key] = nextVal
    }
  }

  setIfChanged('company_brand', form.company_brand.trim(), orig.company_brand || '')
  setIfChanged('company_legal_name', form.company_legal_name.trim(), orig.company_legal_name || '')
  setIfChanged('city', nullIfEmpty(form.city), orig.city || null)
  setIfChanged('country', nullIfEmpty(form.country), orig.country || null)
  setIfChanged('website', nullIfEmpty(form.website), orig.website || null)
  // Resources (menggantikan folder_link di root)
  const nextFolderLink = nullIfEmpty(form.folder_link)
  const nextResourceNotes = nullIfEmpty(form.resources_notes)
  const origResourceNotes = props.detail.resources.notes || null

  if (nextFolderLink !== origFolderLink || nextResourceNotes !== origResourceNotes) {
    payload.resources = {
      folder_link: nextFolderLink,
      notes: nextResourceNotes
    }
  }

  setIfChanged('register_status', form.register_status, origStatus || '')

  if (showBusinessDescription(partnerTypeName.value)) {
    setIfChanged(
      'business_description',
      nullIfEmpty(form.business_description),
      orig.business_description || null
    )
  }

  if (showCoreSolutionCategory(partnerTypeName.value)) {
    setIfChanged(
      'core_solution_category',
      nullIfEmpty(form.core_solution_category),
      orig.core_solution_category || null
    )
  }

  if (showPartnerLabel(partnerTypeName.value)) {
    setIfChanged('partner_label', nullIfEmpty(form.partner_label), orig.partner_label || null)
  }

  if (showProductDescription(partnerTypeName.value)) {
    setIfChanged('product', nullIfEmpty(form.product), orig.product || null)
  }

  // Contract Periods (kirim jika ada perubahan)
  const origPeriod = props.detail.contract.periods[0]
  if (form.start_date && form.end_date) {
    const nextPeriod: PartnershipContractPeriodPayload = {
      start_date: form.start_date,
      end_date: form.end_date,
      contract_type: form.contract_type as PartnershipContractPeriodPayload['contract_type'],
      exclusivity_status:
        form.exclusivity_status as PartnershipContractPeriodPayload['exclusivity_status']
    }

    const isPeriodChanged =
      !origPeriod ||
      nextPeriod.start_date !== origPeriod.start_date ||
      nextPeriod.end_date !== origPeriod.end_date ||
      nextPeriod.contract_type !== origPeriod.contract_type ||
      nextPeriod.exclusivity_status !== origPeriod.exclusivity_status

    if (isPeriodChanged) {
      payload.contract_periods = [nextPeriod]
    }
  }

  // Primary Contact (kirim jika ada perubahan)
  const origPrimary = props.detail.contacts.primary
  const nextPrimary: PartnershipContactPayload = {
    name: form.primary_contact.name.trim(),
    honorific: nullIfEmpty(form.primary_contact.honorific),
    position: nullIfEmpty(form.primary_contact.position),
    phone_number: nullIfEmpty(form.primary_contact.phone_number),
    email: nullIfEmpty(form.primary_contact.email)
  }

  const isPrimaryChanged =
    nextPrimary.name !== (origPrimary?.name || '') ||
    nextPrimary.honorific !== (origPrimary?.honorific || null) ||
    nextPrimary.position !== (origPrimary?.position || null) ||
    nextPrimary.phone_number !== (origPrimary?.phone_number || null) ||
    nextPrimary.email !== (origPrimary?.email || null)

  if (isPrimaryChanged && nextPrimary.name) {
    payload.primary_contact = nextPrimary
  }

  // Secondary Contact (tanpa company_name sesuai body PATCH baru)
  if (isSecondaryVisible.value) {
    const origSecondary = props.detail.contacts.secondary
    const nextSecondary: PartnershipContactPayload = {
      name: form.secondary_contact.name.trim(),
      honorific: nullIfEmpty(form.secondary_contact.honorific),
      position: nullIfEmpty(form.secondary_contact.position),
      phone_number: nullIfEmpty(form.secondary_contact.phone_number),
      email: nullIfEmpty(form.secondary_contact.email)
    }

    const isSecondaryChanged =
      nextSecondary.name !== (origSecondary?.name || '') ||
      nextSecondary.honorific !== (origSecondary?.honorific || null) ||
      nextSecondary.position !== (origSecondary?.position || null) ||
      nextSecondary.phone_number !== (origSecondary?.phone_number || null) ||
      nextSecondary.email !== (origSecondary?.email || null)

    if (isSecondaryChanged) {
      payload.secondary_contact = nextSecondary.name ? nextSecondary : null
    }
  }

  // Initiatives (flatten product_ids -> product_id per item)
  if (isInitiativeVisible.value) {
    const nextInitiatives: PartnershipInitiativePayload[] = form.initiatives.flatMap((item) => {
      if (!item.project_id || !item.end_user_id) return []
      const contractLead = item.contract_lead as PartnershipInitiativePayload['contract_lead']
      if (item.product_ids.length === 0) {
        return [
          {
            project_id: item.project_id,
            product_id: null,
            end_user_id: item.end_user_id,
            contract_lead: contractLead
          }
        ]
      }
      return item.product_ids.map((productId) => ({
        project_id: item.project_id,
        product_id: productId,
        end_user_id: item.end_user_id,
        contract_lead: contractLead
      }))
    })

    const origInitiatives: PartnershipInitiativePayload[] = props.detail.initiatives.map(
      (item) => ({
        project_id: item.project.id,
        product_id: item.product?.id ?? null,
        end_user_id: item.end_user.id,
        contract_lead: item.contract_lead as PartnershipInitiativePayload['contract_lead']
      })
    )

    if (JSON.stringify(nextInitiatives) !== JSON.stringify(origInitiatives)) {
      payload.initiatives = nextInitiatives
    }
  }

  // Bandingkan dokumen NDA & PKS secara terpisah — hanya kirim yang benar-benar berubah
  const origNda = currentDocuments.value.find((d) => d.document_type === 'NDA')
  const origPks = currentDocuments.value.find((d) => d.document_type === 'PKS')
  const noteVal = nullIfEmpty(form.notes)
  const changedDocuments: PartnershipDocumentPayload[] = []

  if (form.has_nda) {
    const nextNdaUrl = nullIfEmpty(form.nda_file_url)
    const origNdaUrl = origNda?.file_url || null
    const origNdaNotes = origNda?.notes || null
    if (nextNdaUrl !== origNdaUrl || noteVal !== origNdaNotes) {
      changedDocuments.push({
        document_type: 'NDA',
        file_url: nextNdaUrl,
        notes: noteVal
      })
    }
  }

  if (form.has_pks) {
    const nextPksUrl = nullIfEmpty(form.pks_file_url)
    const origPksUrl = origPks?.file_url || null
    const origPksNotes = origPks?.notes || null
    if (nextPksUrl !== origPksUrl || noteVal !== origPksNotes) {
      changedDocuments.push({
        document_type: 'PKS',
        file_url: nextPksUrl,
        notes: noteVal
      })
    }
  }

  if (changedDocuments.length > 0) {
    payload.documents = changedDocuments
  }

  // Jika tidak ada field yang berubah, tutup modal tanpa hit API
  if (Object.keys(payload).length === 0) {
    emit('close')
    return
  }

  emit('submit', { id: props.detail.id, data: payload })
}

const inputClass =
  'w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs text-slate-800 outline-none transition-colors focus:border-blue-500 focus:ring-2 focus:ring-blue-500/15'
const labelClass = 'mb-1 block text-[11px] font-semibold text-slate-700'
</script>

<template>
  <div
    v-if="open && detail"
    class="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-slate-950/60 p-3 font-sans backdrop-blur-sm sm:p-5"
    @click.self="!isSubmitting && emit('close')"
  >
    <div
      class="relative flex max-h-[92vh] w-full max-w-5xl flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl"
    >
      <!-- Hero Header -->
      <div
        class="bg-gradient-to-br from-slate-950 via-blue-950 to-blue-800 px-6 pb-5 pt-5 text-white"
      >
        <div class="flex items-start justify-between gap-4">
          <div class="min-w-0">
            <p class="text-[10px] font-semibold uppercase tracking-widest text-blue-200/80">
              EDIT PARTNERSHIP • {{ detail.id }}
            </p>
            <h3 class="mt-0.5 truncate text-xl font-bold tracking-tight text-white">
              Edit Partnership Data
            </h3>
            <p class="mt-0.5 truncate text-xs text-blue-100/80">
              {{ detail.partner_identity.company_legal_name }} ({{
                detail.partner_identity.company_brand
              }})
            </p>

            <div class="mt-2.5 flex flex-wrap items-center gap-2">
              <span
                class="inline-flex items-center gap-1 rounded-full border border-amber-400/40 bg-amber-500/20 px-2.5 py-0.5 text-[11px] font-semibold text-amber-200"
              >
                <UIcon name="i-lucide-pencil" class="h-3 w-3" />
                Edit Mode
              </span>
              <span
                class="inline-flex items-center rounded-full border border-white/20 bg-white/10 px-2.5 py-0.5 text-[11px] font-medium text-blue-50"
              >
                {{ partnerCategoryName }}
              </span>
              <span
                class="inline-flex items-center rounded-full border border-white/20 bg-white/10 px-2.5 py-0.5 text-[11px] font-medium text-blue-50"
              >
                {{ partnerTypeName }}
              </span>
              <span
                class="inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold"
                :class="
                  isComplete
                    ? 'border-emerald-400/40 bg-emerald-500/20 text-emerald-200'
                    : 'border-rose-400/40 bg-rose-500/20 text-rose-200'
                "
              >
                <UIcon
                  :name="isComplete ? 'i-lucide-check-circle-2' : 'i-lucide-alert-triangle'"
                  class="h-3 w-3"
                />
                {{ isComplete ? 'Complete' : 'Incomplete' }}
              </span>
            </div>
          </div>

          <button
            type="button"
            class="inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-blue-100/80 transition-colors hover:bg-white/10 hover:text-white cursor-pointer"
            :disabled="isSubmitting"
            aria-label="Close edit modal"
            @click="emit('close')"
          >
            <UIcon name="i-lucide-x" class="h-4 w-4" />
          </button>
        </div>
      </div>

      <!-- Tabs Bar -->
      <div class="flex items-center gap-6 border-b border-slate-200 bg-white px-6">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          type="button"
          class="relative py-3 text-xs font-semibold transition-colors cursor-pointer"
          :class="
            activeTab === tab.key
              ? 'text-blue-600 after:absolute after:bottom-0 after:left-0 after:right-0 after:h-0.5 after:bg-blue-600'
              : 'text-slate-500 hover:text-slate-800'
          "
          @click="activeTab = tab.key"
        >
          {{ tab.label }}
        </button>
      </div>

      <!-- Body -->
      <form
        class="flex-1 overflow-y-auto bg-slate-50/70 p-6 space-y-4"
        @submit.prevent="handleSubmit"
      >
        <div
          v-if="validationError"
          class="flex items-center gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-xs font-medium text-rose-700"
        >
          <UIcon name="i-lucide-alert-triangle" class="h-4 w-4 shrink-0" />
          {{ validationError }}
        </div>

        <!-- 1. Basic Info -->
        <section
          v-if="activeTab === 'overview'"
          class="rounded-xl border border-slate-200 bg-white p-5 space-y-4"
        >
          <div class="flex items-center gap-2">
            <span class="h-4 w-1 rounded-full bg-blue-600" />
            <UIcon name="i-lucide-info" class="h-4 w-4 text-slate-500" />
            <h4 class="text-sm font-bold text-slate-900">Basic Info</h4>
          </div>

          <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label :class="labelClass">Company Brand <span class="text-rose-500">*</span></label>
              <input v-model="form.company_brand" type="text" :class="inputClass" required />
            </div>
            <div>
              <label :class="labelClass"
                >Company Legal Name <span class="text-rose-500">*</span></label
              >
              <input v-model="form.company_legal_name" type="text" :class="inputClass" required />
            </div>

            <div v-if="showBusinessDescription(partnerTypeName)" class="sm:col-span-2">
              <label :class="labelClass">Business Description</label>
              <textarea v-model="form.business_description" rows="2" :class="inputClass" />
            </div>

            <div v-if="showCoreSolutionCategory(partnerTypeName)" class="sm:col-span-2">
              <label :class="labelClass">
                Core Solution Category
                <span class="ml-1 text-[10px] font-normal text-blue-600"
                  >(Tech &amp; Implementation Only)</span
                >
              </label>
              <textarea v-model="form.core_solution_category" rows="2" :class="inputClass" />
            </div>

            <div v-if="showProductDescription(partnerTypeName)" class="sm:col-span-2">
              <label :class="labelClass">
                Product
                <span class="ml-1 text-[10px] font-normal text-blue-600"
                  >(Tech Distributor Only)</span
                >
              </label>
              <input
                v-model="form.product"
                type="text"
                placeholder="Masukkan produk untuk Technology Distributor"
                :class="inputClass"
              />
            </div>

            <div>
              <label :class="labelClass">City</label>
              <input v-model="form.city" type="text" :class="inputClass" />
            </div>
            <div>
              <label :class="labelClass">Country</label>
              <input v-model="form.country" type="text" :class="inputClass" />
            </div>

            <div>
              <label :class="labelClass">Website</label>
              <input
                v-model="form.website"
                type="text"
                placeholder="https://..."
                :class="inputClass"
              />
            </div>
            <div>
              <label :class="labelClass"
                >Register Status <span class="text-rose-500">*</span></label
              >
              <select v-model="form.register_status" :class="inputClass">
                <option v-for="opt in cmsRegisterStatusOptions" :key="opt.value" :value="opt.value">
                  {{ opt.label }}
                </option>
              </select>
            </div>

            <div v-if="showPartnerLabel(partnerTypeName)" class="sm:col-span-2">
              <label :class="labelClass">
                Partner Label
                <span class="ml-1 text-[10px] font-normal text-blue-600">(Tech Partner Only)</span>
              </label>
              <input v-model="form.partner_label" type="text" :class="inputClass" />
            </div>
          </div>
        </section>

        <!-- 2. Contract & Legal -->
        <section
          v-if="showSection('contract')"
          class="rounded-xl border border-slate-200 bg-white p-5 space-y-4"
        >
          <div class="flex items-center gap-2">
            <span class="h-4 w-1 rounded-full bg-blue-600" />
            <UIcon name="i-lucide-file-signature" class="h-4 w-4 text-slate-500" />
            <h4 class="text-sm font-bold text-slate-900">Contract &amp; Legal</h4>
          </div>

          <!-- Contract Period -->
          <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label :class="labelClass">Start Date</label>
              <input v-model="form.start_date" type="date" :class="inputClass" />
            </div>
            <div>
              <label :class="labelClass">End Date</label>
              <input v-model="form.end_date" type="date" :class="inputClass" />
            </div>
            <div>
              <label :class="labelClass">New / Renewal</label>
              <select v-model="form.contract_type" :class="inputClass">
                <option v-for="opt in cmsNewRenewalOptions" :key="opt.value" :value="opt.value">
                  {{ opt.label }}
                </option>
              </select>
            </div>
            <div>
              <label :class="labelClass">Exclusivity Status</label>
              <select v-model="form.exclusivity_status" :class="inputClass">
                <option
                  v-for="opt in cmsExclusivityStatusOptions"
                  :key="opt.value"
                  :value="opt.value"
                >
                  {{ opt.label }}
                </option>
              </select>
            </div>
          </div>

          <!-- NDA -->
          <div class="space-y-2 rounded-lg border border-slate-100 bg-slate-50/60 p-3.5">
            <div class="flex items-center justify-between">
              <label class="text-xs font-bold text-slate-700">NDA Agreement</label>
              <div class="flex items-center gap-4 text-xs">
                <label class="inline-flex items-center gap-1.5 cursor-pointer">
                  <input v-model="form.has_nda" type="radio" :value="true" />
                  Yes
                </label>
                <label class="inline-flex items-center gap-1.5 cursor-pointer">
                  <input v-model="form.has_nda" type="radio" :value="false" />
                  No
                </label>
              </div>
            </div>
            <div v-if="form.has_nda" class="space-y-3">
              <!-- Card File / Link Eksisting dari Get Detail -->
              <div
                v-if="
                  existingNdaDoc &&
                  !isNdaRemoved &&
                  (existingNdaDoc.file_name || existingNdaDoc.file_url)
                "
                class="flex items-center justify-between gap-3 rounded-lg border border-slate-200 bg-white px-3.5 py-2.5"
              >
                <div class="flex min-w-0 items-center gap-2.5">
                  <div
                    class="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-rose-50 text-rose-500"
                  >
                    <UIcon name="i-lucide-file-text" class="h-4 w-4" />
                  </div>
                  <div class="min-w-0">
                    <p class="truncate text-xs font-semibold text-slate-800">
                      {{ existingNdaDoc.file_name || 'Tautan Dokumen NDA' }}
                    </p>
                    <a
                      v-if="existingNdaDoc.file_url"
                      :href="existingNdaDoc.file_url"
                      target="_blank"
                      rel="noopener noreferrer"
                      class="block truncate text-[11px] text-blue-600 hover:underline"
                    >
                      {{ existingNdaDoc.file_url }}
                    </a>
                  </div>
                </div>
                <div class="flex shrink-0 items-center gap-1">
                  <button
                    v-if="existingNdaDoc.id && existingNdaDoc.file_name"
                    type="button"
                    class="inline-flex h-7 w-7 items-center justify-center rounded-md text-slate-400 transition-colors hover:bg-blue-50 hover:text-blue-600 disabled:opacity-50 cursor-pointer"
                    :disabled="isDownloadingDocument(existingNdaDoc.id)"
                    title="Unduh dokumen NDA"
                    @click="
                      handleDownloadDocumentFile(
                        existingNdaDoc.id,
                        existingNdaDoc.file_name,
                        existingNdaDoc.document_type
                      )
                    "
                  >
                    <UIcon
                      :name="
                        isDownloadingDocument(existingNdaDoc.id)
                          ? 'i-lucide-loader-2'
                          : 'i-lucide-download'
                      "
                      class="h-3.5 w-3.5"
                      :class="isDownloadingDocument(existingNdaDoc.id) ? 'animate-spin' : ''"
                    />
                  </button>

                  <a
                    v-else-if="existingNdaDoc.file_url"
                    :href="existingNdaDoc.file_url"
                    target="_blank"
                    rel="noopener noreferrer"
                    class="inline-flex h-7 items-center gap-1 rounded-md border border-slate-200 bg-white px-2 text-[11px] font-medium text-slate-700 transition-colors hover:bg-slate-50"
                  >
                    <UIcon name="i-lucide-external-link" class="h-3.5 w-3.5" />
                    Open Link
                  </a>

                  <button
                    type="button"
                    class="inline-flex h-7 w-7 items-center justify-center rounded-md text-slate-400 transition-colors hover:bg-rose-50 hover:text-rose-600 disabled:opacity-50 cursor-pointer"
                    :disabled="isDeletingDocument(existingNdaDoc.id)"
                    title="Hapus dokumen NDA"
                    @click="handleDeleteDocumentFile(existingNdaDoc.id)"
                  >
                    <UIcon
                      :name="
                        isDeletingDocument(existingNdaDoc.id)
                          ? 'i-lucide-loader-2'
                          : 'i-lucide-trash-2'
                      "
                      class="h-3.5 w-3.5"
                      :class="isDeletingDocument(existingNdaDoc.id) ? 'animate-spin' : ''"
                    />
                  </button>
                </div>
              </div>

              <!-- Input Link Baru -->
              <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <div>
                  <label :class="labelClass">NDA Document Link</label>
                  <input
                    v-model="form.nda_file_url"
                    type="text"
                    placeholder="https://drive.google.com/..."
                    :class="[
                      inputClass,
                      !form.nda_file_url.trim() ? 'border-rose-300 bg-rose-50/60' : ''
                    ]"
                    @input="isNdaRemoved = false"
                  />
                  <p
                    v-if="!form.nda_file_url.trim()"
                    class="mt-1 text-[11px] font-medium text-rose-600"
                  >
                    Data masih kosong, harap lengkapi link dokumen NDA.
                  </p>
                </div>
                <div>
                  <label :class="labelClass">Upload NDA File</label>
                  <label
                    class="flex h-[34px] cursor-pointer items-center justify-center gap-1.5 rounded-lg border border-dashed border-slate-300 bg-white px-3 text-[11px] font-medium text-slate-600 transition-colors hover:border-blue-400 hover:bg-blue-50/40"
                  >
                    <UIcon
                      :name="
                        existingNdaDoc?.id && isUploadingDocument(existingNdaDoc.id)
                          ? 'i-lucide-loader-2'
                          : 'i-lucide-upload'
                      "
                      class="h-3.5 w-3.5 shrink-0"
                      :class="
                        existingNdaDoc?.id && isUploadingDocument(existingNdaDoc.id)
                          ? 'animate-spin'
                          : ''
                      "
                    />
                    <span class="truncate">
                      {{
                        existingNdaDoc?.id && isUploadingDocument(existingNdaDoc.id)
                          ? 'Mengunggah...'
                          : 'Upload NDA (PDF, max 10MB)'
                      }}
                    </span>
                    <input
                      type="file"
                      accept=".pdf"
                      class="hidden"
                      :disabled="
                        Boolean(existingNdaDoc?.id && isUploadingDocument(existingNdaDoc.id))
                      "
                      @change="handleUploadDocumentFile($event, 'NDA')"
                    />
                  </label>
                </div>
              </div>
            </div>
          </div>

          <!-- PKS -->
          <div class="space-y-2 rounded-lg border border-slate-100 bg-slate-50/60 p-3.5">
            <div class="flex items-center justify-between">
              <label class="text-xs font-bold text-slate-700">PKS Agreement</label>
              <div class="flex items-center gap-4 text-xs">
                <label class="inline-flex items-center gap-1.5 cursor-pointer">
                  <input v-model="form.has_pks" type="radio" :value="true" />
                  Yes
                </label>
                <label class="inline-flex items-center gap-1.5 cursor-pointer">
                  <input v-model="form.has_pks" type="radio" :value="false" />
                  No
                </label>
              </div>
            </div>
            <div v-if="form.has_pks" class="space-y-3">
              <!-- Card File / Link Eksisting dari Get Detail -->
              <div
                v-if="
                  existingPksDoc &&
                  !isPksRemoved &&
                  (existingPksDoc.file_name || existingPksDoc.file_url)
                "
                class="flex items-center justify-between gap-3 rounded-lg border border-slate-200 bg-white px-3.5 py-2.5"
              >
                <div class="flex min-w-0 items-center gap-2.5">
                  <div
                    class="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-rose-50 text-rose-500"
                  >
                    <UIcon name="i-lucide-file-text" class="h-4 w-4" />
                  </div>
                  <div class="min-w-0">
                    <p class="truncate text-xs font-semibold text-slate-800">
                      {{ existingPksDoc.file_name || 'Tautan Dokumen PKS' }}
                    </p>
                    <a
                      v-if="existingPksDoc.file_url"
                      :href="existingPksDoc.file_url"
                      target="_blank"
                      rel="noopener noreferrer"
                      class="block truncate text-[11px] text-blue-600 hover:underline"
                    >
                      {{ existingPksDoc.file_url }}
                    </a>
                  </div>
                </div>
                <div class="flex shrink-0 items-center gap-1">
                  <button
                    v-if="existingPksDoc.id && existingPksDoc.file_name"
                    type="button"
                    class="inline-flex h-7 w-7 items-center justify-center rounded-md text-slate-400 transition-colors hover:bg-blue-50 hover:text-blue-600 disabled:opacity-50 cursor-pointer"
                    :disabled="isDownloadingDocument(existingPksDoc.id)"
                    title="Unduh dokumen PKS"
                    @click="
                      handleDownloadDocumentFile(
                        existingPksDoc.id,
                        existingPksDoc.file_name,
                        existingPksDoc.document_type
                      )
                    "
                  >
                    <UIcon
                      :name="
                        isDownloadingDocument(existingPksDoc.id)
                          ? 'i-lucide-loader-2'
                          : 'i-lucide-download'
                      "
                      class="h-3.5 w-3.5"
                      :class="isDownloadingDocument(existingPksDoc.id) ? 'animate-spin' : ''"
                    />
                  </button>

                  <a
                    v-else-if="existingPksDoc.file_url"
                    :href="existingPksDoc.file_url"
                    target="_blank"
                    rel="noopener noreferrer"
                    class="inline-flex h-7 items-center gap-1 rounded-md border border-slate-200 bg-white px-2 text-[11px] font-medium text-slate-700 transition-colors hover:bg-slate-50"
                  >
                    <UIcon name="i-lucide-external-link" class="h-3.5 w-3.5" />
                    Open Link
                  </a>

                  <button
                    type="button"
                    class="inline-flex h-7 w-7 items-center justify-center rounded-md text-slate-400 transition-colors hover:bg-rose-50 hover:text-rose-600 disabled:opacity-50 cursor-pointer"
                    :disabled="isDeletingDocument(existingPksDoc.id)"
                    title="Hapus dokumen PKS"
                    @click="handleDeleteDocumentFile(existingPksDoc.id)"
                  >
                    <UIcon
                      :name="
                        isDeletingDocument(existingPksDoc.id)
                          ? 'i-lucide-loader-2'
                          : 'i-lucide-trash-2'
                      "
                      class="h-3.5 w-3.5"
                      :class="isDeletingDocument(existingPksDoc.id) ? 'animate-spin' : ''"
                    />
                  </button>
                </div>
              </div>

              <!-- Input Link Baru -->
              <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <div>
                  <label :class="labelClass">PKS Document Link</label>
                  <input
                    v-model="form.pks_file_url"
                    type="text"
                    placeholder="https://drive.google.com/..."
                    :class="[
                      inputClass,
                      !form.pks_file_url.trim() ? 'border-rose-300 bg-rose-50/60' : ''
                    ]"
                    @input="isPksRemoved = false"
                  />
                  <p
                    v-if="!form.pks_file_url.trim()"
                    class="mt-1 text-[11px] font-medium text-rose-600"
                  >
                    Data masih kosong, harap lengkapi link dokumen PKS.
                  </p>
                </div>
                <!-- Contoh untuk NDA (sama persis untuk PKS dengan existingPksDoc & 'PKS') -->
                <div>
                  <label :class="labelClass">Upload PKS File</label>
                  <label
                    class="flex h-[34px] cursor-pointer items-center justify-center gap-1.5 rounded-lg border border-dashed border-slate-300 bg-white px-3 text-[11px] font-medium text-slate-600 transition-colors hover:border-blue-400 hover:bg-blue-50/40"
                  >
                    <UIcon
                      :name="
                        existingPksDoc?.id && isUploadingDocument(existingPksDoc.id)
                          ? 'i-lucide-loader-2'
                          : 'i-lucide-upload'
                      "
                      class="h-3.5 w-3.5 shrink-0"
                      :class="
                        existingPksDoc?.id && isUploadingDocument(existingPksDoc.id)
                          ? 'animate-spin'
                          : ''
                      "
                    />
                    <span class="truncate">
                      {{
                        existingPksDoc?.id && isUploadingDocument(existingPksDoc.id)
                          ? 'Mengunggah...'
                          : 'Upload PKS (PDF, max 10MB)'
                      }}
                    </span>
                    <input
                      type="file"
                      accept=".pdf"
                      class="hidden"
                      :disabled="
                        Boolean(existingPksDoc?.id && isUploadingDocument(existingPksDoc.id))
                      "
                      @change="handleUploadDocumentFile($event, 'PKS')"
                    />
                  </label>
                </div>
              </div>
            </div>
          </div>
        </section>

        <!-- 3. Initiatives (Reseller & Implementation Only) -->
        <section
          v-if="isInitiativeVisible && showSection('initiatives')"
          class="rounded-xl border border-slate-200 bg-white p-5 space-y-4"
        >
          <div class="flex items-center gap-2">
            <span class="h-4 w-1 rounded-full bg-blue-600" />
            <UIcon name="i-lucide-lightbulb" class="h-4 w-4 text-slate-500" />
            <h4 class="text-sm font-bold text-slate-900">Initiatives</h4>
            <span
              class="rounded-full bg-blue-50 px-2 py-0.5 text-[10px] font-semibold text-blue-700"
            >
              Reseller &amp; Implementation Only
            </span>
          </div>

          <!-- Text Warning di Atas Form -->
          <div
            v-if="form.initiatives.every((item) => !item.project_id || !item.end_user_id)"
            class="rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-xs text-rose-700"
          >
            Data masih kosong, tipe partner ini wajib memiliki minimal 1 data initiative.
          </div>

          <!-- Form Initiatives -->
          <div class="space-y-4">
            <div
              v-for="init in form.initiatives"
              :key="init.id"
              class="grid grid-cols-1 gap-4 rounded-xl border border-slate-200/80 bg-slate-50/60 p-4 sm:grid-cols-2"
            >
              <!-- Project Name Dropdown + Pagination -->
              <div>
                <label :class="labelClass">
                  Project Name <span class="text-rose-500">*</span>
                </label>
                <div class="space-y-1.5">
                  <select
                    v-model="init.project_id"
                    :disabled="isLoadingProjects"
                    :class="[inputClass, !init.project_id ? 'border-rose-300 bg-rose-50/60' : '']"
                    @change="handleInitiativeProjectChange(init)"
                  >
                    <option value="" disabled>
                      {{ isLoadingProjects ? 'Loading projects...' : 'Select project' }}
                    </option>
                    <option
                      v-for="option in projectOptions"
                      :key="option.value"
                      :value="option.value"
                    >
                      {{ option.label }}
                    </option>
                  </select>

                  <p v-if="!init.project_id" class="text-[11px] font-medium text-rose-600">
                    Wajib memilih project terlebih dahulu.
                  </p>

                  <div class="flex items-center justify-between text-[11px] text-slate-500">
                    <span>Page {{ projectPage }} of {{ projectTotalPages }}</span>
                    <div class="flex items-center gap-1.5">
                      <button
                        type="button"
                        :disabled="projectPage <= 1 || isLoadingProjects"
                        class="rounded border border-slate-200 bg-white px-2 py-0.5 font-medium text-slate-600 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50 cursor-pointer"
                        @click="loadProjectOptions(projectPage - 1)"
                      >
                        Prev
                      </button>
                      <button
                        type="button"
                        :disabled="projectPage >= projectTotalPages || isLoadingProjects"
                        class="rounded border border-slate-200 bg-white px-2 py-0.5 font-medium text-slate-600 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50 cursor-pointer"
                        @click="loadProjectOptions(projectPage + 1)"
                      >
                        Next
                      </button>
                    </div>
                  </div>
                </div>
              </div>

              <!-- End User (Disabled, Auto-terhubung ke Project) -->
              <div>
                <label :class="labelClass"> End User <span class="text-rose-500">*</span> </label>
                <select
                  v-model="init.end_user_id"
                  disabled
                  :class="[
                    inputClass,
                    'cursor-not-allowed',
                    !init.end_user_id
                      ? 'border-rose-300 bg-rose-50/60 text-rose-500'
                      : 'bg-slate-100 text-slate-500'
                  ]"
                >
                  <option value="" disabled>
                    {{ isLoadingCustomers ? 'Loading customers...' : 'Otomatis dari project' }}
                  </option>
                  <option
                    v-for="option in endUserOptions"
                    :key="option.value"
                    :value="option.value"
                  >
                    {{ option.label }}
                  </option>
                </select>
                <p v-if="!init.end_user_id" class="mt-1 text-[11px] font-medium text-rose-600">
                  End user akan terisi otomatis setelah project dipilih.
                </p>
              </div>

              <!-- Produk Bangunindo Picker (Full Width) -->
              <div class="sm:col-span-2">
                <label :class="labelClass">
                  Produk Bangunindo <span class="text-rose-500">*</span>
                </label>
                <CmsProductPicker
                  v-model="init.product_ids"
                  :options="productOptions"
                  :empty-label="isLoadingProducts ? 'Loading products...' : 'No products found.'"
                />
                <p
                  v-if="!init.product_ids.length"
                  class="mt-1 text-[11px] font-medium text-rose-600"
                >
                  Wajib memilih minimal 1 produk Bangunindo.
                </p>
                <p v-else class="mt-1 text-[10px] text-slate-400">
                  Select the Bangunindo products involved
                </p>
              </div>

              <!-- Contract Lead -->
              <div>
                <label :class="labelClass">
                  Contract Lead <span class="text-rose-500">*</span>
                </label>
                <select
                  v-model="init.contract_lead"
                  :class="[inputClass, !init.contract_lead ? 'border-rose-300 bg-rose-50/60' : '']"
                >
                  <option value="" disabled>Select contract lead</option>
                  <option v-for="opt in cmsContractLeadOptions" :key="opt.value" :value="opt.value">
                    {{ opt.label }}
                  </option>
                </select>
                <p v-if="!init.contract_lead" class="mt-1 text-[11px] font-medium text-rose-600">
                  Wajib memilih contract lead.
                </p>
              </div>
            </div>
          </div>
        </section>

        <!-- 4. Primary & Secondary Contacts -->
        <div
          v-if="showSection('contacts')"
          class="grid grid-cols-1 gap-4"
          :class="isSecondaryVisible ? 'lg:grid-cols-2' : ''"
        >
          <!-- Primary Contact -->
          <section class="rounded-xl border border-slate-200 bg-white p-5 space-y-3">
            <div class="flex items-center gap-2">
              <span class="h-4 w-1 rounded-full bg-blue-600" />
              <UIcon name="i-lucide-user" class="h-4 w-4 text-slate-500" />
              <h4 class="text-sm font-bold text-slate-900">
                {{ getPrimaryContactLabel(partnerTypeName) }}
              </h4>
            </div>

            <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div>
                <label :class="labelClass">Name</label>
                <input v-model="form.primary_contact.name" type="text" :class="inputClass" />
              </div>
              <div>
                <label :class="labelClass">Honorific</label>
                <input
                  v-model="form.primary_contact.honorific"
                  type="text"
                  placeholder="Mr. / Ms."
                  :class="inputClass"
                />
              </div>
              <div>
                <label :class="labelClass">Position</label>
                <input v-model="form.primary_contact.position" type="text" :class="inputClass" />
              </div>
              <div>
                <label :class="labelClass">Phone Number</label>
                <input
                  v-model="form.primary_contact.phone_number"
                  type="text"
                  :class="inputClass"
                />
              </div>
              <div class="sm:col-span-2">
                <label :class="labelClass">Email</label>
                <input v-model="form.primary_contact.email" type="email" :class="inputClass" />
              </div>
            </div>
          </section>

          <!-- Secondary Contact -->
          <section
            v-if="isSecondaryVisible"
            class="rounded-xl border border-slate-200 bg-white p-5 space-y-3"
          >
            <div class="flex items-center gap-2">
              <span class="h-4 w-1 rounded-full bg-blue-600" />
              <UIcon name="i-lucide-users" class="h-4 w-4 text-slate-500" />
              <h4 class="text-sm font-bold text-slate-900">
                {{ getSecondaryContactLabel(partnerTypeName) }}
              </h4>
            </div>

            <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div>
                <label :class="labelClass">Name</label>
                <input v-model="form.secondary_contact.name" type="text" :class="inputClass" />
              </div>
              <div>
                <label :class="labelClass">Honorific</label>
                <input
                  v-model="form.secondary_contact.honorific"
                  type="text"
                  placeholder="Mr. / Ms."
                  :class="inputClass"
                />
              </div>
              <div v-if="showSecondaryCompanyName(partnerTypeName)" class="sm:col-span-2">
                <label :class="labelClass">Company Name</label>
                <input
                  v-model="form.secondary_contact.company_name"
                  type="text"
                  :class="inputClass"
                />
              </div>
              <div>
                <label :class="labelClass">Position</label>
                <input v-model="form.secondary_contact.position" type="text" :class="inputClass" />
              </div>
              <div>
                <label :class="labelClass">Phone Number</label>
                <input
                  v-model="form.secondary_contact.phone_number"
                  type="text"
                  :class="inputClass"
                />
              </div>
              <div class="sm:col-span-2">
                <label :class="labelClass">Email</label>
                <input v-model="form.secondary_contact.email" type="email" :class="inputClass" />
              </div>
            </div>
          </section>
        </div>

        <!-- 5. Documents & Notes -->
        <!-- 5. Documents & Notes -->
        <section
          v-if="showSection('contacts')"
          class="rounded-xl border border-slate-200 bg-white p-5 space-y-4"
        >
          <div class="flex items-center gap-2">
            <span class="h-4 w-1 rounded-full bg-blue-600" />
            <UIcon name="i-lucide-paperclip" class="h-4 w-4 text-slate-500" />
            <h4 class="text-sm font-bold text-slate-900">Documents &amp; Notes</h4>
          </div>

          <!-- List Dokumen dari API -->
          <div v-if="apiDocuments.length" class="space-y-2">
            <div
              v-for="doc in apiDocuments"
              :key="doc.id"
              class="flex items-center justify-between gap-3 rounded-lg border border-slate-200 bg-slate-50/70 px-3.5 py-2.5"
            >
              <div class="flex min-w-0 items-center gap-2.5">
                <div
                  class="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-rose-50 text-rose-500"
                >
                  <UIcon name="i-lucide-file-text" class="h-4 w-4" />
                </div>
                <div class="min-w-0">
                  <p class="truncate text-xs font-semibold text-slate-800">
                    {{ doc.file_name || `Dokumen ${doc.document_type}` }}
                  </p>
                  <a
                    v-if="doc.file_url"
                    :href="doc.file_url"
                    target="_blank"
                    rel="noopener noreferrer"
                    class="block truncate text-[11px] text-blue-600 hover:underline"
                  >
                    {{ doc.file_url }}
                  </a>
                </div>
              </div>

              <div class="flex shrink-0 items-center gap-1">
                <button
                  v-if="doc.id && doc.file_name"
                  type="button"
                  class="inline-flex h-7 w-7 items-center justify-center rounded-md text-slate-400 transition-colors hover:bg-blue-50 hover:text-blue-600 disabled:opacity-50 cursor-pointer"
                  :disabled="isDownloadingDocument(doc.id)"
                  :title="`Unduh dokumen ${doc.document_type}`"
                  @click="handleDownloadDocumentFile(doc.id, doc.file_name, doc.document_type)"
                >
                  <UIcon
                    :name="
                      isDownloadingDocument(doc.id) ? 'i-lucide-loader-2' : 'i-lucide-download'
                    "
                    class="h-3.5 w-3.5"
                    :class="isDownloadingDocument(doc.id) ? 'animate-spin' : ''"
                  />
                </button>

                <a
                  v-else-if="doc.file_url"
                  :href="doc.file_url"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="inline-flex h-7 items-center gap-1 rounded-md border border-slate-200 bg-white px-2 text-[11px] font-medium text-slate-700 transition-colors hover:bg-slate-50"
                >
                  <UIcon name="i-lucide-external-link" class="h-3.5 w-3.5" />
                  Open Link
                </a>

                <button
                  type="button"
                  class="inline-flex h-7 w-7 items-center justify-center rounded-md text-slate-400 transition-colors hover:bg-rose-50 hover:text-rose-600 disabled:opacity-50 cursor-pointer"
                  :disabled="isDeletingDocument(doc.id)"
                  :title="`Hapus dokumen ${doc.document_type}`"
                  @click="handleDeleteDocumentFile(doc.id)"
                >
                  <UIcon
                    :name="isDeletingDocument(doc.id) ? 'i-lucide-loader-2' : 'i-lucide-trash-2'"
                    class="h-3.5 w-3.5"
                    :class="isDeletingDocument(doc.id) ? 'animate-spin' : ''"
                  />
                </button>
              </div>
            </div>
          </div>

          <p v-else class="text-xs text-slate-400">
            Belum ada dokumen terunggah untuk partnership ini.
          </p>

          <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label :class="labelClass">Folder Link</label>
              <input
                v-model="form.folder_link"
                type="text"
                placeholder="https://drive.google.com/drive/folders/..."
                :class="inputClass"
              />
            </div>
            <div>
              <label :class="labelClass">Folder Notes</label>
              <textarea
                v-model="form.resources_notes"
                rows="2"
                placeholder="Catatan tambahan terkait folder link..."
                :class="inputClass"
              />
            </div>
          </div>
        </section>
      </form>

      <!-- Footer -->
      <div
        class="flex items-center justify-end gap-2.5 border-t border-slate-200 bg-white px-6 py-3.5"
      >
        <button
          type="button"
          class="rounded-lg border border-slate-200 bg-white px-4 py-2 text-xs font-semibold text-slate-700 transition-colors hover:bg-slate-50 cursor-pointer"
          :disabled="isSubmitting"
          @click="emit('close')"
        >
          Batal
        </button>
        <button
          type="button"
          class="inline-flex items-center gap-1.5 rounded-lg bg-blue-600 px-4 py-2 text-xs font-semibold text-white transition-colors hover:bg-blue-700 disabled:opacity-60 cursor-pointer"
          :disabled="isSubmitting"
          @click="handleSubmit"
        >
          <UIcon
            :name="isSubmitting ? 'i-lucide-loader-2' : 'i-lucide-save'"
            class="h-3.5 w-3.5"
            :class="isSubmitting ? 'animate-spin' : ''"
          />
          Simpan Perubahan
        </button>
      </div>
    </div>
  </div>
</template>
