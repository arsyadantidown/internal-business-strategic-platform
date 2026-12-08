<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { portfolioApi } from '~/modules/portofolio/api/portofolio.api'
import type { CmsContent } from '../../types/cms.types'
import {
  formatCmsCurrency,
  formatCmsDate,
  stripCmsHtml
} from '../../utils/cmsFormat'
import CmsDetailSection from './CmsDetailSection.vue'
import CmsDetailItem from './CmsDetailItem.vue'

interface Props {
  isOpen: boolean
  content: CmsContent | null
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'edit', content: CmsContent): void
}>()

const isLoading = ref(false)
const loadError = ref('')
const detail = ref<Record<string, any> | null>(null)

const parsePointList = (text?: string | null): string[] => {
  if (!text) return []
  return text
    .split(/\s*\|\s*|\n/)
    .map((s) => s.trim())
    .filter(Boolean)
}

const fetchDetail = async () => {
  if (!props.isOpen || !props.content) return
  if (props.content.kind !== 'portfolio') {
    detail.value = null
    return
  }

  isLoading.value = true
  loadError.value = ''
  try {
    const res = await portfolioApi.getProjectDetail(props.content.id)
    detail.value = res?.data ?? res ?? null
  } catch (err: any) {
    loadError.value =
      err?.response?.data?.message || err?.message || 'Failed to load project detail.'
    detail.value = null
  } finally {
    isLoading.value = false
  }
}

watch(
  () => [props.isOpen, props.content?.id] as const,
  ([open]) => {
    if (open) fetchDetail()
  },
  { immediate: true }
)

const challenges = computed(() => parsePointList(detail.value?.project_challenges))
const solutions = computed(() => parsePointList(detail.value?.project_solution))
const valueAfterTax = computed(() =>
  formatCmsCurrency(detail.value?.value_after_tax ?? detail.value?.financial?.value_after_tax)
)
const projectPeriod = computed(() => {
  const start = detail.value?.start_date ? formatCmsDate(detail.value.start_date) : null
  const end = detail.value?.end_date ? formatCmsDate(detail.value.end_date) : null

  if (!start && !end) return '—'
  return `${start || '—'} – ${end || '—'}`
})

const detailTabs = [
  { id: 'overview', label: 'Overview', target: 'overview-section' },
  { id: 'case-study', label: 'Case Study', target: 'case-study-section' },
  { id: 'tech-partners', label: 'Tech & Partners', target: 'tech-partners-section' },
  { id: 'media', label: 'Media & Documents', target: 'media-section' }
] as const
const activeTab = ref<(typeof detailTabs)[number]['id']>('overview')

const navigateToTab = (tab: (typeof detailTabs)[number]) => {
  activeTab.value = tab.id
  document.getElementById(tab.target)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

const techStackBadges = computed(() => {
  const ts = detail.value?.tech_stacks
  if (!ts) return []
  return [
    ...(ts.frontend || []).map((t: any) => t.name || t),
    ...(ts.backend || []).map((t: any) => t.name || t),
    ...(ts.data_storage || []).map((t: any) => t.name || t)
  ]
})

const productBadges = computed(() => (detail.value?.products || []).map((p: any) => p.name || p))

const toast = useToast()
const downloadingId = ref<string | null>(null)

const projectFiles = computed<any[]>(() => detail.value?.files || [])

const coverImageUrl = computed<string | null>(() => detail.value?.cover_image_url || null)

const galleryImages = computed(() => projectFiles.value.filter((f) => f.file_category === 'image'))

const caseStudyDoc = computed(
  () => projectFiles.value.find((f) => f.file_category === 'case_study') || null
)

const supportingDocs = computed(() =>
  projectFiles.value.filter((f) => f.file_category === 'document')
)

const handleDownloadDocument = async (file: any) => {
  if (!detail.value?.id || !file?.id || downloadingId.value) return
  downloadingId.value = file.id
  try {
    const res = await portfolioApi.downloadProjectFile(detail.value.id, file.id)
    if (res.success && res.data?.download_url) {
      const link = document.createElement('a')
      link.href = res.data.download_url
      link.download = res.data.file_name || file.file_name || 'document'
      link.target = '_blank'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
    }
  } catch (err: any) {
    toast.add({
      title: 'Download failed',
      description: err?.message || 'Failed to download file.',
      color: 'error'
    })
  } finally {
    downloadingId.value = null
  }
}
const getDocIconMeta = (file: any) => {
  const name = (file?.file_name || '').toLowerCase()
  const mime = (file?.mime_type || '').toLowerCase()

  if (name.endsWith('.pdf') || mime.includes('pdf')) {
    return {
      icon: 'i-lucide-file-text',
      badgeClass: 'bg-rose-50 text-rose-600',
      label: 'PDF'
    }
  }
  if (
    name.endsWith('.xlsx') ||
    name.endsWith('.xls') ||
    name.endsWith('.csv') ||
    mime.includes('spreadsheet') ||
    mime.includes('excel')
  ) {
    return {
      icon: 'i-lucide-file-spreadsheet',
      badgeClass: 'bg-emerald-50 text-emerald-600',
      label: 'Excel'
    }
  }
  if (name.endsWith('.docx') || name.endsWith('.doc') || mime.includes('word')) {
    return {
      icon: 'i-lucide-file-text',
      badgeClass: 'bg-blue-50 text-blue-600',
      label: 'Word'
    }
  }
  return {
    icon: 'i-lucide-file',
    badgeClass: 'bg-slate-100 text-slate-600',
    label: 'File'
  }
}
</script>

<template>
  <div
    v-if="isOpen && content"
    class="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-slate-950/60 p-3 font-sans backdrop-blur-sm sm:p-5"
    @click.self="emit('close')"
  >
    <div
      class="relative flex max-h-[calc(100vh-1.5rem)] w-full max-w-6xl flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl sm:max-h-[calc(100vh-2.5rem)]"
    >
      <header
        class="shrink-0 bg-gradient-to-r from-slate-950 via-blue-950 to-blue-800 px-5 py-5 text-white sm:px-7"
      >
        <div class="flex items-start justify-between gap-4">
          <div class="min-w-0">
            <p class="text-[10px] font-bold uppercase tracking-[0.16em] text-blue-100/70">
              {{ content.kind === 'portfolio' ? 'Portfolio' : 'Partnership' }} Detail ·
              {{ detail?.project_code || content.id }}
            </p>
            <h2 class="mt-1 truncate text-xl font-bold tracking-tight sm:text-2xl">
              {{ detail?.project_name || content.title }}
            </h2>
            <div class="mt-2 flex flex-wrap items-center gap-1.5">
              <span
                v-if="detail?.is_featured"
                class="inline-flex items-center gap-1 rounded-full bg-blue-500 px-2.5 py-1 text-[10px] font-semibold text-white"
              >
                <UIcon name="i-lucide-star" class="h-3 w-3" />
                Featured
              </span>
              <span
                v-if="detail?.project_status?.name"
                class="rounded-full bg-white/10 px-2.5 py-1 text-[10px] font-semibold text-white/90"
              >
                {{ detail.project_status.name }}
              </span>
              <span
                v-if="detail?.business_unit?.name"
                class="rounded-full bg-white/10 px-2.5 py-1 text-[10px] font-semibold text-white/90"
              >
                {{ detail.business_unit.name }}
              </span>
              <span
                v-if="detail?.year"
                class="rounded-full bg-white/10 px-2.5 py-1 text-[10px] font-semibold text-white/90"
              >
                {{ detail.year }}
              </span>
            </div>
          </div>

          <button
            type="button"
            class="shrink-0 rounded-lg p-2 text-white/70 transition-colors hover:bg-white/10 hover:text-white"
            aria-label="Close"
            @click="emit('close')"
          >
            <UIcon name="i-lucide-x" class="h-4 w-4" />
          </button>
        </div>

        <div v-if="detail" class="mt-4 grid grid-cols-2 gap-2 sm:grid-cols-4">
          <div class="rounded-xl border border-white/10 bg-white/[0.08] p-3">
            <p class="text-[10px] font-medium text-blue-100/70">
              Customer
            </p>
            <p class="mt-1 truncate text-xs font-semibold text-white">
              {{ detail.customer?.customer_name || '—' }}
            </p>
          </div>
          <div class="rounded-xl border border-white/10 bg-white/[0.08] p-3">
            <p class="text-[10px] font-medium text-blue-100/70">
              Value after tax
            </p>
            <p class="mt-1 truncate text-xs font-semibold text-white">
              {{ valueAfterTax }}
            </p>
          </div>
          <div class="rounded-xl border border-white/10 bg-white/[0.08] p-3">
            <p class="text-[10px] font-medium text-blue-100/70">
              Contract period
            </p>
            <p class="mt-1 truncate text-xs font-semibold text-white">
              {{ projectPeriod }}
            </p>
          </div>
          <div class="rounded-xl border border-white/10 bg-white/[0.08] p-3">
            <p class="text-[10px] font-medium text-blue-100/70">
              Project manager
            </p>
            <p class="mt-1 truncate text-xs font-semibold text-white">
              {{ detail.project_manager || '—' }}
            </p>
          </div>
        </div>
      </header>

      <nav
        v-if="detail && !isLoading && !loadError"
        class="shrink-0 overflow-x-auto border-b border-slate-200 bg-white px-4 sm:px-7"
        aria-label="Project detail sections"
      >
        <div class="flex min-w-max gap-5">
          <button
            v-for="tab in detailTabs"
            :key="tab.id"
            type="button"
            class="border-b-2 px-0.5 py-3 text-[11px] font-semibold transition-colors"
            :class="
              activeTab === tab.id
                ? 'border-blue-600 text-blue-700'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            "
            @click="navigateToTab(tab)"
          >
            {{ tab.label }}
          </button>
        </div>
      </nav>

      <div class="min-h-0 flex-1 overflow-y-auto bg-slate-50 p-4 sm:p-5">
        <!-- Loading -->
        <div v-if="isLoading" class="space-y-3 py-10 text-center">
          <UIcon name="i-lucide-loader-2" class="mx-auto h-7 w-7 animate-spin text-blue-600" />
          <p class="text-xs font-medium text-slate-500">Loading project details...</p>
        </div>

        <!-- Error -->
        <div
          v-else-if="loadError"
          class="rounded-xl border border-rose-200 bg-rose-50 p-6 text-center"
        >
          <p class="text-xs font-semibold text-rose-700">{{ loadError }}</p>
          <button
            type="button"
            class="mt-3 rounded-lg bg-rose-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-rose-700 cursor-pointer"
            @click="fetchDetail"
          >
            Retry
          </button>
        </div>

        <!-- Portfolio Detail Sections -->
        <div v-else-if="detail" class="space-y-3">
          <CmsDetailSection
            id="overview-section"
            title="Project Information"
            icon="i-lucide-briefcase"
            :grid-size="4"
            class="scroll-mt-3"
          >
            <CmsDetailItem label="Project Code" :value="detail.project_code || '-'" />
            <CmsDetailItem label="Project Name" :value="detail.project_name || '-'" />
            <CmsDetailItem label="Opportunity" :value="detail.opportunity || '-'" />
            <CmsDetailItem label="Year" :value="String(detail.year || '-')" />
            <CmsDetailItem label="Business Unit" :value="detail.business_unit?.name || '-'" />
            <CmsDetailItem label="Project Status" :value="detail.project_status?.name || '-'" />
            <CmsDetailItem label="Featured" :value="detail.is_featured ? 'Yes' : 'No'" />
          </CmsDetailSection>

          <CmsDetailSection
            title="Customer Information"
            icon="i-lucide-building-2"
            :grid-size="3"
          >
            <CmsDetailItem label="Customer Name" :value="detail.customer?.customer_name || '-'" />
            <CmsDetailItem label="Location" :value="detail.customer?.customer_location || '-'" />
            <CmsDetailItem label="Annual Revenue" :value="detail.customer?.annual_revenue || '-'" />
            <CmsDetailItem label="Industry" :value="detail.customer?.industry?.name || '-'" />
            <CmsDetailItem
              label="Company Size"
              :value="detail.customer?.company_size?.name || '-'"
            />
            <CmsDetailItem
              label="Customer Type"
              :value="detail.customer?.customer_type?.name || '-'"
            />
            <CmsDetailItem
              label="Legal Structure"
              :value="detail.customer?.legal_structure?.name || '-'"
            />
          </CmsDetailSection>

          <div class="grid grid-cols-1 gap-3 lg:grid-cols-2">
            <CmsDetailSection title="Contract & Governance" icon="i-lucide-file-text">
              <CmsDetailItem label="Contract Name" :value="detail.contract_name || '-'" />
              <CmsDetailItem label="Contract Number" :value="detail.contract_number || '-'" />
              <CmsDetailItem
                label="Start Date"
                :value="detail.start_date ? formatCmsDate(detail.start_date) : '-'"
              />
              <CmsDetailItem
                label="End Date"
                :value="detail.end_date ? formatCmsDate(detail.end_date) : '-'"
              />
              <CmsDetailItem label="Project Manager" :value="detail.project_manager || '-'" />
              <CmsDetailItem label="Account Manager" :value="detail.account_manager || '-'" />
            </CmsDetailSection>

            <CmsDetailSection title="Financial Information" icon="i-lucide-wallet">
              <div class="sm:col-span-2 rounded-lg bg-blue-50 px-3 py-2.5">
                <p class="text-[10px] font-medium text-slate-500">
                  Value after tax
                </p>
                <p class="mt-0.5 text-lg font-bold tracking-tight text-blue-600">
                  {{ valueAfterTax }}
                </p>
              </div>
              <CmsDetailItem
                label="Value Before Tax"
                :value="formatCmsCurrency(detail.value_before_tax)"
              />
              <CmsDetailItem
                label="Carry Over Value"
                :value="formatCmsCurrency(detail.carry_over_value)"
              />
              <CmsDetailItem label="COGS" :value="formatCmsCurrency(detail.financial?.cogs)" />
              <CmsDetailItem
                label="Operational Cost"
                :value="formatCmsCurrency(detail.financial?.operational_cost)"
              />
            </CmsDetailSection>
          </div>

          <CmsDetailSection
            id="case-study-section"
            title="Project Content & Case Study"
            icon="i-lucide-book-open"
            class="scroll-mt-3"
          >
            <CmsDetailItem label="Objective" :value="detail.project_objective || '-'" full />
            <CmsDetailItem
              label="Description"
              :value="stripCmsHtml(detail.project_description || '') || '-'"
              full
            />

            <CmsDetailItem label="Background" :value="detail.project_background || '-'" full />

            <div class="grid grid-cols-1 gap-3 sm:col-span-2 sm:grid-cols-2">
              <CmsDetailItem
                label="Challenges"
                :items="challenges"
                class="!border-red-200 !bg-gradient-to-br !from-red-50 !to-white shadow-sm"
              />

              <CmsDetailItem
                label="Solutions"
                :items="solutions"
                class="!border-emerald-200 !bg-gradient-to-br !from-emerald-50 !to-white shadow-sm"
              />
            </div>
            <div v-if="detail.success_metrics?.length" class="sm:col-span-2">
              <p class="text-[11px] font-semibold text-slate-400">Success Metrics</p>
              <div class="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-2">
                <div
                  v-for="(m, idx) in detail.success_metrics"
                  :key="idx"
                  class="rounded-lg border border-slate-200/80 bg-slate-50/60 p-2.5"
                >
                  <div class="text-sm font-bold text-blue-600">{{ m.success_metric_value }}</div>
                  <div class="text-[11px] text-slate-600">{{ m.success_metric_label }}</div>
                </div>
              </div>
            </div>
          </CmsDetailSection>

          <div
            id="tech-partners-section"
            class="grid scroll-mt-3 grid-cols-1 gap-3"
            :class="detail.partners?.length ? 'lg:grid-cols-2' : ''"
          >
            <CmsDetailSection title="Products & Tech Stacks" icon="i-lucide-cpu">
              <div class="sm:col-span-2">
                <p class="text-[10px] font-medium text-slate-500">Associated products</p>
                <div v-if="productBadges.length" class="mt-2 flex flex-wrap gap-1.5">
                  <span
                    v-for="prod in productBadges"
                    :key="prod"
                    class="rounded-md border border-blue-200 bg-blue-600 px-2.5 py-1 text-[10px] font-semibold text-white"
                  >
                    {{ prod }}
                  </span>
                </div>
                <p v-else class="mt-1 text-xs text-slate-500">—</p>
              </div>

              <div class="sm:col-span-2">
                <p class="text-[10px] font-medium text-slate-500">Tech stacks</p>
                <div v-if="techStackBadges.length" class="mt-2 flex flex-wrap gap-1.5">
                  <span
                    v-for="tech in techStackBadges"
                    :key="tech"
                    class="rounded-md border border-slate-200 bg-white px-2.5 py-1 text-[10px] font-semibold text-slate-700"
                  >
                    {{ tech }}
                  </span>
                </div>
                <p v-else class="mt-1 text-xs text-slate-500">—</p>
              </div>
            </CmsDetailSection>

            <CmsDetailSection
              v-if="detail.partners?.length"
              title="Involved Partners"
              icon="i-lucide-handshake"
              :grid-size="1"
            >
              <div class="space-y-2">
                <div
                  v-for="(p, idx) in detail.partners"
                  :key="idx"
                  class="flex items-center gap-3 rounded-lg border border-slate-200/80 bg-white px-3 py-2.5"
                >
                  <span
                    class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-blue-600 text-[10px] font-bold text-white"
                  >
                    {{ (p.partner_name || 'P').slice(0, 2).toUpperCase() }}
                  </span>
                  <div class="min-w-0 flex-1">
                    <p class="truncate text-xs font-semibold text-slate-800">
                      {{ p.partner_name || 'Partner' }}
                    </p>
                    <p class="mt-0.5 truncate text-[10px] text-slate-500">
                      {{ p.partner_contribution || '—' }}
                    </p>
                  </div>
                  <span
                    class="shrink-0 rounded-md border border-slate-200 px-2 py-1 text-[10px] font-semibold capitalize text-slate-600"
                  >
                    {{ p.partner_role || 'Partner' }}
                  </span>
                </div>
              </div>
            </CmsDetailSection>
          </div>

          <CmsDetailSection
            id="media-section"
            title="Media & Documents"
            icon="i-lucide-folder-open"
            :grid-size="1"
            class="scroll-mt-3"
          >
            <!-- Cover Image -->
            <div>
              <p class="text-[11px] font-semibold text-slate-400">Cover Image</p>
              <div
                v-if="coverImageUrl"
                class="mt-1.5 overflow-hidden rounded-xl border border-slate-200/80 bg-slate-50"
              >
                <img :src="coverImageUrl" alt="Cover Image" class="h-44 w-full object-cover" />
              </div>
              <p v-else class="mt-1 text-xs text-slate-500">-</p>
            </div>

            <!-- Supporting Images -->
            <div>
              <p class="text-[11px] font-semibold text-slate-400">Supporting Images</p>
              <div
                v-if="galleryImages.length"
                class="mt-1.5 grid grid-cols-2 gap-2.5 sm:grid-cols-3"
              >
                <div
                  v-for="img in galleryImages"
                  :key="img.id"
                  class="overflow-hidden rounded-lg border border-slate-200/80 bg-slate-50"
                >
                  <img
                    :src="img.file_url"
                    :alt="img.file_name || 'Supporting Image'"
                    class="h-24 w-full object-cover"
                  />
                </div>
              </div>
              <p v-else class="mt-1 text-xs text-slate-500">-</p>
            </div>

            <!-- Case Study Document -->
            <div>
              <p class="text-[11px] font-semibold text-slate-400">Case Study Document</p>
              <div
                v-if="caseStudyDoc"
                class="mt-1.5 flex items-center justify-between gap-3 rounded-lg border border-slate-200/80 bg-slate-50/60 px-3 py-2 text-xs"
              >
                <div class="flex min-w-0 items-center gap-2.5">
                  <span
                    class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg"
                    :class="getDocIconMeta(caseStudyDoc).badgeClass"
                  >
                    <UIcon :name="getDocIconMeta(caseStudyDoc).icon" class="h-4 w-4" />
                  </span>
                  <span class="truncate font-semibold text-slate-800">
                    {{ caseStudyDoc.file_name }}
                  </span>
                </div>
                <button
                  type="button"
                  :disabled="downloadingId === caseStudyDoc.id"
                  class="inline-flex h-7.5 shrink-0 items-center gap-1 rounded-md border border-slate-200 bg-white px-2.5 text-[11px] font-semibold text-slate-700 hover:bg-slate-50 cursor-pointer disabled:opacity-50"
                  @click="handleDownloadDocument(caseStudyDoc)"
                >
                  <UIcon
                    :name="
                      downloadingId === caseStudyDoc.id ? 'i-lucide-loader-2' : 'i-lucide-download'
                    "
                    class="h-3.5 w-3.5"
                    :class="{ 'animate-spin': downloadingId === caseStudyDoc.id }"
                  />
                  <span>Download</span>
                </button>
              </div>
              <p v-else class="mt-1 text-xs text-slate-500">-</p>
            </div>

            <!-- Supporting Documents -->
            <div>
              <p class="text-[11px] font-semibold text-slate-400">Supporting Documents</p>
              <div v-if="supportingDocs.length" class="mt-1.5 space-y-2">
                <div
                  v-for="doc in supportingDocs"
                  :key="doc.id"
                  class="flex items-center justify-between gap-3 rounded-lg border border-slate-200/80 bg-slate-50/60 px-3 py-2 text-xs"
                >
                  <div class="flex min-w-0 items-center gap-2.5">
                    <span
                      class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg"
                      :class="getDocIconMeta(doc).badgeClass"
                    >
                      <UIcon :name="getDocIconMeta(doc).icon" class="h-4 w-4" />
                    </span>
                    <span class="truncate font-semibold text-slate-800">
                      {{ doc.file_name }}
                    </span>
                  </div>
                  <button
                    type="button"
                    :disabled="downloadingId === doc.id"
                    class="inline-flex h-7.5 shrink-0 items-center gap-1 rounded-md border border-slate-200 bg-white px-2.5 text-[11px] font-semibold text-slate-700 hover:bg-slate-50 cursor-pointer disabled:opacity-50"
                    @click="handleDownloadDocument(doc)"
                  >
                    <UIcon
                      :name="downloadingId === doc.id ? 'i-lucide-loader-2' : 'i-lucide-download'"
                      class="h-3.5 w-3.5"
                      :class="{ 'animate-spin': downloadingId === doc.id }"
                    />
                    <span>Download</span>
                  </button>
                </div>
              </div>
              <p v-else class="mt-1 text-xs text-slate-500">-</p>
            </div>
          </CmsDetailSection>
        </div>
      </div>

      <!-- Footer -->
      <div
        class="flex shrink-0 items-center justify-end border-t border-slate-200 bg-white px-5 py-3 sm:px-7"
      >
        <button
          type="button"
          class="inline-flex h-9 items-center rounded-lg border border-slate-200 bg-white px-4 text-xs font-semibold text-slate-700 transition-colors hover:bg-slate-50"
          @click="emit('close')"
        >
          Close
        </button>
      </div>
    </div>
  </div>
</template>
