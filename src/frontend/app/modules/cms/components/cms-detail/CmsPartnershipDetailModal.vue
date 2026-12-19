<script setup lang="ts">
import { computed } from 'vue'
import type { PartnershipDetailData } from '../../types/cms-partnership.types'
import {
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
import CmsDetailSection from './CmsDetailSection.vue'
import CmsDetailItem from './CmsDetailItem.vue'

interface Props {
  open: boolean
  detail: PartnershipDetailData | null
  isLoading?: boolean
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'close'): void
}>()

const partnerTypeName = computed(() => props.detail?.partner_identity.partner_type.name || '')

const isEmpty = (val?: string | null) => !val || val.trim() === ''
const incompleteClass = 'rounded-lg border border-rose-200 bg-rose-50/80 p-2.5'
</script>

<template>
  <div
    v-if="open"
    class="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-slate-950/60 p-3 font-sans backdrop-blur-sm sm:p-5"
    @click.self="emit('close')"
  >
    <div
      class="relative flex max-h-[90vh] w-full max-w-4xl flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl"
    >
      <!-- Header -->
      <div
        class="flex items-start justify-between gap-4 border-b border-slate-100 bg-white px-6 py-4"
      >
        <div class="min-w-0">
          <div class="flex flex-wrap items-center gap-2">
            <h3 class="truncate text-base font-bold text-slate-900">
              {{ detail?.partner_identity.company_brand || 'Partnership Detail' }}
            </h3>
            <span
              v-if="detail?.partnership_status.register_status"
              class="inline-flex items-center rounded-full border border-slate-200 bg-slate-50 px-2.5 py-0.5 text-[11px] font-semibold text-slate-700"
            >
              {{ detail.partnership_status.register_status }}
            </span>
            <span
              v-if="detail?.completion_status"
              class="inline-flex items-center rounded-full px-2.5 py-0.5 text-[11px] font-semibold"
              :class="
                detail.completion_status.status === 'COMPLETE'
                  ? 'border border-emerald-200 bg-emerald-50 text-emerald-700'
                  : 'border border-rose-200 bg-rose-50 text-rose-700'
              "
            >
              {{ detail.completion_status.status }}
            </span>
          </div>
          <p class="mt-0.5 truncate text-xs text-slate-500">
            {{ detail?.partner_identity.company_legal_name || '-' }}
          </p>
        </div>

        <button
          type="button"
          class="inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-slate-400 transition-colors hover:bg-slate-100 hover:text-slate-600 cursor-pointer"
          aria-label="Close modal"
          @click="emit('close')"
        >
          <UIcon name="i-lucide-x" class="h-4 w-4" />
        </button>
      </div>

      <!-- Body -->
      <div class="flex-1 overflow-y-auto bg-slate-50/50 p-6 space-y-5">
        <!-- Loading -->
        <div v-if="isLoading" class="flex flex-col items-center justify-center py-16 gap-2.5">
          <UIcon name="i-lucide-loader-2" class="h-7 w-7 animate-spin text-blue-600" />
          <p class="text-xs font-medium text-slate-500">Loading partnership detail...</p>
        </div>

        <template v-else-if="detail">
          <!-- 1. Partner Identity (Strict per partnerType) -->
          <CmsDetailSection title="Partner Identity">
            <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <CmsDetailItem
                label="Partner Category"
                :value="detail.partner_identity.partner_category.name"
              />
              <CmsDetailItem label="Partner Type" :value="partnerTypeName" />
              <CmsDetailItem label="Company Brand" :value="detail.partner_identity.company_brand" />
              <CmsDetailItem
                label="Company Legal Name"
                :value="detail.partner_identity.company_legal_name"
              />
              <CmsDetailItem
                label="Register Status"
                :value="detail.partnership_status.register_status"
              />

              <div :class="isEmpty(detail.partner_identity.city) ? incompleteClass : ''">
                <CmsDetailItem
                  label="City"
                  :value="detail.partner_identity.city || 'Belum diisi'"
                />
                <p
                  v-if="isEmpty(detail.partner_identity.city)"
                  class="mt-1 text-[10px] font-medium text-rose-600"
                >
                  Bagian ini belum lengkap, harap lengkapi.
                </p>
              </div>

              <div :class="isEmpty(detail.partner_identity.country) ? incompleteClass : ''">
                <CmsDetailItem
                  label="Country"
                  :value="detail.partner_identity.country || 'Belum diisi'"
                />
                <p
                  v-if="isEmpty(detail.partner_identity.country)"
                  class="mt-1 text-[10px] font-medium text-rose-600"
                >
                  Bagian ini belum lengkap, harap lengkapi.
                </p>
              </div>

              <div :class="isEmpty(detail.partner_identity.website) ? incompleteClass : ''">
                <CmsDetailItem
                  label="Website"
                  :value="detail.partner_identity.website || 'Belum diisi'"
                />
                <p
                  v-if="isEmpty(detail.partner_identity.website)"
                  class="mt-1 text-[10px] font-medium text-rose-600"
                >
                  Bagian ini belum lengkap, harap lengkapi.
                </p>
              </div>

              <div
                v-if="showBusinessDescription(partnerTypeName)"
                class="sm:col-span-2"
                :class="
                  isEmpty(detail.partner_identity.business_description) ? incompleteClass : ''
                "
              >
                <CmsDetailItem
                  label="Business Description"
                  :value="detail.partner_identity.business_description || 'Belum diisi'"
                />
                <p
                  v-if="isEmpty(detail.partner_identity.business_description)"
                  class="mt-1 text-[10px] font-medium text-rose-600"
                >
                  Bagian ini belum lengkap, harap lengkapi.
                </p>
              </div>

              <div
                v-if="showProductDescription(partnerTypeName)"
                class="sm:col-span-2"
                :class="isEmpty(detail.partner_identity.product) ? incompleteClass : ''"
              >
                <CmsDetailItem
                  label="Product Description"
                  :value="detail.partner_identity.product || 'Belum diisi'"
                />
                <p
                  v-if="isEmpty(detail.partner_identity.product)"
                  class="mt-1 text-[10px] font-medium text-rose-600"
                >
                  Bagian ini belum lengkap, harap lengkapi.
                </p>
              </div>

              <div
                v-if="showCoreSolutionCategory(partnerTypeName)"
                :class="
                  isEmpty(detail.partner_identity.core_solution_category) ? incompleteClass : ''
                "
              >
                <CmsDetailItem
                  label="Core Solution Category"
                  :value="detail.partner_identity.core_solution_category || 'Belum diisi'"
                />
                <p
                  v-if="isEmpty(detail.partner_identity.core_solution_category)"
                  class="mt-1 text-[10px] font-medium text-rose-600"
                >
                  Bagian ini belum lengkap, harap lengkapi.
                </p>
              </div>

              <div
                v-if="showPartnerLabel(partnerTypeName)"
                :class="isEmpty(detail.partner_identity.partner_label) ? incompleteClass : ''"
              >
                <CmsDetailItem
                  label="Partner Label"
                  :value="detail.partner_identity.partner_label || 'Belum diisi'"
                />
                <p
                  v-if="isEmpty(detail.partner_identity.partner_label)"
                  class="mt-1 text-[10px] font-medium text-rose-600"
                >
                  Bagian ini belum lengkap, harap lengkapi.
                </p>
              </div>
            </div>
          </CmsDetailSection>

          <!-- 2. Contract & Documents -->
          <CmsDetailSection title="Contract & Documents">
            <div v-if="detail.contract.periods.length" class="space-y-2">
              <div
                v-for="period in detail.contract.periods"
                :key="period.id"
                class="grid grid-cols-1 gap-2 rounded-lg border border-slate-100 bg-slate-50/70 p-3 sm:grid-cols-3"
              >
                <CmsDetailItem
                  label="Period"
                  :value="`${period.start_date} s/d ${period.end_date}`"
                />
                <CmsDetailItem label="Contract Type" :value="period.contract_type" />
                <CmsDetailItem label="Exclusivity" :value="period.exclusivity_status" />
              </div>
            </div>
            <div v-else :class="incompleteClass">
              <p class="text-xs font-semibold text-rose-700">Contract Period belum diisi</p>
              <p class="mt-0.5 text-[10px] text-rose-600">
                Dokumen bagian ini belum lengkap, harap lengkapi.
              </p>
            </div>

            <div class="mt-3 space-y-2">
              <p class="text-[11px] font-semibold text-slate-600">Documents (NDA / PKS)</p>
              <div v-if="detail.contract.documents.length" class="space-y-2">
                <div
                  v-for="doc in detail.contract.documents"
                  :key="doc.id || doc.document_type"
                  class="grid grid-cols-1 gap-2 rounded-lg border border-slate-100 bg-slate-50/70 p-3 sm:grid-cols-2"
                >
                  <CmsDetailItem label="Document Type" :value="doc.document_type" />
                  <CmsDetailItem
                    label="File / Link"
                    :value="doc.file_url || doc.file_name || '-'"
                  />
                  <CmsDetailItem
                    v-if="doc.notes"
                    label="Notes"
                    :value="doc.notes"
                    class="sm:col-span-2"
                  />
                </div>
              </div>
              <p v-else class="text-xs text-slate-400">Tidak ada dokumen NDA / PKS.</p>
            </div>
          </CmsDetailSection>

          <!-- 3. Primary Contact -->
          <CmsDetailSection :title="getPrimaryContactLabel(partnerTypeName)">
            <div v-if="detail.contacts.primary" class="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <CmsDetailItem label="Name" :value="detail.contacts.primary.name" />
              <CmsDetailItem label="Position" :value="detail.contacts.primary.position || '-'" />
              <CmsDetailItem label="Phone" :value="detail.contacts.primary.phone_number || '-'" />
              <CmsDetailItem label="Email" :value="detail.contacts.primary.email || '-'" />
            </div>
            <div v-else :class="incompleteClass">
              <p class="text-xs font-semibold text-rose-700">Primary Contact belum diisi</p>
              <p class="mt-0.5 text-[10px] text-rose-600">
                Bagian ini belum lengkap, harap lengkapi.
              </p>
            </div>
          </CmsDetailSection>

          <!-- 4. Secondary Contact -->
          <CmsDetailSection
            v-if="showSecondaryContact(partnerTypeName)"
            :title="getSecondaryContactLabel(partnerTypeName)"
          >
            <div v-if="detail.contacts.secondary" class="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <CmsDetailItem label="Name" :value="detail.contacts.secondary.name" />
              <CmsDetailItem
                v-if="showSecondaryCompanyName(partnerTypeName)"
                label="Company Name"
                :value="detail.contacts.secondary.company_name || '-'"
              />
              <CmsDetailItem label="Position" :value="detail.contacts.secondary.position || '-'" />
              <CmsDetailItem label="Phone" :value="detail.contacts.secondary.phone_number || '-'" />
              <CmsDetailItem label="Email" :value="detail.contacts.secondary.email || '-'" />
            </div>
            <div v-else :class="incompleteClass">
              <p class="text-xs font-semibold text-rose-700">Secondary Contact belum diisi</p>
              <p class="mt-0.5 text-[10px] text-rose-600">
                Bagian ini belum lengkap, harap lengkapi.
              </p>
            </div>
          </CmsDetailSection>

          <!-- 5. Initiatives -->
          <CmsDetailSection v-if="showInitiativesSection(partnerTypeName)" title="Initiatives">
            <div v-if="detail.initiatives.length" class="space-y-2">
              <div
                v-for="init in detail.initiatives"
                :key="init.id"
                class="grid grid-cols-1 gap-2 rounded-lg border border-slate-100 bg-slate-50/70 p-3 sm:grid-cols-2"
              >
                <CmsDetailItem
                  label="Project"
                  :value="`${init.project.project_code} - ${init.project.project_name}`"
                />
                <CmsDetailItem label="Product" :value="init.product?.product_name || '-'" />
                <CmsDetailItem label="End User" :value="init.end_user.customer_name" />
                <CmsDetailItem label="Contract Lead" :value="init.contract_lead" />
              </div>
            </div>
            <div v-else :class="incompleteClass">
              <p class="text-xs font-semibold text-rose-700">Initiatives belum diisi</p>
              <p class="mt-0.5 text-[10px] text-rose-600">
                Bagian ini belum lengkap, harap lengkapi.
              </p>
            </div>
          </CmsDetailSection>

          <!-- 6. Resources -->
          <CmsDetailSection title="Resources">
            <div :class="isEmpty(detail.resources.folder_link) ? incompleteClass : ''">
              <CmsDetailItem
                label="Folder Link"
                :value="detail.resources.folder_link || 'Belum diisi'"
              />
              <p
                v-if="isEmpty(detail.resources.folder_link)"
                class="mt-1 text-[10px] font-medium text-rose-600"
              >
                Bagian ini belum lengkap, harap lengkapi.
              </p>
            </div>
          </CmsDetailSection>
        </template>
      </div>
    </div>
  </div>
</template>
