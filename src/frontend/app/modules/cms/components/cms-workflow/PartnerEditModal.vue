<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import type { CmsPartnerType, CmsWorkflowStage } from '../../types/cms.types'
import type {
  CmsMsaStatus,
  CmsNdaStatus,
  CmsPartnerProfileInput,
  CmsWorkflowItem
} from '../../types/cmsWorkflow.types'
import { cmsWorkflowStageMeta } from '../../composables/useCmsPartnershipWorkflow'
import { cmsAuthorOptions } from '../../data/cms.data'
import {
  industries,
  locations,
  partnerTypes
} from '~/modules/partnership/components/partnership-list/partnership.data'
import { cmsControlClass, cmsControlStateClass } from '../../utils/cmsForm'
import { getCmsInitials } from '../../utils/cmsFormat'
import { lockBodyScroll, unlockBodyScroll } from '../../utils/bodyScrollLock'
import { stageStyles } from './cmsWorkflow.styles'
import CmsFormSection from '../cms-form/CmsFormSection.vue'
import CmsFormField from '../cms-form/CmsFormField.vue'

interface Props {
  isOpen: boolean
  item: CmsWorkflowItem | null
}

interface PartnerFormState {
  name: string
  partnerType: CmsPartnerType
  industry: string
  location: string
  contractEndDate: string
  hasActiveProject: boolean
  activeCount: number
  keyContactName: string
  contactRole: string
  email: string
  internalSponsor: string
  stage: CmsWorkflowStage
  msaStatus: CmsMsaStatus
  ndaStatus: CmsNdaStatus
  notes: string
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'save', payload: CmsPartnerProfileInput, stage: CmsWorkflowStage): void
}>()

const msaOptions: { label: string, value: CmsMsaStatus }[] = [
  { label: 'Not Started', value: 'Not Started' },
  { label: 'Pending', value: 'Pending' },
  { label: 'Signed & Audited', value: 'Signed & Audited' }
]

const ndaOptions: { label: string, value: CmsNdaStatus }[] = [
  { label: 'Pending', value: 'Pending' },
  { label: 'Verified', value: 'Verified' }
]

const stageOptions = cmsWorkflowStageMeta.map(meta => ({
  label: meta.label,
  value: meta.stage
}))

const blankForm = (): PartnerFormState => ({
  name: '',
  partnerType: 'Other',
  industry: '',
  location: '',
  contractEndDate: '',
  hasActiveProject: false,
  activeCount: 0,
  keyContactName: '',
  contactRole: '',
  email: '',
  internalSponsor: '',
  stage: 'Draft',
  msaStatus: 'Not Started',
  ndaStatus: 'Pending',
  notes: ''
})

const form = ref<PartnerFormState>(blankForm())
const baseline = ref('')
const touched = ref({ name: false, email: false })
const submitAttempted = ref(false)
const isSaving = ref(false)
const showDiscard = ref(false)

const panelRef = ref<HTMLElement | null>(null)
let scrollLocked = false
let saveTimer: number | null = null

const serialize = () => JSON.stringify(form.value)

const populate = () => {
  const item = props.item
  if (!item) {
    form.value = blankForm()
    baseline.value = serialize()
    return
  }

  form.value = {
    name: item.name,
    partnerType: item.partnerType,
    industry: item.industry,
    location: item.location,
    contractEndDate: item.contractEndDate,
    hasActiveProject: item.hasActiveProject,
    activeCount: item.activeCount,
    keyContactName: item.keyContactName,
    contactRole: item.contactRole,
    email: item.email,
    internalSponsor: item.internalSponsor,
    stage: item.stage,
    msaStatus: item.msaStatus,
    ndaStatus: item.ndaStatus,
    notes: item.notes
  }

  touched.value = { name: false, email: false }
  submitAttempted.value = false
  isSaving.value = false
  showDiscard.value = false
  baseline.value = serialize()
}

watch(
  [() => props.isOpen, () => props.item?.id],
  ([isOpen]) => {
    if (isOpen) populate()
  },
  { immediate: true }
)

const currentStageStyle = computed(() => stageStyles[form.value.stage])

const stageMenuItems = computed(() =>
  cmsWorkflowStageMeta.map(meta => ({
    label: meta.label,
    dotClass: stageStyles[meta.stage].dotClass,
    onSelect: () => {
      form.value.stage = meta.stage
    }
  }))
)

const isDirty = computed(() => serialize() !== baseline.value)

const nameError = computed(() =>
  form.value.name.trim().length < 2 ? 'Partner name is required.' : ''
)

const emailError = computed(() => {
  const value = form.value.email.trim()
  if (!value) return ''
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value) ? '' : 'Enter a valid email address.'
})

const nameErrorVisible = computed(
  () => (touched.value.name || submitAttempted.value) && Boolean(nameError.value)
)

const emailErrorVisible = computed(
  () => (touched.value.email || submitAttempted.value) && Boolean(emailError.value)
)

const hasErrors = computed(() => Boolean(nameError.value || emailError.value))

const canSave = computed(() => isDirty.value && !hasErrors.value && !isSaving.value)

const requestClose = () => {
  if (isSaving.value) return
  if (isDirty.value) {
    showDiscard.value = true
    return
  }
  emit('close')
}

const confirmDiscard = () => {
  showDiscard.value = false
  emit('close')
}

const handleKeydown = (event: KeyboardEvent) => {
  if (event.key !== 'Escape') return
  event.stopPropagation()

  if (
    import.meta.client
      && document.querySelector('[role="menu"][data-state="open"], [role="listbox"][data-state="open"]')
  ) {
    return
  }

  if (showDiscard.value) {
    showDiscard.value = false
    return
  }

  requestClose()
}

const syncScrollLock = (isOpen: boolean) => {
  if (isOpen && !scrollLocked) {
    lockBodyScroll()
    scrollLocked = true
    if (import.meta.client) window.addEventListener('keydown', handleKeydown)
    return
  }

  if (!isOpen && scrollLocked) {
    unlockBodyScroll()
    scrollLocked = false
    if (import.meta.client) window.removeEventListener('keydown', handleKeydown)
  }
}

watch(
  () => props.isOpen,
  (isOpen) => {
    syncScrollLock(isOpen)
    if (isOpen) nextTick(() => panelRef.value?.focus())
  },
  { immediate: true }
)

onBeforeUnmount(() => {
  syncScrollLock(false)
  if (saveTimer !== null) window.clearTimeout(saveTimer)
})

const handleSave = () => {
  submitAttempted.value = true
  touched.value = { name: true, email: true }

  if (!props.item || !canSave.value) return

  const payload: CmsPartnerProfileInput = {
    name: form.value.name.trim(),
    partnerType: form.value.partnerType,
    industry: form.value.industry,
    location: form.value.location,
    contractEndDate: form.value.contractEndDate,
    hasActiveProject: form.value.hasActiveProject,
    activeCount: form.value.hasActiveProject
      ? Math.max(1, Math.floor(Number(form.value.activeCount) || 0))
      : 0,
    keyContactName: form.value.keyContactName.trim(),
    contactRole: form.value.contactRole.trim(),
    email: form.value.email.trim(),
    internalSponsor: form.value.internalSponsor,
    msaStatus: form.value.msaStatus,
    ndaStatus: form.value.ndaStatus,
    notes: form.value.notes.trim()
  }

  const nextStage = form.value.stage
  isSaving.value = true

  saveTimer = window.setTimeout(() => {
    saveTimer = null
    isSaving.value = false
    emit('save', payload, nextStage)
  }, 450)
}
</script>

<template>
  <Teleport to="body">
    <div
      v-if="isOpen && item"
      class="fixed inset-0 z-[100] flex items-start justify-center overflow-y-auto bg-slate-900/50 p-4 py-6 backdrop-blur-sm sm:items-center sm:py-8"
      role="presentation"
      @click.self="requestClose"
    >
      <div
        ref="panelRef"
        role="dialog"
        aria-modal="true"
        aria-labelledby="partner-edit-title"
        tabindex="-1"
        class="relative flex max-h-[90vh] w-full max-w-[680px] flex-col overflow-hidden rounded-xl bg-white shadow-2xl focus:outline-none"
      >
        <header class="flex shrink-0 items-start gap-3 border-b border-slate-100 px-5 py-4 sm:px-6">
          <span
            class="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border text-xs font-bold"
            :class="currentStageStyle.avatarClass"
          >
            {{ getCmsInitials(form.name || item.name) }}
          </span>

          <div class="min-w-0 flex-1">
            <div class="flex flex-wrap items-center gap-2">
              <h2
                id="partner-edit-title"
                class="text-sm font-semibold text-slate-900"
              >
                Edit Partner Details
              </h2>

              <UDropdownMenu
                :items="stageMenuItems"
                :content="{ align: 'start' }"
                :ui="{ content: 'z-[120]' }"
              >
                <button
                  type="button"
                  class="inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[10px] font-semibold transition-colors"
                  :class="currentStageStyle.statusBadgeClass"
                  aria-label="Change workflow stage"
                >
                  <span
                    class="h-1.5 w-1.5 rounded-full"
                    :class="currentStageStyle.dotClass"
                  />
                  {{ form.stage }}
                  <UIcon
                    name="i-lucide-chevron-down"
                    class="h-3 w-3 opacity-60"
                  />
                </button>

                <template #item-leading="{ item: option }">
                  <span
                    class="mx-1 inline-block h-1.5 w-1.5 rounded-full"
                    :class="option.dotClass"
                  />
                </template>
              </UDropdownMenu>
            </div>

            <p class="mt-1 text-[11px] leading-4 text-slate-400">
              Perbarui informasi kontrak, perwakilan, dan kepatuhan partner
              {{ item.name }} ({{ item.id }})
            </p>
          </div>

          <button
            type="button"
            class="-mr-1 inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-slate-400 transition-colors hover:bg-slate-100 hover:text-slate-700"
            aria-label="Close edit partner details"
            @click="requestClose"
          >
            <UIcon
              name="i-lucide-x"
              class="h-4 w-4"
            />
          </button>
        </header>

        <div class="min-h-0 flex-1 space-y-3 overflow-y-auto bg-slate-50/50 px-5 py-5 sm:px-6">
          <CmsFormSection
            title="Contract &amp; Overview"
            icon="i-lucide-file-text"
          >
            <CmsFormField
              label="Partner Name"
              html-for="partner-name"
              required
              :error="nameErrorVisible ? nameError : ''"
            >
              <input
                id="partner-name"
                v-model="form.name"
                type="text"
                :class="[cmsControlClass, cmsControlStateClass(nameErrorVisible), 'h-9']"
                :aria-invalid="nameErrorVisible"
                @blur="touched.name = true"
              >
            </CmsFormField>

            <CmsFormField
              label="Partner Type"
              html-for="partner-type"
            >
              <select
                id="partner-type"
                v-model="form.partnerType"
                :class="[cmsControlClass, cmsControlStateClass(false), 'h-9']"
              >
                <option
                  v-for="option in partnerTypes"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </CmsFormField>

            <CmsFormField
              label="Industry"
              html-for="partner-industry"
            >
              <select
                id="partner-industry"
                v-model="form.industry"
                :class="[cmsControlClass, cmsControlStateClass(false), 'h-9']"
              >
                <option
                  v-for="option in industries"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </CmsFormField>

            <CmsFormField
              label="Contract End Date"
              html-for="partner-contract-end"
            >
              <input
                id="partner-contract-end"
                v-model="form.contractEndDate"
                type="date"
                :class="[cmsControlClass, cmsControlStateClass(false), 'h-9']"
              >
            </CmsFormField>

            <CmsFormField
              label="Active Engagements"
              full
            >
              <div class="flex flex-col gap-2 rounded-lg border border-slate-200 bg-slate-50/60 p-3 sm:flex-row sm:items-center sm:justify-between">
                <label class="flex items-center gap-2 text-xs font-medium text-slate-700">
                  <input
                    v-model="form.hasActiveProject"
                    type="checkbox"
                    class="h-4 w-4 rounded border-slate-300 accent-blue-600"
                  >
                  Has Active Engagements
                </label>

                <div class="flex items-center gap-2">
                  <label
                    for="partner-active-count"
                    class="text-[11px] text-slate-500"
                  >
                    Active Count
                  </label>
                  <input
                    id="partner-active-count"
                    v-model.number="form.activeCount"
                    type="number"
                    min="0"
                    step="1"
                    :disabled="!form.hasActiveProject"
                    class="h-8 w-20 rounded-lg border border-slate-200 bg-white px-2 text-xs text-slate-800 transition-colors focus:border-blue-500 focus:ring-1 focus:ring-blue-500 focus:outline-none disabled:cursor-not-allowed disabled:bg-slate-100 disabled:text-slate-400"
                  >
                </div>
              </div>
            </CmsFormField>
          </CmsFormSection>

          <CmsFormSection
            title="Contact &amp; Representative"
            icon="i-lucide-contact"
          >
            <CmsFormField
              label="Key Contact Name"
              html-for="partner-contact-name"
            >
              <input
                id="partner-contact-name"
                v-model="form.keyContactName"
                type="text"
                :class="[cmsControlClass, cmsControlStateClass(false), 'h-9']"
              >
            </CmsFormField>

            <CmsFormField
              label="Contact Role / Position"
              html-for="partner-contact-role"
            >
              <input
                id="partner-contact-role"
                v-model="form.contactRole"
                type="text"
                :class="[cmsControlClass, cmsControlStateClass(false), 'h-9']"
              >
            </CmsFormField>

            <CmsFormField
              label="Email Address"
              html-for="partner-email"
              :error="emailErrorVisible ? emailError : ''"
            >
              <input
                id="partner-email"
                v-model="form.email"
                type="email"
                :class="[cmsControlClass, cmsControlStateClass(emailErrorVisible), 'h-9']"
                :aria-invalid="emailErrorVisible"
                @blur="touched.email = true"
              >
            </CmsFormField>

            <CmsFormField
              label="Location / Office"
              html-for="partner-location"
            >
              <select
                id="partner-location"
                v-model="form.location"
                :class="[cmsControlClass, cmsControlStateClass(false), 'h-9']"
              >
                <option
                  v-for="option in locations"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </CmsFormField>

            <CmsFormField
              label="Internal Sponsor"
              html-for="partner-sponsor"
              full
            >
              <select
                id="partner-sponsor"
                v-model="form.internalSponsor"
                :class="[cmsControlClass, cmsControlStateClass(false), 'h-9']"
              >
                <option value="">
                  Unassigned
                </option>
                <option
                  v-for="option in cmsAuthorOptions"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </CmsFormField>
          </CmsFormSection>

          <CmsFormSection
            title="Workflow &amp; Compliance"
            icon="i-lucide-shield-check"
          >
            <CmsFormField
              label="Workflow Stage"
              html-for="partner-stage"
              full
            >
              <select
                id="partner-stage"
                v-model="form.stage"
                :class="[cmsControlClass, cmsControlStateClass(false), 'h-9']"
              >
                <option
                  v-for="option in stageOptions"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </CmsFormField>

            <CmsFormField
              label="MSA Status"
              html-for="partner-msa"
            >
              <select
                id="partner-msa"
                v-model="form.msaStatus"
                :class="[cmsControlClass, cmsControlStateClass(false), 'h-9']"
              >
                <option
                  v-for="option in msaOptions"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </CmsFormField>

            <CmsFormField
              label="NDA Status"
              html-for="partner-nda"
            >
              <select
                id="partner-nda"
                v-model="form.ndaStatus"
                :class="[cmsControlClass, cmsControlStateClass(false), 'h-9']"
              >
                <option
                  v-for="option in ndaOptions"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </option>
              </select>
            </CmsFormField>

            <CmsFormField
              label="Notes"
              html-for="partner-notes"
              full
            >
              <textarea
                id="partner-notes"
                v-model="form.notes"
                rows="3"
                placeholder="Add internal notes about this partner..."
                :class="[cmsControlClass, cmsControlStateClass(false), 'resize-y py-2']"
              />
            </CmsFormField>
          </CmsFormSection>
        </div>

        <footer class="flex shrink-0 flex-col gap-2.5 border-t border-slate-100 px-5 py-3.5 sm:flex-row sm:items-center sm:justify-between sm:px-6">
          <p class="flex items-center gap-1.5 text-[11px] text-slate-400">
            <UIcon
              name="i-lucide-info"
              class="h-3.5 w-3.5 shrink-0"
            />
            Perubahan akan tercatat di log audit
          </p>

          <div class="flex items-center justify-end gap-2">
            <UButton
              color="neutral"
              variant="outline"
              size="sm"
              label="Cancel"
              class="h-9 rounded-lg px-3.5 text-xs"
              :disabled="isSaving"
              @click="requestClose"
            />
            <UButton
              color="primary"
              variant="solid"
              size="sm"
              icon="i-lucide-check"
              label="Save Changes"
              class="h-9 rounded-lg px-3.5 text-xs"
              :loading="isSaving"
              :disabled="!canSave"
              @click="handleSave"
            />
          </div>
        </footer>
      </div>
    </div>
  </Teleport>

  <Teleport to="body">
    <div
      v-if="showDiscard"
      class="fixed inset-0 z-[110] flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-sm"
      role="presentation"
      @click.self="showDiscard = false"
    >
      <div
        role="alertdialog"
        aria-modal="true"
        aria-labelledby="partner-discard-title"
        aria-describedby="partner-discard-desc"
        class="w-full max-w-sm rounded-xl bg-white p-5 shadow-2xl"
      >
        <h2
          id="partner-discard-title"
          class="text-sm font-semibold text-slate-900"
        >
          Discard changes?
        </h2>
        <p
          id="partner-discard-desc"
          class="mt-1.5 text-xs leading-5 text-slate-500"
        >
          Your unsaved partner changes will be lost.
        </p>

        <div class="mt-4 flex items-center justify-end gap-2">
          <UButton
            color="neutral"
            variant="outline"
            label="Keep editing"
            @click="showDiscard = false"
          />
          <UButton
            color="error"
            variant="solid"
            label="Discard"
            @click="confirmDiscard"
          />
        </div>
      </div>
    </div>
  </Teleport>
</template>
