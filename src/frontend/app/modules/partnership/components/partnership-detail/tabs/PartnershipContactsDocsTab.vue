<script setup lang="ts">
import { computed } from 'vue'
import type {
  PartnershipDetailData,
  PartnershipDocumentItem
} from '~/modules/cms/types/cms-partnership.types'
import {
  getPrimaryContactLabel,
  getSecondaryContactLabel,
  isPrimaryContactRequired,
  showSecondaryCompanyName,
  showSecondaryContact
} from '~/modules/cms/data/partnership.data'
import { useCmsPartnershipStore } from '~/modules/cms/stores/cms-partnership.store'
interface Props {
  detail: PartnershipDetailData
}

const props = defineProps<Props>()

// Tambahkan di <script setup>
const isEmpty = (val?: string | null) => !val || val.trim() === '' || val.trim() === '-'

const partnerTypeName = computed(() => props.detail.partner_identity.partner_type.name || '')
const registerStatus = computed(() => props.detail.partnership_status.register_status || '')

const isSecondaryVisible = computed(() => showSecondaryContact(partnerTypeName.value))
const isPrimaryReq = computed(() =>
  isPrimaryContactRequired(partnerTypeName.value, registerStatus.value)
)
const cmsPartnershipStore = useCmsPartnershipStore()

const hasFile = (doc: PartnershipDocumentItem) => !isEmpty(doc.file_name)

const handleDownload = async (doc: PartnershipDocumentItem) => {
  await cmsPartnershipStore.downloadDocumentFile(props.detail.id, doc.id, doc.file_name)
}

const totalContacts = computed(() => {
  let count = 0
  if (props.detail.contacts.primary) count += 1
  if (isSecondaryVisible.value && props.detail.contacts.secondary) count += 1
  return count
})

const uploadedDocs = computed(() =>
  props.detail.contract.documents.filter((d) => d.file_name || d.file_url)
)

const notesList = computed(() =>
  props.detail.contract.documents
    .filter((d) => d.notes && d.notes.trim() !== '')
    .map((d) => ({ type: d.document_type, note: d.notes as string }))
)

const formatFileSize = (bytes?: number | null) => {
  if (!bytes || bytes <= 0) return null
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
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
          class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-600"
        >
          <UIcon name="i-lucide-users" class="h-5 w-5" />
        </div>
        <div>
          <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
            Total Contacts
          </p>
          <p class="text-sm font-bold text-slate-900">{{ totalContacts }} Contacts</p>
          <p class="text-[11px] text-slate-500">
            {{ isSecondaryVisible ? 'Primary & Secondary' : 'Primary Contact' }}
          </p>
        </div>
      </div>

      <div class="flex items-center gap-3.5 rounded-xl border border-slate-200 bg-white p-4">
        <div
          class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-purple-50 text-purple-600"
        >
          <UIcon name="i-lucide-folder" class="h-5 w-5" />
        </div>
        <div>
          <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
            Uploaded Documents
          </p>
          <p class="text-sm font-bold text-slate-900">{{ uploadedDocs.length }} File</p>
          <p class="text-[11px] text-slate-500">Company Resources</p>
        </div>
      </div>

      <div class="flex items-center gap-3.5 rounded-xl border border-slate-200 bg-white p-4">
        <div
          class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-amber-50 text-amber-600"
        >
          <UIcon name="i-lucide-message-square" class="h-5 w-5" />
        </div>
        <div>
          <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
            Internal Notes
          </p>
          <p class="text-sm font-bold text-slate-900">{{ notesList.length }} Entry</p>
          <p class="text-[11px] text-slate-500">Remarks</p>
        </div>
      </div>
    </div>

    <!-- Contacts 2-Column -->
    <div class="grid grid-cols-1 gap-4" :class="isSecondaryVisible ? 'lg:grid-cols-2' : ''">
      <!-- Primary Contact -->
      <section class="rounded-xl border border-slate-200 bg-white p-5">
        <div class="mb-4 flex items-center justify-between gap-2">
          <div class="flex items-center gap-2">
            <UIcon name="i-lucide-user" class="h-4 w-4 text-slate-500" />
            <h2 class="text-sm font-bold text-slate-900">
              {{ getPrimaryContactLabel(partnerTypeName) }}
            </h2>
          </div>
          <span
            class="rounded-full bg-blue-50 px-2.5 py-0.5 text-[10px] font-semibold text-blue-700"
          >
            Primary Contact
          </span>
        </div>

        <div v-if="detail.contacts.primary" class="grid grid-cols-1 gap-3.5 sm:grid-cols-2">
          <div>
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">Name</p>
            <p
              class="mt-0.5"
              :class="
                isEmpty(detail.contacts.primary.name)
                  ? 'text-xs font-medium text-rose-600'
                  : 'text-sm text-slate-700'
              "
            >
              {{
                isEmpty(detail.contacts.primary.name) ? 'Belum diisi' : detail.contacts.primary.name
              }}
            </p>
          </div>
          <div>
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
              Honorific / Salutation
            </p>
            <p
              class="mt-0.5"
              :class="
                isEmpty(detail.contacts.primary.honorific)
                  ? 'text-xs font-medium text-rose-600'
                  : 'text-sm text-slate-700'
              "
            >
              {{
                isEmpty(detail.contacts.primary.honorific)
                  ? 'Belum diisi'
                  : detail.contacts.primary.honorific
              }}
            </p>
          </div>
          <div>
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">Position</p>
            <p
              class="mt-0.5"
              :class="
                isEmpty(detail.contacts.primary.position)
                  ? 'text-xs font-medium text-rose-600'
                  : 'text-sm text-slate-700'
              "
            >
              {{
                isEmpty(detail.contacts.primary.position)
                  ? 'Belum diisi'
                  : detail.contacts.primary.position
              }}
            </p>
          </div>
          <div>
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
              Phone Number
            </p>
            <p
              class="mt-0.5"
              :class="
                isEmpty(detail.contacts.primary.phone_number)
                  ? 'text-xs font-medium text-rose-600'
                  : 'text-sm text-slate-700'
              "
            >
              {{
                isEmpty(detail.contacts.primary.phone_number)
                  ? 'Belum diisi'
                  : detail.contacts.primary.phone_number
              }}
            </p>
          </div>
          <div class="sm:col-span-2">
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">Email</p>
            <p
              class="mt-0.5"
              :class="
                isEmpty(detail.contacts.primary.email)
                  ? 'text-xs font-medium text-rose-600'
                  : 'text-sm text-slate-700'
              "
            >
              {{
                isEmpty(detail.contacts.primary.email)
                  ? 'Belum diisi'
                  : detail.contacts.primary.email
              }}
            </p>
          </div>
        </div>
        <div
          v-else-if="isPrimaryReq"
          class="rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-xs text-rose-700"
        >
          <p class="font-bold">Data masih kosong, harap lengkapi data.</p>
          <p class="mt-0.5">Primary Contact wajib diisi untuk tipe partner ini.</p>
        </div>
        <p v-else class="text-xs text-slate-400">Opsional untuk status Partner With Distributor.</p>
      </section>

      <!-- Secondary Contact -->
      <section v-if="isSecondaryVisible" class="rounded-xl border border-slate-200 bg-white p-5">
        <div class="mb-4 flex items-center justify-between gap-2">
          <div class="flex items-center gap-2">
            <UIcon name="i-lucide-users" class="h-4 w-4 text-slate-500" />
            <h2 class="text-sm font-bold text-slate-900">
              {{ getSecondaryContactLabel(partnerTypeName) }}
            </h2>
          </div>
          <span
            class="rounded-full bg-purple-50 px-2.5 py-0.5 text-[10px] font-semibold text-purple-700"
          >
            Secondary Contact
          </span>
        </div>

        <div v-if="detail.contacts.secondary" class="grid grid-cols-1 gap-3.5 sm:grid-cols-2">
          <div>
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">Name</p>
            <p
              class="mt-0.5"
              :class="
                isEmpty(detail.contacts.secondary.name)
                  ? 'text-xs font-medium text-rose-600'
                  : 'text-sm text-slate-700'
              "
            >
              {{
                isEmpty(detail.contacts.secondary.name)
                  ? 'Belum diisi'
                  : detail.contacts.secondary.name
              }}
            </p>
          </div>
          <div>
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
              Honorific / Salutation
            </p>
            <p
              class="mt-0.5"
              :class="
                isEmpty(detail.contacts.secondary.honorific)
                  ? 'text-xs font-medium text-rose-600'
                  : 'text-sm text-slate-700'
              "
            >
              {{
                isEmpty(detail.contacts.secondary.honorific)
                  ? 'Belum diisi'
                  : detail.contacts.secondary.honorific
              }}
            </p>
          </div>
          <div v-if="showSecondaryCompanyName(partnerTypeName)" class="sm:col-span-2">
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
              Company Name
            </p>
            <p
              class="mt-0.5"
              :class="
                isEmpty(detail.contacts.secondary.company_name)
                  ? 'text-xs font-medium text-rose-600'
                  : 'text-sm text-slate-700'
              "
            >
              {{
                isEmpty(detail.contacts.secondary.company_name)
                  ? 'Belum diisi'
                  : detail.contacts.secondary.company_name
              }}
            </p>
          </div>
          <div>
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">Position</p>
            <p
              class="mt-0.5"
              :class="
                isEmpty(detail.contacts.secondary.position)
                  ? 'text-xs font-medium text-rose-600'
                  : 'text-sm text-slate-700'
              "
            >
              {{
                isEmpty(detail.contacts.secondary.position)
                  ? 'Belum diisi'
                  : detail.contacts.secondary.position
              }}
            </p>
          </div>
          <div>
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
              Phone Number
            </p>
            <p
              class="mt-0.5"
              :class="
                isEmpty(detail.contacts.secondary.phone_number)
                  ? 'text-xs font-medium text-rose-600'
                  : 'text-sm text-slate-700'
              "
            >
              {{
                isEmpty(detail.contacts.secondary.phone_number)
                  ? 'Belum diisi'
                  : detail.contacts.secondary.phone_number
              }}
            </p>
          </div>
          <div class="sm:col-span-2">
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">Email</p>
            <p
              class="mt-0.5"
              :class="
                isEmpty(detail.contacts.secondary.email)
                  ? 'text-xs font-medium text-rose-600'
                  : 'text-sm text-slate-700'
              "
            >
              {{
                isEmpty(detail.contacts.secondary.email)
                  ? 'Belum diisi'
                  : detail.contacts.secondary.email
              }}
            </p>
          </div>
        </div>
        <div
          v-else
          class="rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-xs text-rose-700"
        >
          <p class="font-bold">Data masih kosong, harap lengkapi data.</p>
          <p class="mt-0.5">Secondary Contact belum diisi.</p>
        </div>
      </section>
    </div>

    <!-- Documents & Notes 2-Column -->
    <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">
      <section class="rounded-xl border border-slate-200 bg-white p-5 space-y-3">
        <div class="flex items-center gap-2">
          <span class="h-4 w-1 rounded-full bg-blue-600" />
          <UIcon name="i-lucide-paperclip" class="h-4 w-4 text-slate-500" />
          <h2 class="text-sm font-bold text-slate-900">Documents &amp; Resources</h2>
        </div>

        <div
          v-if="detail.resources.folder_link"
          class="flex items-center justify-between gap-3 rounded-lg border border-slate-200 bg-slate-50/70 px-3.5 py-2.5 text-xs"
        >
          <div class="min-w-0">
            <p class="font-semibold text-slate-800">Folder Link</p>
            <p class="truncate text-slate-500">{{ detail.resources.folder_link }}</p>
          </div>
          <a
            :href="normalizeUrl(detail.resources.folder_link)"
            target="_blank"
            rel="noopener noreferrer"
            class="inline-flex shrink-0 items-center gap-1 rounded-lg border border-slate-200 bg-white px-3 py-1.5 font-semibold text-slate-700 hover:bg-slate-50"
          >
            <UIcon name="i-lucide-external-link" class="h-3.5 w-3.5" />
            Open
          </a>
        </div>

        <div
          v-for="doc in uploadedDocs"
          :key="doc.id || doc.document_type"
          class="flex items-center justify-between gap-3 rounded-lg border border-slate-200 bg-white px-3.5 py-2.5 text-xs"
        >
          <div class="flex min-w-0 items-center gap-2.5">
            <UIcon
              :name="hasFile(doc) ? 'i-lucide-file-text' : 'i-lucide-link'"
              class="h-5 w-5 shrink-0"
              :class="hasFile(doc) ? 'text-rose-500' : 'text-blue-500'"
            />
            <div class="min-w-0">
              <p class="truncate font-semibold text-slate-800">
                {{ hasFile(doc) ? doc.file_name : doc.file_url || doc.document_type }}
              </p>
              <p class="text-[11px] text-slate-500">
                {{ doc.document_type }}
                <template v-if="hasFile(doc) && formatFileSize(doc.file_size)">
                  • {{ formatFileSize(doc.file_size) }}
                </template>
              </p>
            </div>
          </div>

          <!-- Ada file (baik dengan link atau tanpa link) -> Download -->
          <button
            v-if="hasFile(doc)"
            type="button"
            :disabled="cmsPartnershipStore.downloadingDocumentId === doc.id"
            class="inline-flex shrink-0 cursor-pointer items-center gap-1 rounded-lg border border-slate-200 bg-white px-3 py-1.5 font-semibold text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
            @click="handleDownload(doc)"
          >
            <UIcon
              :name="
                cmsPartnershipStore.downloadingDocumentId === doc.id
                  ? 'i-lucide-loader-2'
                  : 'i-lucide-download'
              "
              class="h-3.5 w-3.5"
              :class="{
                'animate-spin': cmsPartnershipStore.downloadingDocumentId === doc.id
              }"
            />
            Download
          </button>

          <!-- Hanya ada link, tanpa file -> Open Link -->
          <a
            v-else
            :href="normalizeUrl(doc.file_url)"
            target="_blank"
            rel="noopener noreferrer"
            class="inline-flex shrink-0 items-center gap-1 rounded-lg border border-slate-200 bg-white px-3 py-1.5 font-semibold text-slate-700 hover:bg-slate-50"
          >
            <UIcon name="i-lucide-external-link" class="h-3.5 w-3.5" />
            Open
          </a>
        </div>
        <div
          v-if="!detail.resources.folder_link && !uploadedDocs.length"
          class="rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-xs text-rose-700"
        >
          <div class="flex items-start gap-2">
            <UIcon name="i-lucide-alert-triangle" class="mt-0.5 h-4 w-4 shrink-0" />
            <div>
              <p class="font-bold">Data masih kosong, harap lengkapi data.</p>
              <p class="mt-0.5 text-rose-600">
                Belum ada dokumen atau tautan folder yang diunggah.
              </p>
            </div>
          </div>
        </div>
      </section>

      <section class="rounded-xl border border-slate-200 bg-white p-5 space-y-3">
        <div class="flex items-center gap-2">
          <span class="h-4 w-1 rounded-full bg-blue-600" />
          <UIcon name="i-lucide-file-pen" class="h-4 w-4 text-slate-500" />
          <h2 class="text-sm font-bold text-slate-900">Notes &amp; Remarks</h2>
        </div>

        <div
          v-if="notesList.length"
          class="space-y-2 rounded-lg bg-slate-50 p-3.5 text-xs text-slate-700"
        >
          <p v-for="(item, idx) in notesList" :key="idx">
            <span class="font-semibold text-slate-800">{{ item.type }}:</span>
            {{ item.note }}
          </p>
        </div>
        <p v-else class="text-xs text-slate-400">Tidak ada catatan tambahan.</p>
      </section>
    </div>
  </div>
</template>
