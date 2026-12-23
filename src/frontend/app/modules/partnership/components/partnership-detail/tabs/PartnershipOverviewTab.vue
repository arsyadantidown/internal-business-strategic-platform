<script setup lang="ts">
import { computed } from 'vue'
import { useCmsPartnershipStore } from '~/modules/cms/stores/cms-partnership.store'
import type {
  PartnershipDetailData,
  PartnershipDocumentItem
} from '~/modules/cms/types/cms-partnership.types'
import {
  showBusinessDescription,
  showCoreSolutionCategory,
  showInitiativesSection,
  showPartnerLabel,
  showProductDescription,
  showSecondaryContact
} from '~/modules/cms/data/partnership.data'

interface Props {
  detail: PartnershipDetailData
}

const props = defineProps<Props>()
const cmsPartnershipStore = useCmsPartnershipStore()

const partnerTypeName = computed(() => props.detail.partner_identity.partner_type.name || '')
const latestPeriod = computed(() => props.detail.contract.periods[0] ?? null)
const ndaDoc = computed(
  () => props.detail.contract.documents.find((d) => d.document_type === 'NDA') ?? null
)
const pksDoc = computed(
  () => props.detail.contract.documents.find((d) => d.document_type === 'PKS') ?? null
)

const isEmpty = (val?: string | null) => !val || val.trim() === ''
const hasFile = (doc: PartnershipDocumentItem | null) => !isEmpty(doc?.file_name)
const hasLink = (doc: PartnershipDocumentItem | null) => !isEmpty(doc?.file_url)
const isDocMissing = (doc: PartnershipDocumentItem | null) =>
  !doc || (!hasLink(doc) && !hasFile(doc))

const formatFileSize = (bytes?: number | null) => {
  if (!bytes || bytes <= 0) return null
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

const handleDownload = async (doc: PartnershipDocumentItem) => {
  await cmsPartnershipStore.downloadDocumentFile(props.detail.id, doc.id, doc.file_name)
}

const formatDate = (value?: string | null) => {
  if (!value) return '-'
  const d = new Date(value)
  if (Number.isNaN(d.getTime())) return value
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: '2-digit',
    year: 'numeric'
  }).format(d)
}

const formatContractType = (v?: string | null) =>
  v === 'NEW' ? 'New' : v === 'RENEWAL' ? 'Renewal' : v || '-'

const formatExclusivity = (v?: string | null) => {
  if (v === 'EXCLUSIVE') return 'Eksklusif'
  if (v === 'NON_EXCLUSIVE') return 'Non-eksklusif'
  if (v === 'PROJECT_BASED_EXCLUSIVITY') return 'Project-based Exclusivity'
  return v || '-'
}

const normalizeUrl = (url?: string | null) =>
  !url ? '#' : /^https?:\/\//i.test(url) ? url : `https://${url}`
</script>

<template>
  <div class="space-y-4">
    <!-- Top KPI Row -->
    <div class="grid grid-cols-1 gap-4 md:grid-cols-3">
      <div class="flex items-center gap-3.5 rounded-xl border border-slate-200 bg-white p-4">
        <div
          class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-emerald-50 text-emerald-600"
        >
          <UIcon name="i-lucide-handshake" class="h-5 w-5" />
        </div>
        <div class="min-w-0">
          <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
            Register Status
          </p>
          <p class="truncate text-sm font-bold text-slate-900">
            {{ detail.partnership_status.register_status || '-' }}
          </p>
          <p class="truncate text-[11px] text-slate-500">
            {{ formatContractType(latestPeriod?.contract_type) }} Partnership
          </p>
        </div>
      </div>

      <div class="flex items-center gap-3.5 rounded-xl border border-slate-200 bg-white p-4">
        <div
          class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-600"
        >
          <UIcon name="i-lucide-calendar" class="h-5 w-5" />
        </div>
        <div class="min-w-0">
          <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
            Contract Period
          </p>
          <p
            class="truncate text-sm font-bold"
            :class="latestPeriod ? 'text-slate-900' : 'text-rose-600'"
          >
            <template v-if="latestPeriod">
              {{ formatDate(latestPeriod.start_date) }} – {{ formatDate(latestPeriod.end_date) }}
            </template>
            <template v-else>Belum diisi</template>
          </p>
          <p class="truncate text-[11px] text-slate-500">
            {{ formatExclusivity(latestPeriod?.exclusivity_status) }}
          </p>
        </div>
      </div>

      <div class="flex items-center gap-3.5 rounded-xl border border-slate-200 bg-white p-4">
        <div
          class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-purple-50 text-purple-600"
        >
          <UIcon name="i-lucide-share-2" class="h-5 w-5" />
        </div>
        <div class="min-w-0">
          <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
            Partner Classification
          </p>
          <p class="truncate text-sm font-bold text-slate-900">
            {{ detail.partner_identity.partner_category.name }}
          </p>
          <p class="truncate text-[11px] text-slate-500">{{ partnerTypeName }}</p>
        </div>
      </div>
    </div>

    <!-- Main 2-Column Content -->
    <div class="grid grid-cols-1 gap-4 lg:grid-cols-3">
      <!-- Left Column (2/3) -->
      <div class="space-y-4 lg:col-span-2">
        <!-- Company Overview -->
        <section class="rounded-xl border border-slate-200 bg-white p-5">
          <div class="mb-4 flex items-center gap-2">
            <UIcon name="i-lucide-info" class="h-4 w-4 text-slate-500" />
            <h2 class="text-sm font-bold text-slate-900">Company Overview</h2>
          </div>

          <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                Company Legal Name
              </p>
              <p class="mt-0.5 text-sm font-medium text-slate-800">
                {{ detail.partner_identity.company_legal_name || '-' }}
              </p>
            </div>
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
                Headquarters / Location
              </p>
              <p
                v-if="
                  [detail.partner_identity.city, detail.partner_identity.country]
                    .filter(Boolean)
                    .join(', ')
                "
                class="mt-0.5 text-sm text-slate-800"
              >
                {{
                  [detail.partner_identity.city, detail.partner_identity.country]
                    .filter(Boolean)
                    .join(', ')
                }}
              </p>
              <p v-else class="mt-0.5 text-xs font-medium text-rose-600">Belum diisi</p>
            </div>
            <div>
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
              <p v-else class="mt-0.5 text-xs font-medium text-rose-600">Belum diisi</p>
            </div>

            <div v-if="showPartnerLabel(partnerTypeName)">
              <div class="flex items-center gap-1.5">
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                  Partner Label
                </p>
                <span
                  class="rounded-full bg-blue-50 px-1.5 py-0.5 text-[9px] font-semibold text-blue-700"
                  >Tech Partner Only</span
                >
              </div>
              <p
                v-if="!isEmpty(detail.partner_identity.partner_label)"
                class="mt-0.5 text-sm text-slate-800"
              >
                {{ detail.partner_identity.partner_label }}
              </p>
              <p v-else class="mt-0.5 text-xs font-medium text-rose-600">
                Data masih kosong, harap lengkapi.
              </p>
            </div>

            <div v-if="showBusinessDescription(partnerTypeName)">
              <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                Business Description
              </p>
              <p
                v-if="!isEmpty(detail.partner_identity.business_description)"
                class="mt-0.5 text-sm text-slate-700"
              >
                {{ detail.partner_identity.business_description }}
              </p>
              <p v-else class="mt-0.5 text-xs font-medium text-rose-600">
                Data masih kosong, harap lengkapi.
              </p>
            </div>

            <div v-if="showCoreSolutionCategory(partnerTypeName)">
              <div class="flex items-center gap-1.5">
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                  Core Solution Category
                </p>
                <span
                  class="rounded-full bg-blue-50 px-1.5 py-0.5 text-[9px] font-semibold text-blue-700"
                  >Tech &amp; Implementation</span
                >
              </div>
              <p
                v-if="!isEmpty(detail.partner_identity.core_solution_category)"
                class="mt-0.5 text-sm text-slate-800"
              >
                {{ detail.partner_identity.core_solution_category }}
              </p>
              <p v-else class="mt-0.5 text-xs font-medium text-rose-600">
                Data masih kosong, harap lengkapi.
              </p>
            </div>

            <div v-if="showProductDescription(partnerTypeName)">
              <div class="flex items-center gap-1.5">
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                  Product
                </p>
                <span
                  class="rounded-full bg-blue-50 px-1.5 py-0.5 text-[9px] font-semibold text-blue-700"
                  >Tech Distributor Only</span
                >
              </div>
              <p
                v-if="!isEmpty(detail.partner_identity.product)"
                class="mt-0.5 text-sm text-slate-800"
              >
                {{ detail.partner_identity.product }}
              </p>
              <p v-else class="mt-0.5 text-xs font-medium text-rose-600">
                Data masih kosong, harap lengkapi.
              </p>
            </div>
          </div>
        </section>

        <!-- Conditional Initiatives Summary -->
        <section
          v-if="showInitiativesSection(partnerTypeName)"
          class="rounded-xl border border-slate-200 bg-white p-5"
        >
          <div class="mb-4 flex items-center gap-2">
            <UIcon name="i-lucide-list" class="h-4 w-4 text-slate-500" />
            <h2 class="text-sm font-bold text-slate-900">Initiatives</h2>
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
              class="grid grid-cols-1 gap-3 rounded-lg border border-slate-100 bg-slate-50/70 p-3.5 sm:grid-cols-2"
            >
              <div>
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                  Project Name
                </p>
                <p class="mt-0.5 text-sm font-medium text-slate-800">
                  {{ init.project.project_name }}
                </p>
              </div>
              <div>
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                  Produk Bangunindo
                </p>
                <span
                  v-if="init.product?.product_name"
                  class="mt-1 inline-flex rounded-full bg-blue-50 px-2 py-0.5 text-xs font-semibold text-blue-700"
                >
                  {{ init.product.product_name }}
                </span>
                <p v-else class="mt-0.5 text-xs text-slate-400">-</p>
              </div>
              <div>
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                  End User
                </p>
                <p class="mt-0.5 text-sm text-slate-800">{{ init.end_user.customer_name }}</p>
              </div>
              <div>
                <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                  Contract Lead
                </p>
                <p class="mt-0.5 text-sm text-slate-800">{{ init.contract_lead }}</p>
              </div>
            </div>
          </div>
          <div
            v-else
            class="rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-xs text-rose-700"
          >
            <div class="flex items-center gap-2 font-medium">
              <UIcon name="i-lucide-alert-triangle" class="h-4 w-4 shrink-0" />
              Data initiatives masih kosong, harap lengkapi data.
            </div>
          </div>
        </section>
      </div>

      <!-- Right Column (1/3) -->
      <div class="space-y-4">
        <!-- Contract & Compliance -->
        <section class="rounded-xl border border-slate-200 bg-white p-5 space-y-3">
          <h2 class="text-sm font-bold text-slate-900">Contract &amp; Compliance</h2>

          <div class="grid grid-cols-2 gap-3 text-xs">
            <div>
              <p class="text-slate-400">New / Renewal</p>
              <p class="mt-0.5 font-semibold text-slate-800">
                {{ formatContractType(latestPeriod?.contract_type) }}
              </p>
            </div>
            <div>
              <p class="text-slate-400">Exclusivity Status</p>
              <p class="mt-0.5 font-semibold text-slate-800">
                {{ formatExclusivity(latestPeriod?.exclusivity_status) }}
              </p>
            </div>
          </div>

          <div class="space-y-2 border-t border-slate-100 pt-3">
            <!-- NDA -->
            <div
              v-if="ndaDoc && !isDocMissing(ndaDoc)"
              class="flex items-center justify-between gap-3 rounded-lg border border-slate-200 bg-white px-3.5 py-2.5 text-xs"
            >
              <div class="flex min-w-0 items-center gap-2.5">
                <UIcon
                  :name="hasFile(ndaDoc) ? 'i-lucide-file-text' : 'i-lucide-link'"
                  class="h-5 w-5 shrink-0"
                  :class="hasFile(ndaDoc) ? 'text-rose-500' : 'text-blue-500'"
                />
                <div class="min-w-0">
                  <p class="truncate font-semibold text-slate-800">
                    {{ hasFile(ndaDoc) ? ndaDoc.file_name : ndaDoc.file_url }}
                  </p>
                  <p class="text-[11px] text-slate-500">
                    NDA
                    <template v-if="hasFile(ndaDoc) && formatFileSize(ndaDoc.file_size)">
                      • {{ formatFileSize(ndaDoc.file_size) }}
                    </template>
                  </p>
                </div>
              </div>

              <!-- Ada file (baik dengan link atau tanpa link) -> Download -->
              <button
                v-if="hasFile(ndaDoc)"
                type="button"
                :disabled="cmsPartnershipStore.downloadingDocumentId === ndaDoc.id"
                class="inline-flex shrink-0 cursor-pointer items-center gap-1 rounded-lg border border-slate-200 bg-white px-3 py-1.5 font-semibold text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
                @click="handleDownload(ndaDoc)"
              >
                <UIcon
                  :name="
                    cmsPartnershipStore.downloadingDocumentId === ndaDoc.id
                      ? 'i-lucide-loader-2'
                      : 'i-lucide-download'
                  "
                  class="h-3.5 w-3.5"
                  :class="{
                    'animate-spin': cmsPartnershipStore.downloadingDocumentId === ndaDoc.id
                  }"
                />
                Download
              </button>

              <!-- Hanya ada link, tanpa file -> Open Link -->
              <a
                v-else
                :href="normalizeUrl(ndaDoc.file_url)"
                target="_blank"
                rel="noopener noreferrer"
                class="inline-flex shrink-0 items-center gap-1 rounded-lg border border-slate-200 bg-white px-3 py-1.5 font-semibold text-slate-700 hover:bg-slate-50"
              >
                <UIcon name="i-lucide-external-link" class="h-3.5 w-3.5" />
                Open
              </a>
            </div>
            <div
              v-else
              class="rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-[11px] font-medium text-rose-700"
            >
              <span class="font-bold">NDA:</span> Data masih kosong, harap lengkapi data (link atau
              file NDA).
            </div>

            <!-- PKS -->
            <div
              v-if="pksDoc && !isDocMissing(pksDoc)"
              class="flex items-center justify-between gap-3 rounded-lg border border-slate-200 bg-white px-3.5 py-2.5 text-xs"
            >
              <div class="flex min-w-0 items-center gap-2.5">
                <UIcon
                  :name="hasFile(pksDoc) ? 'i-lucide-file-text' : 'i-lucide-link'"
                  class="h-5 w-5 shrink-0"
                  :class="hasFile(pksDoc) ? 'text-rose-500' : 'text-blue-500'"
                />
                <div class="min-w-0">
                  <p class="truncate font-semibold text-slate-800">
                    {{ hasFile(pksDoc) ? pksDoc.file_name : pksDoc.file_url }}
                  </p>
                  <p class="text-[11px] text-slate-500">
                    PKS
                    <template v-if="hasFile(pksDoc) && formatFileSize(pksDoc.file_size)">
                      • {{ formatFileSize(pksDoc.file_size) }}
                    </template>
                  </p>
                </div>
              </div>

              <!-- Ada file (baik dengan link atau tanpa link) -> Download -->
              <button
                v-if="hasFile(pksDoc)"
                type="button"
                :disabled="cmsPartnershipStore.downloadingDocumentId === pksDoc.id"
                class="inline-flex shrink-0 cursor-pointer items-center gap-1 rounded-lg border border-slate-200 bg-white px-3 py-1.5 font-semibold text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
                @click="handleDownload(pksDoc)"
              >
                <UIcon
                  :name="
                    cmsPartnershipStore.downloadingDocumentId === pksDoc.id
                      ? 'i-lucide-loader-2'
                      : 'i-lucide-download'
                  "
                  class="h-3.5 w-3.5"
                  :class="{
                    'animate-spin': cmsPartnershipStore.downloadingDocumentId === pksDoc.id
                  }"
                />
                Download
              </button>

              <!-- Hanya ada link, tanpa file -> Open Link -->
              <a
                v-else
                :href="normalizeUrl(pksDoc.file_url)"
                target="_blank"
                rel="noopener noreferrer"
                class="inline-flex shrink-0 items-center gap-1 rounded-lg border border-slate-200 bg-white px-3 py-1.5 font-semibold text-slate-700 hover:bg-slate-50"
              >
                <UIcon name="i-lucide-external-link" class="h-3.5 w-3.5" />
                Open
              </a>
            </div>
            <div
              v-else
              class="rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-[11px] font-medium text-rose-700"
            >
              <span class="font-bold">PKS:</span> Data masih kosong, harap lengkapi data (link atau
              file PKS).
            </div>
          </div>
        </section>

        <!-- Key Contacts -->
        <section class="rounded-xl border border-slate-200 bg-white p-5 space-y-3">
          <h2 class="text-sm font-bold text-slate-900">Key Contacts</h2>

          <div v-if="detail.contacts.primary" class="space-y-0.5 text-xs">
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
              Primary Contact
            </p>
            <p class="font-semibold text-slate-800">
              {{
                [detail.contacts.primary.honorific, detail.contacts.primary.name]
                  .filter(Boolean)
                  .join(' ')
              }}
            </p>
            <p
              :class="
                detail.contacts.primary.position ? 'text-slate-500' : 'text-rose-600 font-medium'
              "
            >
              {{ detail.contacts.primary.position || 'Position belum diisi' }}
            </p>
            <p
              :class="
                detail.contacts.primary.phone_number
                  ? 'text-slate-600'
                  : 'text-rose-600 font-medium'
              "
            >
              {{ detail.contacts.primary.phone_number || 'Phone belum diisi' }}
            </p>
            <p
              :class="
                detail.contacts.primary.email ? 'text-slate-600' : 'text-rose-600 font-medium'
              "
            >
              {{ detail.contacts.primary.email || 'Email belum diisi' }}
            </p>
          </div>
          <p v-else class="text-xs font-medium text-rose-600">Primary contact belum diisi.</p>

          <div v-if="showSecondaryContact(partnerTypeName)" class="border-t border-slate-100 pt-3">
            <div v-if="detail.contacts.secondary" class="space-y-0.5 text-xs">
              <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                Secondary Contact
              </p>
              <p class="font-semibold text-slate-800">
                {{
                  [detail.contacts.secondary.honorific, detail.contacts.secondary.name]
                    .filter(Boolean)
                    .join(' ')
                }}
              </p>
              <p
                :class="
                  detail.contacts.secondary.position
                    ? 'text-slate-500'
                    : 'text-rose-600 font-medium'
                "
              >
                {{ detail.contacts.secondary.position || 'Position belum diisi' }}
              </p>
              <p
                :class="
                  detail.contacts.secondary.phone_number
                    ? 'text-slate-600'
                    : 'text-rose-600 font-medium'
                "
              >
                {{ detail.contacts.secondary.phone_number || 'Phone belum diisi' }}
              </p>
              <p
                :class="
                  detail.contacts.secondary.email ? 'text-slate-600' : 'text-rose-600 font-medium'
                "
              >
                {{ detail.contacts.secondary.email || 'Email belum diisi' }}
              </p>
            </div>
            <p v-else class="text-xs font-medium text-rose-600">Secondary contact belum diisi.</p>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>
