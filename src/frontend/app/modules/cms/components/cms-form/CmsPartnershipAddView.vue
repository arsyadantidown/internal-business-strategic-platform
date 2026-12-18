<script setup lang="ts">
import { computed, nextTick, onMounted, reactive, ref, watch } from 'vue'
import type { CmsContentSaveAction, CmsFormErrors } from '../../types/cms.types'
import {
  cmsContractLeadOptions,
  cmsExclusivityStatusOptions,
  cmsNewRenewalOptions,
  cmsYesNoOptions
} from '../../data/partnership.data'
import { cmsControlClass, cmsControlStateClass } from '../../utils/cmsForm'
import { scrollCmsSectionIntoView } from '../../utils/cmsScroll'
import { useCmsPartnershipAdd } from '../../composables/useCmsPartnershipAdd'
import CmsDocumentationStatusCard from './CmsDocumentationStatusCard.vue'
import CmsFormField from './CmsFormField.vue'
import CmsFormSection from './CmsFormSection.vue'
import CmsProductPicker from './CmsProductPicker.vue'
import CmsUploadArea from './CmsUploadArea.vue'

const emit = defineEmits<{
  (e: 'back'): void
}>()

const {
  form,
  errors,
  projectOptions,
  customerOptions,
  productOptions,
  isLoadingOptions,
  documentFile,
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
  handleDocument,
  removeDocument,
  submitPartnership,
  partnerCategoryOptions,
  partnerTypeOptions,
  isLoadingCategories,
  projectPage,
  projectTotalPages,
  isLoadingProjects,
  loadProjectOptions,
  endUserOptions,
  isLoadingCustomers
} = useCmsPartnershipAdd()

const ndaFile = ref<File | null>(null)
const pksFile = ref<File | null>(null)

const handleAgreementFileChange = (event: Event, type: 'nda' | 'pks') => {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0] ?? null
  if (type === 'nda') {
    ndaFile.value = file
  } else {
    pksFile.value = file
  }
}

const sectionLinks = [
  { id: 'partner-classification', label: 'Partner Classification', icon: 'i-lucide-tags' },
  { id: 'basic-info', label: 'Basic Info', icon: 'i-lucide-info' },
  { id: 'contract', label: 'Contract', icon: 'i-lucide-scroll' },
  { id: 'initiatives', label: 'Initiatives', icon: 'i-lucide-lightbulb' },
  { id: 'contact', label: 'Contact', icon: 'i-lucide-users' },
  { id: 'documents', label: 'Documents', icon: 'i-lucide-paperclip' }
]

const visibleSectionLinks = computed(() =>
  sectionLinks.filter((section) => section.id !== 'initiatives' || showInitiatives.value)
)

const openSections = reactive<Record<string, boolean>>(
  Object.fromEntries(
    sectionLinks.map((section) => [section.id, section.id === 'partner-classification'])
  )
)

const activeSection = ref(sectionLinks[0]?.id ?? 'partner-classification')

watch(showInitiatives, (visible) => {
  if (!visible && activeSection.value === 'initiatives') {
    activeSection.value = 'contract'
  }
})

const scrollToSection = (id: string) => {
  activeSection.value = id
  openSections[id] = true
  scrollCmsSectionIntoView(id)
}

const errorSectionMap: Record<string, string> = {
  partnerCategory: 'partner-classification',
  partnerType: 'partner-classification',
  companyBrand: 'basic-info',
  companyLegalName: 'basic-info',
  businessDescription: 'basic-info',
  productDescription: 'basic-info',
  coreSolutionCategory: 'basic-info',
  partnerLabel: 'basic-info',
  startDate: 'contract',
  endDate: 'contract',
  ndaLink: 'contract',
  pksLink: 'contract',
  primaryName: 'contact',
  primaryPhone: 'contact',
  primaryEmail: 'contact'
}

const errorFieldMap: Record<string, string> = {
  partnerCategory: 'add-partnership-category',
  partnerType: 'add-partnership-type',
  companyBrand: 'add-partnership-brand',
  companyLegalName: 'add-partnership-legal-name',
  endDate: 'add-partnership-end-date',
  ndaLink: 'add-partnership-nda-link',
  pksLink: 'add-partnership-pks-link',
  primaryName: 'add-partnership-primary-name',
  primaryPhone: 'add-partnership-primary-phone',
  primaryEmail: 'add-partnership-primary-email'
}

const focusFirstError = async (nextErrors: CmsFormErrors) => {
  const errorFields = Object.keys(nextErrors)
  if (!errorFields.length) return

  const sectionIds = new Set(
    errorFields.map((field) => errorSectionMap[field]).filter((id): id is string => Boolean(id))
  )

  sectionIds.forEach((id) => {
    if (id in openSections) openSections[id] = true
  })

  const firstField = errorFields.find((field) => errorFieldMap[field])
  if (!firstField) return

  const targetId = errorFieldMap[firstField]
  if (!targetId) return

  const firstSectionId = errorSectionMap[firstField] ?? ''
  if (firstSectionId && firstSectionId in openSections) openSections[firstSectionId] = true

  await nextTick()
  scrollCmsSectionIntoView(targetId)
}

const handleSubmit = async (action: CmsContentSaveAction) => {
  if (!(await submitPartnership(action))) {
    await focusFirstError(errors.value)
    return
  }

  emit('back')
}

onMounted(() => {
  document.querySelector('main')?.scrollTo({ top: 0 })
})
const onPrimaryPhoneInput = (event: Event) => {
  handlePhoneInput(event, form.primaryContact)
  clearError('primaryPhone')
}
</script>

<template>
  <div class="flex flex-col gap-5 pb-10">
    <header
      class="flex flex-col gap-4 border-b border-slate-200/80 pb-5 lg:flex-row lg:items-start lg:justify-between"
    >
      <div class="min-w-0">
        <nav
          class="mb-2 flex flex-wrap items-center gap-1.5 text-[11px] font-medium text-slate-400"
        >
          <span>Content Management</span>
          <UIcon name="i-lucide-chevron-right" class="h-3 w-3 shrink-0" />
          <button
            type="button"
            class="rounded-sm transition-colors hover:text-slate-700 focus:outline-none focus:ring-2 focus:ring-blue-500/30 cursor-pointer"
            @click="emit('back')"
          >
            Partnership Content
          </button>
          <UIcon name="i-lucide-chevron-right" class="h-3 w-3 shrink-0" />
          <span class="font-semibold text-slate-700">Add Partnership</span>
        </nav>

        <h1 class="text-2xl font-bold leading-8 tracking-tight text-slate-900">
          Add Partnership Content
        </h1>
        <p class="mt-1 max-w-2xl text-xs leading-5 text-slate-500">
          Create a new partnership content with classification, contract, contacts, and supporting
          documents.
        </p>
      </div>

      <div class="flex flex-wrap items-center gap-2 lg:shrink-0 lg:justify-end">
        <button
          type="button"
          class="inline-flex h-9 items-center justify-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3.5 text-xs font-semibold text-slate-600 shadow-xs transition-all hover:bg-slate-50 active:scale-95 cursor-pointer"
          @click="emit('back')"
        >
          Cancel
        </button>

        <button
          type="button"
          class="inline-flex h-9 items-center justify-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3.5 text-xs font-semibold text-slate-700 shadow-xs transition-all hover:bg-slate-50 active:scale-95 cursor-pointer"
          @click="handleSubmit('draft')"
        >
          <UIcon name="i-lucide-file-pen-line" class="h-3.5 w-3.5" />
          Save as Draft
        </button>

        <button
          type="button"
          class="inline-flex h-9 items-center justify-center gap-1.5 rounded-lg bg-blue-600 px-4 text-xs font-semibold text-white shadow-sm transition-all hover:bg-blue-700 active:scale-95 cursor-pointer"
          @click="handleSubmit('publish')"
        >
          <UIcon name="i-lucide-send" class="h-3.5 w-3.5" />
          Publish Now
        </button>
      </div>
    </header>

    <div class="xl:hidden">
      <div class="overflow-x-auto rounded-xl border border-slate-200/80 bg-white p-1.5 shadow-xs">
        <div class="flex min-w-max items-center gap-1">
          <button
            v-for="section in visibleSectionLinks"
            :key="section.id"
            type="button"
            class="inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-[10px] font-semibold whitespace-nowrap transition-colors cursor-pointer"
            :class="
              activeSection === section.id
                ? 'bg-blue-50 text-blue-700'
                : 'text-slate-500 hover:bg-slate-50 hover:text-slate-700'
            "
            @click="scrollToSection(section.id)"
          >
            <UIcon :name="section.icon" class="h-3.5 w-3.5" />
            {{ section.label }}
          </button>
        </div>
      </div>
    </div>

    <div class="grid grid-cols-1 gap-4 xl:grid-cols-12 xl:items-start">
      <aside class="hidden space-y-3 xl:col-span-2 xl:block xl:sticky xl:top-4 xl:self-start">
        <div class="rounded-xl border border-slate-200/80 bg-white p-2 shadow-xs">
          <p class="px-2 pb-2 pt-1 text-[10px] font-bold uppercase tracking-wider text-slate-400">
            Form Sections
          </p>
          <nav class="space-y-1">
            <button
              v-for="section in visibleSectionLinks"
              :key="section.id"
              type="button"
              class="flex w-full items-start gap-2 rounded-lg px-2 py-2 text-left text-[11px] font-semibold leading-4 transition-colors cursor-pointer"
              :class="
                activeSection === section.id
                  ? 'bg-blue-50 text-blue-700'
                  : 'text-slate-500 hover:bg-slate-50 hover:text-slate-700'
              "
              @click="scrollToSection(section.id)"
            >
              <UIcon :name="section.icon" class="mt-0.5 h-3.5 w-3.5 shrink-0" />
              <span>{{ section.label }}</span>
            </button>
          </nav>
        </div>

        <CmsDocumentationStatusCard :status="documentationStatus" />
      </aside>

      <div class="min-w-0 space-y-4 xl:col-span-10">
        <div id="partner-classification" class="scroll-mt-4">
          <CmsFormSection
            v-model:open="openSections['partner-classification']"
            title="Partner Classification"
            description="Classify the partner before filling in the remaining details."
            icon="i-lucide-tags"
            class="shadow-xs"
            collapsible
          >
            <CmsFormField
              label="Partner Category"
              html-for="add-partnership-category"
              required
              :error="errors.partnerCategory"
            >
              <select
                id="add-partnership-category"
                v-model="form.partnerCategory"
                class="h-9"
                :disabled="isLoadingCategories"
                :class="[cmsControlClass, cmsControlStateClass(Boolean(errors.partnerCategory))]"
                @change="handlePartnerCategoryChange"
              >
                <option value="" disabled>
                  {{ isLoadingCategories ? 'Loading categories...' : 'Select partner category' }}
                </option>
                <option
                  v-for="option in partnerCategoryOptions"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </CmsFormField>

            <CmsFormField
              label="Partner Type"
              html-for="add-partnership-type"
              required
              :error="errors.partnerType"
            >
              <select
                id="add-partnership-type"
                v-model="form.partnerType"
                class="h-9"
                :disabled="!form.partnerCategory || isLoadingCategories"
                :class="[
                  cmsControlClass,
                  cmsControlStateClass(Boolean(errors.partnerType)),
                  !form.partnerCategory ? 'cursor-not-allowed bg-slate-50 text-slate-400' : ''
                ]"
                @change="handlePartnerTypeChange"
              >
                <option value="" disabled>Select partner type</option>
                <option
                  v-for="option in partnerTypeOptions"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </CmsFormField>
          </CmsFormSection>
        </div>

        <div id="basic-info" class="scroll-mt-4">
          <CmsFormSection
            v-model:open="openSections['basic-info']"
            title="Basic Info"
            description="Company identity, description, and registration status."
            icon="i-lucide-info"
            class="shadow-xs"
            collapsible
          >
            <CmsFormField
              label="Company Brand"
              html-for="add-partnership-brand"
              required
              :error="errors.companyBrand"
            >
              <input
                id="add-partnership-brand"
                v-model="form.companyBrand"
                type="text"
                placeholder="e.g. Google Cloud"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(Boolean(errors.companyBrand))]"
                @input="clearError('companyBrand')"
              />
            </CmsFormField>

            <CmsFormField
              label="Company Legal Name"
              html-for="add-partnership-legal-name"
              required
              :error="errors.companyLegalName"
            >
              <input
                id="add-partnership-legal-name"
                v-model="form.companyLegalName"
                type="text"
                placeholder="e.g. PT Google Cloud Indonesia"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(Boolean(errors.companyLegalName))]"
                @input="clearError('companyLegalName')"
              />
            </CmsFormField>

            <CmsFormField
              v-if="showBusinessDescriptionField"
              label="Business Description"
              html-for="add-partnership-business-description"
              full
              :error="errors.businessDescription"
            >
              <textarea
                id="add-partnership-business-description"
                v-model="form.businessDescription"
                rows="3"
                placeholder="Describe the partner business"
                class="py-2"
                :class="[
                  cmsControlClass,
                  cmsControlStateClass(Boolean(errors.businessDescription))
                ]"
                @input="clearError('businessDescription')"
              />
            </CmsFormField>

            <CmsFormField
              v-if="showProductDescriptionField"
              label="Product"
              html-for="add-partnership-product"
              full
              :error="errors.productDescription"
            >
              <textarea
                id="add-partnership-product"
                v-model="form.productDescription"
                rows="3"
                placeholder="Describe the distributed products"
                class="py-2"
                :class="[cmsControlClass, cmsControlStateClass(Boolean(errors.productDescription))]"
                @input="clearError('productDescription')"
              />
            </CmsFormField>

            <CmsFormField
              v-if="showCoreSolutionCategoryField"
              label="Core Solution Category"
              html-for="add-partnership-core-solution-category"
              full
              :error="errors.coreSolutionCategory"
            >
              <textarea
                id="add-partnership-core-solution-category"
                v-model="form.coreSolutionCategory"
                rows="3"
                placeholder="Contoh: Cloud Database Management, AI & Machine Learning"
                class="py-2"
                :class="[
                  cmsControlClass,
                  cmsControlStateClass(Boolean(errors.coreSolutionCategory))
                ]"
                @input="clearError('coreSolutionCategory')"
              />
            </CmsFormField>

            <CmsFormField label="City" html-for="add-partnership-city">
              <input
                id="add-partnership-city"
                v-model="form.city"
                type="text"
                placeholder="e.g. Jakarta"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(false)]"
              />
            </CmsFormField>

            <CmsFormField label="Country" html-for="add-partnership-country">
              <input
                id="add-partnership-country"
                v-model="form.country"
                type="text"
                placeholder="e.g. Indonesia"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(false)]"
              />
            </CmsFormField>

            <CmsFormField label="Website" html-for="add-partnership-website">
              <input
                id="add-partnership-website"
                v-model="form.website"
                type="url"
                placeholder="https://partner.com"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(false)]"
              />
            </CmsFormField>

            <CmsFormField
              v-if="showPartnerLabelField"
              label="Partner Label"
              html-for="add-partnership-partner-label"
              :error="errors.partnerLabel"
            >
              <input
                id="add-partnership-partner-label"
                v-model="form.partnerLabel"
                type="text"
                placeholder="e.g. Premier"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(Boolean(errors.partnerLabel))]"
                @input="clearError('partnerLabel')"
              />
            </CmsFormField>

            <CmsFormField label="Register Status" html-for="add-partnership-register-status">
              <select
                id="add-partnership-register-status"
                v-model="form.registerStatus"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(false)]"
                @change="handleRegisterStatusChange"
              >
                <option value="" disabled>Select register status</option>
                <option
                  v-for="option in registerStatusOptions"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </CmsFormField>
          </CmsFormSection>
        </div>

        <div id="contract" class="scroll-mt-4">
          <CmsFormSection
            v-model:open="openSections['contract']"
            title="Contract"
            description="Contract period, renewals, exclusivity, and legal documents."
            icon="i-lucide-scroll"
            class="shadow-xs"
            collapsible
          >
            <div class="sm:col-span-2">
              <label class="flex cursor-pointer select-none items-start gap-2.5">
                <input
                  v-model="form.autoRenewal"
                  type="checkbox"
                  class="mt-0.5 h-4 w-4 cursor-pointer rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                  @change="handleAutoRenewalChange"
                />
                <div>
                  <span class="text-xs font-semibold text-slate-800">
                    Auto Renewal / no fixed period
                  </span>
                  <p class="text-[10px] text-slate-400">
                    When enabled, Start Date and End Date are cleared and disabled.
                  </p>
                </div>
              </label>
            </div>

            <CmsFormField
              label="Start Date"
              html-for="add-partnership-start-date"
              :error="errors.startDate"
            >
              <input
                id="add-partnership-start-date"
                v-model="form.startDate"
                type="date"
                :disabled="isContractPeriodDisabled"
                class="h-9"
                :class="[
                  cmsControlClass,
                  cmsControlStateClass(Boolean(errors.startDate)),
                  isContractPeriodDisabled ? 'cursor-not-allowed bg-slate-50 text-slate-400' : ''
                ]"
                @input="clearError('startDate')"
              />
            </CmsFormField>

            <CmsFormField
              label="End Date"
              html-for="add-partnership-end-date"
              :error="errors.endDate"
            >
              <input
                id="add-partnership-end-date"
                v-model="form.endDate"
                type="date"
                :disabled="isContractPeriodDisabled"
                class="h-9"
                :class="[
                  cmsControlClass,
                  cmsControlStateClass(Boolean(errors.endDate)),
                  isContractPeriodDisabled ? 'cursor-not-allowed bg-slate-50 text-slate-400' : ''
                ]"
                @input="clearError('endDate')"
              />
            </CmsFormField>

            <div class="sm:col-span-2 -mt-1 flex flex-wrap items-center gap-1.5">
              <span class="text-[10px] font-medium text-slate-400">Quick duration:</span>
              <button
                v-for="years in [1, 3, 5]"
                :key="years"
                type="button"
                :disabled="isContractPeriodDisabled"
                class="cursor-pointer rounded-md border border-slate-200 bg-white px-2 py-1 text-[10px] font-semibold text-slate-600 transition-colors hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50"
                @click="applyDuration(years)"
              >
                {{ years }} {{ years === 1 ? 'year' : 'years' }}
              </button>
            </div>

            <CmsFormField label="New/Renewal" html-for="add-partnership-new-renewal">
              <select
                id="add-partnership-new-renewal"
                v-model="form.newRenewal"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(false)]"
              >
                <option value="" disabled>Select contract type</option>
                <option
                  v-for="option in cmsNewRenewalOptions"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </CmsFormField>

            <CmsFormField label="Exclusivity Status" html-for="add-partnership-exclusivity">
              <select
                id="add-partnership-exclusivity"
                v-model="form.exclusivityStatus"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(false)]"
              >
                <option value="" disabled>Select exclusivity status</option>
                <option
                  v-for="option in cmsExclusivityStatusOptions"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </CmsFormField>

            <CmsFormField label="NDA" html-for="add-partnership-nda" full>
              <div class="flex h-9 items-center gap-4">
                <label
                  v-for="option in cmsYesNoOptions"
                  :key="option.value"
                  class="inline-flex items-center gap-2 text-xs font-medium text-slate-700 cursor-pointer"
                >
                  <input
                    v-model="form.nda"
                    type="radio"
                    name="add-partnership-nda"
                    :value="option.value"
                    class="h-4 w-4 border-slate-300 text-blue-600 focus:ring-blue-500"
                  />
                  {{ option.label }}
                </label>
              </div>
            </CmsFormField>

            <CmsFormField
              v-if="form.nda === 'Yes'"
              label="Link NDA"
              html-for="add-partnership-nda-link"
              full
              :error="errors.ndaLink"
            >
              <input
                id="add-partnership-nda-link"
                v-model="form.ndaLink"
                type="url"
                placeholder="https://example.com/nda"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(Boolean(errors.ndaLink))]"
                @input="clearError('ndaLink')"
              />
            </CmsFormField>
            <CmsFormField
              v-if="form.nda === 'Yes'"
              label="Upload File NDA"
              html-for="add-partnership-nda-file"
              full
            >
              <div class="flex flex-col gap-1.5">
                <input
                  id="add-partnership-nda-file"
                  type="file"
                  accept=".pdf,.doc,.docx"
                  class="block w-full text-xs text-slate-600 file:mr-3 file:rounded-lg file:border-0 file:bg-blue-50 file:px-3 file:py-2 file:text-xs file:font-semibold file:text-blue-700 hover:file:bg-blue-100 cursor-pointer"
                  @change="handleAgreementFileChange($event, 'nda')"
                />
                <div
                  v-if="ndaFile"
                  class="flex items-center justify-between rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs text-slate-700"
                >
                  <span class="truncate">{{ ndaFile.name }}</span>
                  <button
                    type="button"
                    class="ml-2 text-rose-500 hover:text-rose-700 font-semibold cursor-pointer"
                    @click="ndaFile = null"
                  >
                    Remove
                  </button>
                </div>
              </div>
            </CmsFormField>

            <CmsFormField label="PKS" html-for="add-partnership-pks" full>
              <div class="flex h-9 items-center gap-4">
                <label
                  v-for="option in cmsYesNoOptions"
                  :key="option.value"
                  class="inline-flex items-center gap-2 text-xs font-medium text-slate-700 cursor-pointer"
                >
                  <input
                    v-model="form.pks"
                    type="radio"
                    name="add-partnership-pks"
                    :value="option.value"
                    class="h-4 w-4 border-slate-300 text-blue-600 focus:ring-blue-500"
                  />
                  {{ option.label }}
                </label>
              </div>
            </CmsFormField>

            <CmsFormField
              v-if="form.pks === 'Yes'"
              label="Link PKS"
              html-for="add-partnership-pks-link"
              full
              :error="errors.pksLink"
            >
              <input
                id="add-partnership-pks-link"
                v-model="form.pksLink"
                type="url"
                placeholder="https://example.com/pks"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(Boolean(errors.pksLink))]"
                @input="clearError('pksLink')"
              />
            </CmsFormField>

            <CmsFormField
              v-if="form.pks === 'Yes'"
              label="Upload File PKS"
              html-for="add-partnership-pks-file"
              full
            >
              <div class="flex flex-col gap-1.5">
                <input
                  id="add-partnership-pks-file"
                  type="file"
                  accept=".pdf,.doc,.docx"
                  class="block w-full text-xs text-slate-600 file:mr-3 file:rounded-lg file:border-0 file:bg-blue-50 file:px-3 file:py-2 file:text-xs file:font-semibold file:text-blue-700 hover:file:bg-blue-100 cursor-pointer"
                  @change="handleAgreementFileChange($event, 'pks')"
                />
                <div
                  v-if="pksFile"
                  class="flex items-center justify-between rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs text-slate-700"
                >
                  <span class="truncate">{{ pksFile.name }}</span>
                  <button
                    type="button"
                    class="ml-2 text-rose-500 hover:text-rose-700 font-semibold cursor-pointer"
                    @click="pksFile = null"
                  >
                    Remove
                  </button>
                </div>
              </div>
            </CmsFormField>
          </CmsFormSection>
        </div>

        <div v-if="showInitiatives" id="initiatives" class="scroll-mt-4">
          <CmsFormSection
            v-model:open="openSections['initiatives']"
            title="Initiatives"
            description="Project initiatives delivered together with this partner."
            icon="i-lucide-lightbulb"
            class="shadow-xs"
            collapsible
          >
            <CmsFormField label="Project Name" html-for="add-partnership-project">
              <div class="space-y-1.5">
                <select
                  id="add-partnership-project"
                  v-model="form.initiative.projectName"
                  :disabled="isLoadingProjects"
                  class="h-9"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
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

                <!-- Pagination Dropdown Project -->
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
            </CmsFormField>

            <CmsFormField
              label="Produk Bangunindo"
              full
              hint="Select the Bangunindo products involved"
            >
              <CmsProductPicker
                v-model="form.initiative.productIds"
                :options="productOptions"
                :empty-label="isLoadingOptions ? 'Loading products...' : 'No products found.'"
              />
            </CmsFormField>

            <CmsFormField label="End User" html-for="add-partnership-end-user">
              <select
                id="add-partnership-end-user"
                v-model="form.initiative.endUserId"
                :disabled="isLoadingCustomers"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(false)]"
              >
                <option value="" disabled>
                  {{ isLoadingCustomers ? 'Loading customers...' : 'Select end user' }}
                </option>
                <option v-for="option in endUserOptions" :key="option.value" :value="option.value">
                  {{ option.label }}
                </option>
              </select>
            </CmsFormField>
            <CmsFormField label="Contract Lead" html-for="add-partnership-contract-lead">
              <select
                id="add-partnership-contract-lead"
                v-model="form.initiative.contractLead"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(false)]"
              >
                <option value="" disabled>Select contract lead</option>
                <option
                  v-for="option in cmsContractLeadOptions"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </CmsFormField>
          </CmsFormSection>
        </div>

        <div id="contact" class="scroll-mt-4">
          <CmsFormSection
            v-model:open="openSections['contact']"
            title="Contact"
            description="Primary and secondary contact persons for this partnership."
            icon="i-lucide-users"
            class="shadow-xs"
            collapsible
          >
            <div class="border-b border-slate-100 pb-1 sm:col-span-2">
              <h4 class="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                {{ primaryContactLabel }}
              </h4>
            </div>

            <CmsFormField
              label="Name"
              html-for="add-partnership-primary-name"
              :required="isPrimaryContactRequired"
              :error="errors.primaryName"
            >
              <input
                id="add-partnership-primary-name"
                v-model="form.primaryContact.name"
                type="text"
                placeholder="Full name"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(Boolean(errors.primaryName))]"
                @input="clearError('primaryName')"
              />
            </CmsFormField>

            <CmsFormField
              label="Honorific/Salutation"
              html-for="add-partnership-primary-salutation"
            >
              <input
                id="add-partnership-primary-salutation"
                v-model="form.primaryContact.salutation"
                type="text"
                placeholder="e.g. Mr., Ms., Dr."
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(false)]"
              />
            </CmsFormField>

            <CmsFormField label="Position" html-for="add-partnership-primary-position">
              <input
                id="add-partnership-primary-position"
                v-model="form.primaryContact.position"
                type="text"
                placeholder="Job title"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(false)]"
              />
            </CmsFormField>

            <CmsFormField
              label="Phone Number"
              html-for="add-partnership-primary-phone"
              :required="isPrimaryContactRequired"
              :error="errors.primaryPhone"
            >
              <input
                id="add-partnership-primary-phone"
                :value="form.primaryContact.phone"
                type="tel"
                inputmode="tel"
                placeholder="0811-1001-001"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(Boolean(errors.primaryPhone))]"
                @input="onPrimaryPhoneInput"
              />
            </CmsFormField>

            <CmsFormField
              label="Email"
              html-for="add-partnership-primary-email"
              :required="isPrimaryContactRequired"
              :error="errors.primaryEmail"
            >
              <input
                id="add-partnership-primary-email"
                v-model="form.primaryContact.email"
                type="email"
                placeholder="name@partner.com"
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(Boolean(errors.primaryEmail))]"
                @input="clearError('primaryEmail')"
              />
            </CmsFormField>

            <template v-if="showSecondaryContactField">
              <div class="mt-1 border-b border-slate-100 pb-1 sm:col-span-2">
                <h4 class="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                  {{ secondaryContactLabel }}
                </h4>
              </div>

              <CmsFormField label="Name" html-for="add-partnership-secondary-name">
                <input
                  id="add-partnership-secondary-name"
                  v-model="form.secondaryContact.name"
                  type="text"
                  placeholder="Full name"
                  class="h-9"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField
                label="Honorific/Salutation"
                html-for="add-partnership-secondary-salutation"
              >
                <input
                  id="add-partnership-secondary-salutation"
                  v-model="form.secondaryContact.salutation"
                  type="text"
                  placeholder="e.g. Mr., Ms., Dr."
                  class="h-9"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="Position" html-for="add-partnership-secondary-position">
                <input
                  id="add-partnership-secondary-position"
                  v-model="form.secondaryContact.position"
                  type="text"
                  placeholder="Job title"
                  class="h-9"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField
                v-if="showSecondaryCompanyNameField"
                label="Company Name"
                html-for="add-partnership-secondary-company"
              >
                <input
                  id="add-partnership-secondary-company"
                  v-model="form.secondaryContact.companyName"
                  type="text"
                  placeholder="Distributor company name"
                  class="h-9"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>

              <CmsFormField label="Phone Number" html-for="add-partnership-secondary-phone">
                <input
                  id="add-partnership-secondary-phone"
                  :value="form.secondaryContact.phone"
                  type="tel"
                  inputmode="tel"
                  placeholder="0811-1001-001"
                  class="h-9"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                  @input="handlePhoneInput($event, form.secondaryContact)"
                />
              </CmsFormField>

              <CmsFormField label="Email" html-for="add-partnership-secondary-email">
                <input
                  id="add-partnership-secondary-email"
                  v-model="form.secondaryContact.email"
                  type="email"
                  placeholder="name@partner.com"
                  class="h-9"
                  :class="[cmsControlClass, cmsControlStateClass(false)]"
                />
              </CmsFormField>
            </template>
          </CmsFormSection>
        </div>

        <div id="documents" class="scroll-mt-4">
          <CmsFormSection
            v-model:open="openSections['documents']"
            title="Documents"
            description="Supporting documents and additional notes."
            icon="i-lucide-paperclip"
            class="shadow-xs"
            collapsible
          >
            <CmsFormField label="Upload File" full hint="PDF, DOCX, XLSX, or image files">
              <div
                v-if="documentFile"
                class="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50 p-2.5"
              >
                <div class="flex items-center gap-2">
                  <UIcon name="i-lucide-file-text" class="h-5 w-5 text-rose-500" />
                  <span class="truncate text-xs font-semibold text-slate-800">{{
                    documentFile.name
                  }}</span>
                </div>
                <button
                  type="button"
                  class="p-1 text-slate-400 hover:text-rose-600 cursor-pointer"
                  @click="removeDocument"
                >
                  <UIcon name="i-lucide-x" class="h-4 w-4" />
                </button>
              </div>
              <CmsUploadArea
                v-else
                label="Upload file"
                description="Click to upload or drag and drop"
                accept=".pdf,.doc,.docx,.xls,.xlsx,image/*"
                icon="i-lucide-upload"
                @files="handleDocument"
              />
            </CmsFormField>

            <CmsFormField
              label="Folder Link"
              html-for="add-partnership-folder-link"
              full
              hint="Google Drive folder URL"
            >
              <input
                id="add-partnership-folder-link"
                v-model="form.folderLink"
                type="url"
                placeholder="https://drive.google.com/..."
                class="h-9"
                :class="[cmsControlClass, cmsControlStateClass(false)]"
              />
            </CmsFormField>

            <CmsFormField label="Notes" html-for="add-partnership-notes" full>
              <textarea
                id="add-partnership-notes"
                v-model="form.notes"
                rows="3"
                placeholder="Additional notes"
                class="py-2"
                :class="[cmsControlClass, cmsControlStateClass(false)]"
              />
            </CmsFormField>
          </CmsFormSection>
        </div>
      </div>
    </div>
  </div>
</template>
