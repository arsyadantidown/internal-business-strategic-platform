<script setup lang="ts">
import { computed } from 'vue'
import type { PartnershipDetailData } from '~/modules/cms/types/cms-partnership.types'

interface Props {
  detail: PartnershipDetailData
}

const props = defineProps<Props>()

const latestPeriod = computed(() => props.detail.contract.periods[0] ?? null)
const ndaDoc = computed(
  () => props.detail.contract.documents.find((d) => d.document_type === 'NDA') ?? null
)
const pksDoc = computed(
  () => props.detail.contract.documents.find((d) => d.document_type === 'PKS') ?? null
)

const isEmpty = (val?: string | null) => !val || val.trim() === ''
const isDocMissing = (doc: { file_url: string | null; file_name: string | null } | null) =>
  !doc || (isEmpty(doc.file_url) && isEmpty(doc.file_name))

const completeDocCount = computed(
  () => (isDocMissing(ndaDoc.value) ? 0 : 1) + (isDocMissing(pksDoc.value) ? 0 : 1)
)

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

const formatFileSize = (bytes?: number | null) => {
  if (!bytes || bytes <= 0) return null
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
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
          class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-600"
        >
          <UIcon name="i-lucide-file-signature" class="h-5 w-5" />
        </div>
        <div>
          <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
            Contract Type
          </p>
          <p class="text-sm font-bold text-slate-900">
            {{ formatContractType(latestPeriod?.contract_type) }}
          </p>
          <p class="text-[11px] text-slate-500">Agreement Type</p>
        </div>
      </div>

      <div class="flex items-center gap-3.5 rounded-xl border border-slate-200 bg-white p-4">
        <div
          class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-purple-50 text-purple-600"
        >
          <UIcon name="i-lucide-shield-check" class="h-5 w-5" />
        </div>
        <div>
          <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
            Exclusivity Status
          </p>
          <p class="text-sm font-bold text-slate-900">
            {{ formatExclusivity(latestPeriod?.exclusivity_status) }}
          </p>
          <p class="text-[11px] text-slate-500">
            {{
              latestPeriod
                ? `Valid through ${formatDate(latestPeriod.end_date)}`
                : 'Periode belum diisi'
            }}
          </p>
        </div>
      </div>

      <div class="flex items-center gap-3.5 rounded-xl border border-slate-200 bg-white p-4">
        <div
          class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl"
          :class="
            completeDocCount === 2 ? 'bg-emerald-50 text-emerald-600' : 'bg-amber-50 text-amber-600'
          "
        >
          <UIcon name="i-lucide-file-check" class="h-5 w-5" />
        </div>
        <div>
          <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
            Legal Compliance
          </p>
          <p class="text-sm font-bold text-slate-900">{{ completeDocCount }} of 2 Complete</p>
          <p class="text-[11px] text-slate-500">
            {{ completeDocCount === 2 ? 'NDA & PKS lengkap' : 'Dokumen wajib belum lengkap' }}
          </p>
        </div>
      </div>
    </div>

    <!-- Contract Details -->
    <section class="rounded-xl border border-slate-200 bg-white p-5">
      <div class="mb-4 flex items-center gap-2">
        <span class="h-4 w-1 rounded-full bg-blue-600" />
        <UIcon name="i-lucide-file-text" class="h-4 w-4 text-slate-500" />
        <h2 class="text-sm font-bold text-slate-900">Contract Details</h2>
      </div>

      <div v-if="detail.contract.periods.length" class="space-y-3">
        <div
          v-for="period in detail.contract.periods"
          :key="period.id"
          class="grid grid-cols-1 gap-4 rounded-lg border border-slate-100 bg-slate-50/50 p-4 sm:grid-cols-4"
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
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">End Date</p>
            <p class="mt-0.5 text-sm font-medium text-slate-800">
              {{ formatDate(period.end_date) }}
            </p>
          </div>
          <div>
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
              New / Renewal
            </p>
            <span
              class="mt-1 inline-flex rounded-full bg-blue-50 px-2.5 py-0.5 text-xs font-semibold text-blue-700"
            >
              {{ formatContractType(period.contract_type) }}
            </span>
          </div>
          <div>
            <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
              Exclusivity Status
            </p>
            <span
              class="mt-1 inline-flex rounded-full bg-purple-50 px-2.5 py-0.5 text-xs font-semibold text-purple-700"
            >
              {{ formatExclusivity(period.exclusivity_status) }}
            </span>
          </div>
        </div>
      </div>
      <div
        v-else
        class="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-xs text-rose-700"
      >
        <p class="font-bold">Data masih kosong, harap lengkapi data.</p>
        <p class="mt-0.5">Periode kontrak belum diisi untuk partner ini.</p>
      </div>
    </section>

    <!-- NDA & PKS 2-Column Cards -->
    <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">
      <!-- NDA Card -->
      <section class="rounded-xl border border-slate-200 bg-white p-5">
        <div class="mb-4 flex items-center justify-between gap-2">
          <div class="flex items-center gap-2">
            <span class="h-4 w-1 rounded-full bg-blue-600" />
            <h2 class="text-sm font-bold text-slate-900">NDA (Non-Disclosure Agreement)</h2>
          </div>
          <span
            class="rounded-full px-2.5 py-0.5 text-[11px] font-semibold"
            :class="
              !isDocMissing(ndaDoc) ? 'bg-emerald-50 text-emerald-700' : 'bg-rose-50 text-rose-700'
            "
          >
            {{ !isDocMissing(ndaDoc) ? 'Yes' : 'Kosong' }}
          </span>
        </div>

        <template v-if="!isDocMissing(ndaDoc)">
          <div class="space-y-3 text-xs">
            <div v-if="ndaDoc?.file_url">
              <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                Document Link
              </p>
              <a
                :href="normalizeUrl(ndaDoc.file_url)"
                target="_blank"
                rel="noopener noreferrer"
                class="mt-1 inline-flex items-center gap-1 font-medium text-blue-600 hover:underline"
              >
                Tautan Dokumen NDA
                <UIcon name="i-lucide-external-link" class="h-3.5 w-3.5" />
              </a>
            </div>
            <div
              class="flex items-center justify-between gap-3 rounded-lg border border-slate-200 bg-slate-50/70 px-3.5 py-2.5"
            >
              <div class="flex min-w-0 items-center gap-2.5">
                <UIcon name="i-lucide-file-text" class="h-5 w-5 shrink-0 text-rose-500" />
                <div class="min-w-0">
                  <p class="truncate font-semibold text-slate-800">
                    {{ ndaDoc?.file_name || 'Dokumen NDA' }}
                  </p>
                  <p v-if="formatFileSize(ndaDoc?.file_size)" class="text-[11px] text-slate-500">
                    {{ formatFileSize(ndaDoc?.file_size) }}
                  </p>
                </div>
              </div>
              <a
                v-if="ndaDoc?.file_url"
                :href="normalizeUrl(ndaDoc.file_url)"
                target="_blank"
                rel="noopener noreferrer"
                class="inline-flex shrink-0 items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 font-semibold text-slate-700 hover:bg-slate-50"
              >
                <UIcon name="i-lucide-download" class="h-3.5 w-3.5" />
                Download
              </a>
            </div>
          </div>
        </template>
        <div v-else class="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3.5">
          <div class="flex items-start gap-2.5 text-rose-700">
            <UIcon name="i-lucide-alert-triangle" class="mt-0.5 h-4 w-4 shrink-0" />
            <div class="text-xs">
              <p class="font-bold">Data masih kosong, harap lengkapi data.</p>
              <p class="mt-0.5 text-rose-600">
                Link atau file NDA belum diunggah untuk partner ini.
              </p>
            </div>
          </div>
        </div>
      </section>

      <!-- PKS Card -->
      <section class="rounded-xl border border-slate-200 bg-white p-5">
        <div class="mb-4 flex items-center justify-between gap-2">
          <div class="flex items-center gap-2">
            <span class="h-4 w-1 rounded-full bg-blue-600" />
            <h2 class="text-sm font-bold text-slate-900">PKS (Perjanjian Kerja Sama)</h2>
          </div>
          <span
            class="rounded-full px-2.5 py-0.5 text-[11px] font-semibold"
            :class="
              !isDocMissing(pksDoc) ? 'bg-emerald-50 text-emerald-700' : 'bg-rose-50 text-rose-700'
            "
          >
            {{ !isDocMissing(pksDoc) ? 'Yes' : 'Kosong' }}
          </span>
        </div>

        <template v-if="!isDocMissing(pksDoc)">
          <div class="space-y-3 text-xs">
            <div v-if="pksDoc?.file_url">
              <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
                Document Link
              </p>
              <a
                :href="normalizeUrl(pksDoc.file_url)"
                target="_blank"
                rel="noopener noreferrer"
                class="mt-1 inline-flex items-center gap-1 font-medium text-blue-600 hover:underline"
              >
                Tautan Dokumen PKS
                <UIcon name="i-lucide-external-link" class="h-3.5 w-3.5" />
              </a>
            </div>
            <div
              class="flex items-center justify-between gap-3 rounded-lg border border-slate-200 bg-slate-50/70 px-3.5 py-2.5"
            >
              <div class="flex min-w-0 items-center gap-2.5">
                <UIcon name="i-lucide-file-text" class="h-5 w-5 shrink-0 text-rose-500" />
                <div class="min-w-0">
                  <p class="truncate font-semibold text-slate-800">
                    {{ pksDoc?.file_name || 'Dokumen PKS' }}
                  </p>
                  <p v-if="formatFileSize(pksDoc?.file_size)" class="text-[11px] text-slate-500">
                    {{ formatFileSize(pksDoc?.file_size) }}
                  </p>
                </div>
              </div>
              <a
                v-if="pksDoc?.file_url"
                :href="normalizeUrl(pksDoc.file_url)"
                target="_blank"
                rel="noopener noreferrer"
                class="inline-flex shrink-0 items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 font-semibold text-slate-700 hover:bg-slate-50"
              >
                <UIcon name="i-lucide-download" class="h-3.5 w-3.5" />
                Download
              </a>
            </div>
          </div>
        </template>
        <div v-else class="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3.5">
          <div class="flex items-start gap-2.5 text-rose-700">
            <UIcon name="i-lucide-alert-triangle" class="mt-0.5 h-4 w-4 shrink-0" />
            <div class="text-xs">
              <p class="font-bold">Data masih kosong, harap lengkapi data.</p>
              <p class="mt-0.5 text-rose-600">
                Link atau file PKS belum diunggah untuk partner ini.
              </p>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>
