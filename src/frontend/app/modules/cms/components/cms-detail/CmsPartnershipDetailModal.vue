<script setup lang="ts">
import { useToast } from '#imports'
import { computed, ref, watch } from 'vue'
import { useCmsPartnershipStore } from '../../stores/cms-partnership.store'
import type { PartnershipDetailData } from '../../types/cms-partnership.types'
import {
  getPrimaryContactLabel,
  getSecondaryContactLabel,
  isPrimaryContactRequired,
  showBusinessDescription,
  showCoreSolutionCategory,
  showInitiativesSection,
  showPartnerLabel,
  showProductDescription,
  showSecondaryCompanyName,
  showSecondaryContact
} from '../../data/partnership.data'

type ModalTab = 'overview' | 'contract' | 'initiatives' | 'contacts'

interface Props {
  open: boolean
  detail: PartnershipDetailData | null
  isLoading?: boolean
}

const props = defineProps<Props>()

const toast = useToast()
const partnershipStore = useCmsPartnershipStore()

const isDownloadingDocument = (documentId: string) =>
  partnershipStore.downloadingDocumentId === documentId

const handleDownloadDocumentFile = async (
  documentId: string,
  fileName?: string | null,
  documentType?: string
) => {
  if (!props.detail) return
  try {
    await partnershipStore.downloadDocumentFile(
      props.detail.id,
      documentId,
      fileName || `dokumen-${documentType?.toLowerCase() || 'partnership'}.pdf`
    )
  } catch (error) {
    const message = error instanceof Error ? error.message : 'Gagal mengunduh file dokumen.'
    toast.add({
      title: 'Gagal mengunduh dokumen',
      description: message,
      color: 'error'
    })
  }
}

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'edit', detail: PartnershipDetailData): void
}>()

const activeTab = ref<ModalTab>('overview')

watch(
  () => [props.open, props.detail?.id],
  () => {
    activeTab.value = 'overview'
  }
)

const partnerTypeName = computed(() => props.detail?.partner_identity.partner_type.name || '')
const partnerCategoryName = computed(
  () => props.detail?.partner_identity.partner_category.name || ''
)
const registerStatus = computed(() => props.detail?.partnership_status.register_status || '')

const isEmpty = (val?: string | null) => !val || val.trim() === ''

const isInitiativeVisible = computed(() => showInitiativesSection(partnerTypeName.value))
const isSecondaryVisible = computed(() => showSecondaryContact(partnerTypeName.value))
const isPrimaryReq = computed(() =>
  isPrimaryContactRequired(partnerTypeName.value, registerStatus.value)
)

const tabs = computed(() => {
  const list: Array<{ key: ModalTab; label: string }> = [
    { key: 'overview', label: 'Overview' },
    { key: 'contract', label: 'Contract & Legal' }
  ]
  if (isInitiativeVisible.value) {
    list.push({ key: 'initiatives', label: 'Initiatives' })
  }
  list.push({ key: 'contacts', label: 'Contacts & Docs' })
  return list
})

const latestPeriod = computed(() => props.detail?.contract.periods[0] ?? null)

const formatDate = (value?: string | null) => {
  if (!value) return '-'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: '2-digit',
    year: 'numeric'
  }).format(date)
}

const formatFileSize = (bytes?: number | null) => {
  if (!bytes || bytes <= 0) return null
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

const formatContractType = (value?: string | null) => {
  if (!value) return '-'
  if (value === 'NEW') return 'New'
  if (value === 'RENEWAL') return 'Renewal'
  return value
}

const formatExclusivity = (value?: string | null) => {
  if (!value) return '-'
  if (value === 'EXCLUSIVE') return 'Eksklusif'
  if (value === 'NON_EXCLUSIVE') return 'Non-eksklusif'
  if (value === 'PROJECT_BASED_EXCLUSIVITY') return 'Project-based Exclusivity'
  return value
}

const normalizeUrl = (url?: string | null) => {
  if (!url) return '#'
  return /^https?:\/\//i.test(url) ? url : `https://${url}`
}

const ndaDoc = computed(
  () => props.detail?.contract.documents.find((d) => d.document_type === 'NDA') ?? null
)
const pksDoc = computed(
  () => props.detail?.contract.documents.find((d) => d.document_type === 'PKS') ?? null
)

const isDocMissing = (doc: { file_url: string | null; file_name: string | null } | null) =>
  !doc || (isEmpty(doc.file_url) && isEmpty(doc.file_name))

const allNotes = computed(() => {
  const docs = props.detail?.contract.documents ?? []
  return docs
    .filter((d) => !isEmpty(d.notes))
    .map((d) => ({ type: d.document_type, note: d.notes as string }))
})

const isComplete = computed(() => props.detail?.completion_status?.status === 'COMPLETE')
const showSection = (tab: Exclude<ModalTab, 'overview'>) =>
  activeTab.value === 'overview' || activeTab.value === tab

const incompleteBoxClass =
  'rounded-lg border border-rose-200 bg-rose-50/90 px-3 py-2.5 text-rose-700'
</script>

<template>
  <div
    v-if="open"
    class="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-slate-950/60 p-3 font-sans backdrop-blur-sm sm:p-5"
    @click.self="emit('close')"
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
              PARTNERSHIP DETAIL
            </p>
            <h3 class="mt-0.5 truncate text-xl font-bold tracking-tight text-white">
              {{
                detail?.partner_identity.company_legal_name ||
                detail?.partner_identity.company_brand ||
                'Partnership Detail'
              }}
            </h3>

            <!-- Badges -->
            <div v-if="detail" class="mt-2.5 flex flex-wrap items-center gap-2">
              <span
                v-if="partnerCategoryName"
                class="inline-flex items-center gap-1 rounded-full border border-white/20 bg-white/10 px-2.5 py-0.5 text-[11px] font-medium text-blue-50"
              >
                <UIcon name="i-lucide-layers" class="h-3 w-3" />
                {{ partnerCategoryName }}
              </span>
              <span
                v-if="partnerTypeName"
                class="inline-flex items-center gap-1 rounded-full border border-white/20 bg-white/10 px-2.5 py-0.5 text-[11px] font-medium text-blue-50"
              >
                <UIcon name="i-lucide-tag" class="h-3 w-3" />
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
              <span
                v-if="latestPeriod?.contract_type"
                class="inline-flex items-center rounded-full border border-white/20 bg-white/10 px-2.5 py-0.5 text-[11px] font-medium text-blue-50"
              >
                {{ formatContractType(latestPeriod.contract_type) }}
              </span>
            </div>
          </div>

          <button
            type="button"
            class="inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-blue-100/80 transition-colors hover:bg-white/10 hover:text-white cursor-pointer"
            aria-label="Close modal"
            @click="emit('close')"
          >
            <UIcon name="i-lucide-x" class="h-4 w-4" />
          </button>
        </div>

        <!-- Summary Glass Cards -->
        <div
          v-if="detail && !isLoading"
          class="mt-4 grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-4"
        >
          <div class="rounded-xl border border-white/15 bg-white/10 px-3.5 py-2.5 backdrop-blur-sm">
            <p class="text-[10px] font-medium text-blue-200/80">Jenis / Tipe Partner</p>
            <p class="mt-0.5 truncate text-xs font-semibold text-white">
              {{ partnerCategoryName }} - {{ partnerTypeName }}
            </p>
          </div>
          <div class="rounded-xl border border-white/15 bg-white/10 px-3.5 py-2.5 backdrop-blur-sm">
            <p class="text-[10px] font-medium text-blue-200/80">Contract Period</p>
            <p class="mt-0.5 truncate text-xs font-semibold text-white">
              <template v-if="latestPeriod">
                {{ formatDate(latestPeriod.start_date) }} – {{ formatDate(latestPeriod.end_date) }}
              </template>
              <template v-else>Belum diisi</template>
            </p>
          </div>
          <div class="rounded-xl border border-white/15 bg-white/10 px-3.5 py-2.5 backdrop-blur-sm">
            <p class="text-[10px] font-medium text-blue-200/80">Exclusivity</p>
            <p class="mt-0.5 truncate text-xs font-semibold text-white">
              {{ formatExclusivity(latestPeriod?.exclusivity_status) }}
            </p>
          </div>
          <div class="rounded-xl border border-white/15 bg-white/10 px-3.5 py-2.5 backdrop-blur-sm">
            <p class="text-[10px] font-medium text-blue-200/80">Register Status</p>
            <p class="mt-0.5 truncate text-xs font-semibold text-white">
              {{ registerStatus || '-' }}
            </p>
          </div>
        </div>
      </div>

      <!-- Tabs Bar -->
      <div
        v-if="detail && !isLoading"
        class="flex items-center gap-6 border-b border-slate-200 bg-white px-6"
      >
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
      <div class="flex-1 overflow-y-auto bg-slate-50/70 p-6 space-y-4">
        <!-- Loading State -->
        <div v-if="isLoading" class="flex flex-col items-center justify-center gap-2.5 py-16">
          <UIcon name="i-lucide-loader-2" class="h-7 w-7 animate-spin text-blue-600" />
          <p class="text-xs font-medium text-slate-500">Loading partnership detail...</p>
        </div>

        <template v-else-if="detail">
          <!-- 1. Basic Info -->
          <section
            v-if="activeTab === 'overview'"
            class="rounded-xl border border-slate-200 bg-white p-5 shadow-xs"
          >
            <div class="mb-4 flex items-center gap-2">
              <span class="h-4 w-1 rounded-full bg-blue-600" />
              <UIcon name="i-lucide-folder" class="h-4 w-4 text-slate-500" />
              <h4 class="text-sm font-bold text-slate-900">Basic Info</h4>
            </div>

            <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                  Company Brand
                </p>
                <p class="mt-0.5 text-sm font-medium text-slate-800">
                  {{ detail.partner_identity.company_brand || '-' }}
                </p>
              </div>
              <div>
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                  Company Legal Name
                </p>
                <p class="mt-0.5 text-sm font-medium text-slate-800">
                  {{ detail.partner_identity.company_legal_name || '-' }}
                </p>
              </div>

              <!-- Business Description (all except Technology Distributor) -->
              <div
                v-if="showBusinessDescription(partnerTypeName)"
                class="sm:col-span-2"
                :class="
                  isEmpty(detail.partner_identity.business_description) ? incompleteBoxClass : ''
                "
              >
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                  Business Description
                </p>
                <p
                  v-if="!isEmpty(detail.partner_identity.business_description)"
                  class="mt-0.5 text-sm text-slate-700"
                >
                  {{ detail.partner_identity.business_description }}
                </p>
                <p v-else class="mt-1 flex items-center gap-1.5 text-xs font-medium text-rose-600">
                  <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0" />
                  Data masih kosong, harap lengkapi Business Description.
                </p>
              </div>

              <!-- Core Solution Category (Technology Partner & Implementation Partner) -->
              <div
                v-if="showCoreSolutionCategory(partnerTypeName)"
                class="sm:col-span-2"
                :class="
                  isEmpty(detail.partner_identity.core_solution_category) ? incompleteBoxClass : ''
                "
              >
                <div class="flex items-center gap-2">
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Core Solution Category
                  </p>
                  <span
                    class="rounded-full bg-blue-50 px-2 py-0.5 text-[10px] font-semibold text-blue-700"
                  >
                    Tech &amp; Implementation
                  </span>
                </div>
                <p
                  v-if="!isEmpty(detail.partner_identity.core_solution_category)"
                  class="mt-0.5 text-sm text-slate-700"
                >
                  {{ detail.partner_identity.core_solution_category }}
                </p>
                <p v-else class="mt-1 flex items-center gap-1.5 text-xs font-medium text-rose-600">
                  <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0" />
                  Data masih kosong, harap lengkapi Core Solution Category.
                </p>
              </div>

              <!-- Product (Technology Distributor only) -->
              <div
                v-if="showProductDescription(partnerTypeName)"
                class="sm:col-span-2"
                :class="isEmpty(detail.partner_identity.product) ? incompleteBoxClass : ''"
              >
                <div class="flex items-center gap-2">
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Product
                  </p>
                  <span
                    class="rounded-full bg-blue-50 px-2 py-0.5 text-[10px] font-semibold text-blue-700"
                  >
                    Tech Distributor Only
                  </span>
                </div>
                <p
                  v-if="!isEmpty(detail.partner_identity.product)"
                  class="mt-0.5 text-sm text-slate-700"
                >
                  {{ detail.partner_identity.product }}
                </p>
                <p v-else class="mt-1 flex items-center gap-1.5 text-xs font-medium text-rose-600">
                  <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0" />
                  Data masih kosong, harap lengkapi Product.
                </p>
              </div>

              <!-- City -->
              <div :class="isEmpty(detail.partner_identity.city) ? incompleteBoxClass : ''">
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">City</p>
                <p
                  v-if="!isEmpty(detail.partner_identity.city)"
                  class="mt-0.5 text-sm text-slate-800"
                >
                  {{ detail.partner_identity.city }}
                </p>
                <p v-else class="mt-1 flex items-center gap-1.5 text-xs font-medium text-rose-600">
                  <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0" />
                  Data masih kosong, harap lengkapi City.
                </p>
              </div>

              <!-- Country -->
              <div :class="isEmpty(detail.partner_identity.country) ? incompleteBoxClass : ''">
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                  Country
                </p>
                <p
                  v-if="!isEmpty(detail.partner_identity.country)"
                  class="mt-0.5 text-sm text-slate-800"
                >
                  {{ detail.partner_identity.country }}
                </p>
                <p v-else class="mt-1 flex items-center gap-1.5 text-xs font-medium text-rose-600">
                  <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0" />
                  Data masih kosong, harap lengkapi Country.
                </p>
              </div>

              <!-- Website -->
              <div :class="isEmpty(detail.partner_identity.website) ? incompleteBoxClass : ''">
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                  Website
                </p>
                <a
                  v-if="!isEmpty(detail.partner_identity.website)"
                  :href="normalizeUrl(detail.partner_identity.website)"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="mt-0.5 inline-flex items-center gap-1 text-sm font-medium text-blue-600 hover:underline"
                >
                  {{ detail.partner_identity.website }}
                  <UIcon name="i-lucide-external-link" class="h-3.5 w-3.5" />
                </a>
                <p v-else class="mt-1 flex items-center gap-1.5 text-xs font-medium text-rose-600">
                  <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0" />
                  Data masih kosong, harap lengkapi Website.
                </p>
              </div>

              <!-- Partner Label (Technology Partner only) -->
              <div
                v-if="showPartnerLabel(partnerTypeName)"
                :class="isEmpty(detail.partner_identity.partner_label) ? incompleteBoxClass : ''"
              >
                <div class="flex items-center gap-2">
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Partner Label
                  </p>
                  <span
                    class="rounded-full bg-blue-50 px-2 py-0.5 text-[10px] font-semibold text-blue-700"
                  >
                    Tech Partner Only
                  </span>
                </div>
                <p
                  v-if="!isEmpty(detail.partner_identity.partner_label)"
                  class="mt-0.5 text-sm font-medium text-slate-800"
                >
                  {{ detail.partner_identity.partner_label }}
                </p>
                <p v-else class="mt-1 flex items-center gap-1.5 text-xs font-medium text-rose-600">
                  <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0" />
                  Data masih kosong, harap lengkapi Partner Label.
                </p>
              </div>

              <!-- Register Status -->
              <div>
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                  Register Status
                </p>
                <span
                  class="mt-1 inline-flex items-center rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-700"
                >
                  {{ registerStatus || '-' }}
                </span>
              </div>
            </div>
          </section>

          <!-- 2. Contract & Legal -->
          <section
            v-if="showSection('contract')"
            class="rounded-xl border border-slate-200 bg-white p-5 shadow-xs"
          >
            <div class="mb-4 flex items-center gap-2">
              <span class="h-4 w-1 rounded-full bg-blue-600" />
              <UIcon name="i-lucide-file-signature" class="h-4 w-4 text-slate-500" />
              <h4 class="text-sm font-bold text-slate-900">Contract &amp; Legal</h4>
            </div>

            <!-- Contract Periods -->
            <div v-if="detail.contract.periods.length" class="space-y-3">
              <div
                v-for="period in detail.contract.periods"
                :key="period.id"
                class="grid grid-cols-1 gap-4 rounded-lg border border-slate-100 bg-slate-50/60 p-4 sm:grid-cols-2"
              >
                <div>
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Start Date
                  </p>
                  <p class="mt-0.5 text-sm font-medium text-slate-800">
                    {{ formatDate(period.start_date) }}
                  </p>
                </div>
                <div>
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    End Date
                  </p>
                  <p class="mt-0.5 text-sm font-medium text-slate-800">
                    {{ formatDate(period.end_date) }}
                  </p>
                </div>
                <div>
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    New / Renewal
                  </p>
                  <p class="mt-0.5 text-sm font-medium text-slate-800">
                    {{ formatContractType(period.contract_type) }}
                  </p>
                </div>
                <div>
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Exclusivity Status
                  </p>
                  <p class="mt-0.5 text-sm font-medium text-slate-800">
                    {{ formatExclusivity(period.exclusivity_status) }}
                  </p>
                </div>
              </div>
            </div>
            <div v-else :class="incompleteBoxClass">
              <p class="text-xs font-bold uppercase tracking-wide text-rose-700">
                Contract Period Belum Lengkap
              </p>
              <p class="mt-1 flex items-center gap-1.5 text-xs font-medium text-rose-600">
                <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0" />
                Data masih kosong, harap lengkapi periode kontrak.
              </p>
            </div>

            <!-- NDA & PKS Status Rows -->
            <div class="mt-4 space-y-2.5">
              <!-- NDA -->
              <div
                v-if="!isDocMissing(ndaDoc)"
                class="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-200 bg-white px-3.5 py-2.5"
              >
                <div class="flex flex-wrap items-center gap-2.5">
                  <span class="text-xs font-bold uppercase text-slate-700">NDA</span>
                  <span
                    class="rounded-full bg-emerald-50 px-2 py-0.5 text-[11px] font-semibold text-emerald-700"
                  >
                    Yes
                  </span>
                  <a
                    v-if="ndaDoc?.file_url"
                    :href="normalizeUrl(ndaDoc.file_url)"
                    target="_blank"
                    rel="noopener noreferrer"
                    class="inline-flex items-center gap-1 text-xs font-medium text-blue-600 hover:underline"
                  >
                    <UIcon name="i-lucide-link" class="h-3.5 w-3.5" />
                    Tautan Dokumen NDA
                  </a>
                </div>
                <span
                  v-if="ndaDoc?.file_name"
                  class="inline-flex items-center gap-1.5 rounded-md border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-700"
                >
                  <UIcon name="i-lucide-file-text" class="h-3.5 w-3.5 text-rose-500" />
                  {{ ndaDoc.file_name }}
                </span>
              </div>
              <div v-else :class="incompleteBoxClass">
                <div class="flex items-start gap-2.5">
                  <div class="flex flex-col items-start gap-1">
                    <span class="text-[11px] font-bold uppercase text-rose-700">NDA</span>
                    <span
                      class="rounded-full bg-rose-100 px-2 py-0.5 text-[10px] font-semibold text-rose-700"
                    >
                      Kosong
                    </span>
                  </div>
                  <div class="min-w-0">
                    <p class="text-[10px] font-bold uppercase tracking-wide text-rose-600">
                      Dokumen Belum Lengkap
                    </p>
                    <p class="mt-0.5 flex items-center gap-1.5 text-xs font-medium text-rose-700">
                      <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0" />
                      Data masih kosong, harap lengkapi data (link atau file NDA).
                    </p>
                  </div>
                </div>
              </div>

              <!-- PKS -->
              <div
                v-if="!isDocMissing(pksDoc)"
                class="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-200 bg-white px-3.5 py-2.5"
              >
                <div class="flex flex-wrap items-center gap-2.5">
                  <span class="text-xs font-bold uppercase text-slate-700">PKS</span>
                  <span
                    class="rounded-full bg-emerald-50 px-2 py-0.5 text-[11px] font-semibold text-emerald-700"
                  >
                    Yes
                  </span>
                  <a
                    v-if="pksDoc?.file_url"
                    :href="normalizeUrl(pksDoc.file_url)"
                    target="_blank"
                    rel="noopener noreferrer"
                    class="inline-flex items-center gap-1 text-xs font-medium text-blue-600 hover:underline"
                  >
                    <UIcon name="i-lucide-link" class="h-3.5 w-3.5" />
                    Tautan Dokumen PKS
                  </a>
                </div>
                <span
                  v-if="pksDoc?.file_name"
                  class="inline-flex items-center gap-1.5 rounded-md border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-700"
                >
                  <UIcon name="i-lucide-file-text" class="h-3.5 w-3.5 text-rose-500" />
                  {{ pksDoc.file_name }}
                </span>
              </div>
              <div v-else :class="incompleteBoxClass">
                <div class="flex items-start gap-2.5">
                  <div class="flex flex-col items-start gap-1">
                    <span class="text-[11px] font-bold uppercase text-rose-700">PKS</span>
                    <span
                      class="rounded-full bg-rose-100 px-2 py-0.5 text-[10px] font-semibold text-rose-700"
                    >
                      Kosong
                    </span>
                  </div>
                  <div class="min-w-0">
                    <p class="text-[10px] font-bold uppercase tracking-wide text-rose-600">
                      Dokumen Belum Lengkap
                    </p>
                    <p class="mt-0.5 flex items-center gap-1.5 text-xs font-medium text-rose-700">
                      <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0" />
                      Data masih kosong, harap lengkapi data (link atau file PKS).
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </section>

          <!-- 3. Initiatives (Reseller & Implementation Only) -->
          <section
            v-if="isInitiativeVisible && showSection('initiatives')"
            class="rounded-xl border border-slate-200 bg-white p-5 shadow-xs"
          >
            <div class="mb-4 flex items-center gap-2">
              <span class="h-4 w-1 rounded-full bg-blue-600" />
              <UIcon name="i-lucide-pin" class="h-4 w-4 text-slate-500" />
              <h4 class="text-sm font-bold text-slate-900">Initiatives</h4>
              <span
                class="rounded-full bg-blue-50 px-2 py-0.5 text-[10px] font-semibold text-blue-700"
              >
                Reseller &amp; Implementation Only
              </span>
            </div>

            <div v-if="detail.initiatives.length" class="space-y-3">
              <div
                v-for="init in detail.initiatives"
                :key="init.id"
                class="grid grid-cols-1 gap-4 rounded-lg border border-slate-100 bg-slate-50/60 p-4 sm:grid-cols-2"
              >
                <div>
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Project Name
                  </p>
                  <p class="mt-0.5 text-sm font-medium text-slate-800">
                    {{ init.project.project_name }}
                  </p>
                  <p v-if="init.project.project_code" class="text-[11px] text-slate-400">
                    {{ init.project.project_code }}
                  </p>
                </div>
                <div>
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Produk Bangunindo
                  </p>
                  <div class="mt-1 flex flex-wrap gap-1.5">
                    <span
                      v-if="init.product?.product_name"
                      class="rounded-full border border-blue-200 bg-blue-50 px-2.5 py-0.5 text-xs font-semibold text-blue-700"
                    >
                      {{ init.product.product_name }}
                    </span>
                    <span v-else class="text-xs text-slate-400">-</span>
                  </div>
                </div>
                <div>
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    End User
                  </p>
                  <p class="mt-0.5 text-sm font-medium text-slate-800">
                    {{ init.end_user.customer_name }}
                  </p>
                </div>
                <div>
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Contract Lead
                  </p>
                  <p class="mt-0.5 text-sm font-medium text-slate-800">
                    {{ init.contract_lead }}
                  </p>
                </div>
              </div>
            </div>
            <div v-else :class="incompleteBoxClass">
              <p class="text-xs font-bold uppercase tracking-wide text-rose-700">
                Initiatives Belum Lengkap
              </p>
              <p class="mt-1 flex items-center gap-1.5 text-xs font-medium text-rose-600">
                <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0" />
                Tipe partner ini wajib memiliki minimal 1 data initiative.
              </p>
            </div>
          </section>

          <!-- 4. Primary & Secondary Contact -->
          <div
            v-if="showSection('contacts')"
            class="grid grid-cols-1 gap-4"
            :class="isSecondaryVisible ? 'lg:grid-cols-2' : ''"
          >
            <!-- Primary Contact -->
            <section class="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <div class="mb-4 flex items-center gap-2">
                <span class="h-4 w-1 rounded-full bg-blue-600" />
                <UIcon name="i-lucide-mail" class="h-4 w-4 text-slate-500" />
                <h4 class="text-sm font-bold text-slate-900">
                  {{ getPrimaryContactLabel(partnerTypeName) }}
                </h4>
              </div>

              <div v-if="detail.contacts.primary" class="grid grid-cols-1 gap-3.5 sm:grid-cols-2">
                <div>
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Name
                  </p>
                  <p class="mt-0.5 text-sm font-medium text-slate-800">
                    {{ detail.contacts.primary.name || '-' }}
                  </p>
                </div>
                <div>
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Honorific / Salutation
                  </p>
                  <p class="mt-0.5 text-sm font-medium text-slate-800">
                    {{ detail.contacts.primary.honorific || '-' }}
                  </p>
                </div>
                <div class="sm:col-span-2">
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Position
                  </p>
                  <p class="mt-0.5 text-sm text-slate-700">
                    {{ detail.contacts.primary.position || '-' }}
                  </p>
                </div>
                <div class="sm:col-span-2">
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Phone Number
                  </p>
                  <p class="mt-0.5 text-sm text-slate-700">
                    {{ detail.contacts.primary.phone_number || '-' }}
                  </p>
                </div>
                <div class="sm:col-span-2">
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Email
                  </p>
                  <p class="mt-0.5 text-sm text-slate-700">
                    {{ detail.contacts.primary.email || '-' }}
                  </p>
                </div>
              </div>

              <div v-else-if="isPrimaryReq" :class="incompleteBoxClass">
                <p class="text-xs font-bold uppercase tracking-wide text-rose-700">
                  Primary Contact Belum Lengkap
                </p>
                <p class="mt-1 flex items-center gap-1.5 text-xs font-medium text-rose-600">
                  <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0" />
                  Data kontak utama masih kosong, harap lengkapi.
                </p>
              </div>
              <p v-else class="text-xs text-slate-400">
                Opsional untuk Technology Partner dengan status Partner With Distributor.
              </p>
            </section>

            <!-- Secondary Contact (hidden for Technology Distributor) -->
            <section
              v-if="isSecondaryVisible"
              class="rounded-xl border border-slate-200 bg-white p-5 shadow-xs"
            >
              <div class="mb-4 flex items-center gap-2">
                <span class="h-4 w-1 rounded-full bg-blue-600" />
                <UIcon name="i-lucide-users" class="h-4 w-4 text-slate-500" />
                <h4 class="text-sm font-bold text-slate-900">
                  {{ getSecondaryContactLabel(partnerTypeName) }}
                </h4>
              </div>

              <div v-if="detail.contacts.secondary" class="grid grid-cols-1 gap-3.5 sm:grid-cols-2">
                <div>
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Name
                  </p>
                  <p class="mt-0.5 text-sm font-medium text-slate-800">
                    {{ detail.contacts.secondary.name || '-' }}
                  </p>
                </div>
                <div>
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Honorific / Salutation
                  </p>
                  <p class="mt-0.5 text-sm font-medium text-slate-800">
                    {{ detail.contacts.secondary.honorific || '-' }}
                  </p>
                </div>
                <div v-if="showSecondaryCompanyName(partnerTypeName)" class="sm:col-span-2">
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Company Name
                  </p>
                  <p class="mt-0.5 text-sm text-slate-700">
                    {{ detail.contacts.secondary.company_name || '-' }}
                  </p>
                </div>
                <div class="sm:col-span-2">
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Position
                  </p>
                  <p class="mt-0.5 text-sm text-slate-700">
                    {{ detail.contacts.secondary.position || '-' }}
                  </p>
                </div>
                <div class="sm:col-span-2">
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Phone Number
                  </p>
                  <p class="mt-0.5 text-sm text-slate-700">
                    {{ detail.contacts.secondary.phone_number || '-' }}
                  </p>
                </div>
                <div class="sm:col-span-2">
                  <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                    Email
                  </p>
                  <p class="mt-0.5 text-sm text-slate-700">
                    {{ detail.contacts.secondary.email || '-' }}
                  </p>
                </div>
              </div>

              <div v-else :class="incompleteBoxClass">
                <p class="text-xs font-bold uppercase tracking-wide text-rose-700">
                  Secondary Contact Belum Lengkap
                </p>
                <p class="mt-1 flex items-center gap-1.5 text-xs font-medium text-rose-600">
                  <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0" />
                  Data kontak sekunder masih kosong, harap lengkapi.
                </p>
              </div>
            </section>
          </div>

          <!-- 5. Documents & Resources -->
          <section
            v-if="showSection('contacts')"
            class="rounded-xl border border-slate-200 bg-white p-5 shadow-xs"
          >
            <div class="mb-4 flex items-center gap-2">
              <span class="h-4 w-1 rounded-full bg-blue-600" />
              <UIcon name="i-lucide-paperclip" class="h-4 w-4 text-slate-500" />
              <h4 class="text-sm font-bold text-slate-900">Documents &amp; Resources</h4>
            </div>

            <!-- Folder Link & Resources Notes -->
            <div
              v-if="!isEmpty(detail.resources.folder_link) || !isEmpty(detail.resources.notes)"
              class="space-y-2.5 rounded-lg border border-slate-200 bg-slate-50/60 px-4 py-3"
            >
              <div class="flex flex-wrap items-center justify-between gap-3">
                <div class="flex min-w-0 items-center gap-3">
                  <div
                    class="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-blue-200 bg-blue-50 text-blue-600"
                  >
                    <UIcon name="i-lucide-folder-open" class="h-4 w-4" />
                  </div>
                  <div class="min-w-0">
                    <p class="truncate text-xs font-semibold text-slate-800">Folder Link</p>
                    <p class="truncate text-[11px] text-slate-500">
                      {{ detail.resources.folder_link || '-' }}
                    </p>
                  </div>
                </div>
                <a
                  v-if="!isEmpty(detail.resources.folder_link)"
                  :href="normalizeUrl(detail.resources.folder_link)"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 transition-colors hover:bg-slate-50"
                >
                  <UIcon name="i-lucide-external-link" class="h-3.5 w-3.5" />
                  Open Link
                </a>
              </div>

              <!-- Resources Notes -->
              <div
                v-if="!isEmpty(detail.resources.notes)"
                class="rounded-md border border-slate-200/80 bg-white px-3 py-2"
              >
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                  Resources Notes
                </p>
                <p class="mt-0.5 text-xs text-slate-700 whitespace-pre-line">
                  {{ detail.resources.notes }}
                </p>
              </div>
            </div>
            <div v-else :class="incompleteBoxClass">
              <p class="text-xs font-bold uppercase tracking-wide text-rose-700">
                Folder Link Belum Lengkap
              </p>
              <p class="mt-1 flex items-center gap-1.5 text-xs font-medium text-rose-600">
                <UIcon name="i-lucide-alert-triangle" class="h-3.5 w-3.5 shrink-0" />
                Tautan folder dokumen belum diisi, harap lengkapi.
              </p>
            </div>

            <!-- Uploaded Documents List -->
            <div
              v-if="detail.contract.documents.some((d) => d.file_name || d.file_url)"
              class="mt-3 space-y-2"
            >
              <div
                v-for="doc in detail.contract.documents.filter((d) => d.file_name || d.file_url)"
                :key="doc.id || doc.document_type"
                class="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 bg-white px-4 py-3"
              >
                <div class="flex min-w-0 items-center gap-3">
                  <div
                    class="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-rose-200 bg-rose-50 text-rose-600"
                  >
                    <UIcon name="i-lucide-file-text" class="h-4 w-4" />
                  </div>
                  <div class="min-w-0">
                    <p class="truncate text-xs font-semibold text-slate-800">
                      {{ doc.file_name || `${doc.document_type} Document` }}
                    </p>
                    <p class="text-[11px] text-slate-500">
                      {{ doc.document_type }}
                      <template v-if="formatFileSize(doc.file_size)">
                        • {{ formatFileSize(doc.file_size) }}
                      </template>
                    </p>
                    <!-- Document Notes -->
                    <p v-if="!isEmpty(doc.notes)" class="mt-1 text-[11px] text-slate-600">
                      <span class="font-semibold text-slate-700">Notes:</span>
                      {{ doc.notes }}
                    </p>
                  </div>
                </div>
                <!-- Ada file (dengan atau tanpa link) -> Download -->
                <button
                  v-if="doc.id && doc.file_name"
                  type="button"
                  class="inline-flex h-8 items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 transition-colors hover:bg-blue-50 hover:text-blue-600 disabled:opacity-50 cursor-pointer"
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
                  Download
                </button>

                <!-- Tidak ada file, hanya link -> Open Link -->
                <a
                  v-else-if="doc.file_url"
                  :href="normalizeUrl(doc.file_url)"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="inline-flex h-8 items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 transition-colors hover:bg-slate-50"
                >
                  <UIcon name="i-lucide-external-link" class="h-3.5 w-3.5" />
                  Open Link
                </a>
              </div>
            </div>
          </section>
        </template>
      </div>

      <!-- Footer -->
      <div
        class="flex items-center justify-end gap-2.5 border-t border-slate-200 bg-white px-6 py-3.5"
      >
        <button
          type="button"
          class="rounded-lg border border-slate-200 bg-white px-4 py-2 text-xs font-semibold text-slate-700 transition-colors hover:bg-slate-50 cursor-pointer"
          @click="emit('close')"
        >
          Close
        </button>
        <button
          v-if="detail"
          type="button"
          class="rounded-lg bg-blue-600 px-4 py-2 text-xs font-semibold text-white transition-colors hover:bg-blue-700 cursor-pointer"
          @click="emit('edit', detail)"
        >
          Edit Data
        </button>
      </div>
    </div>
  </div>
</template>
