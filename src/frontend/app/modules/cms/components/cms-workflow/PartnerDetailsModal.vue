<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import type { CmsWorkflowStage } from '../../types/cms.types'
import type { CmsWorkflowItem } from '../../types/cmsWorkflow.types'
import { cmsWorkflowStageMeta } from '../../composables/useCmsPartnershipWorkflow'
import { formatCmsDate, formatCmsRelativeTime, getCmsInitials } from '../../utils/cmsFormat'
import { lockBodyScroll, unlockBodyScroll } from '../../utils/bodyScrollLock'
import { stageStyles } from './cmsWorkflow.styles'

interface Props {
  isOpen: boolean
  item: CmsWorkflowItem | null
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'close' | 'edit'): void
}>()

const panelRef = ref<HTMLElement | null>(null)
let scrollLocked = false

const stageDescriptor: Record<CmsWorkflowStage, string> = {
  Draft: 'Draft Preparation',
  Verification: 'Document Verification',
  Evaluation: 'Capability Evaluation',
  Active: 'Active Collaboration',
  Closed: 'Closed / Archived'
}

const style = computed(() =>
  props.item ? stageStyles[props.item.stage] : stageStyles.Draft
)

const stageLabel = computed(() => {
  if (!props.item) return ''
  const index = cmsWorkflowStageMeta.findIndex(meta => meta.stage === props.item?.stage)
  return `${stageDescriptor[props.item.stage]} (Stage ${index + 1} of ${cmsWorkflowStageMeta.length})`
})

const activeProjectLabel = computed(() => {
  if (!props.item) return '—'
  if (!props.item.hasActiveProject) return 'No'
  const count = Math.max(props.item.activeCount ?? 0, 0)
  return `Yes (${count} Active Engagement${count === 1 ? '' : 's'})`
})

const msaTone = computed(() => {
  if (props.item?.msaStatus === 'Signed & Audited') return 'text-emerald-600'
  if (props.item?.msaStatus === 'Pending') return 'text-amber-600'
  return 'text-slate-500'
})

const ndaTone = computed(() =>
  props.item?.ndaStatus === 'Verified' ? 'text-emerald-600' : 'text-amber-600'
)

const handleKeydown = (event: KeyboardEvent) => {
  if (event.key !== 'Escape') return
  event.stopPropagation()
  emit('close')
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

onBeforeUnmount(() => syncScrollLock(false))
</script>

<template>
  <Teleport to="body">
    <div
      v-if="isOpen && item"
      class="fixed inset-0 z-[100] flex items-start justify-center overflow-y-auto bg-slate-900/50 p-4 py-6 backdrop-blur-sm sm:items-center sm:py-8"
      role="presentation"
      @click.self="emit('close')"
    >
      <div
        ref="panelRef"
        role="dialog"
        aria-modal="true"
        aria-labelledby="partner-details-title"
        tabindex="-1"
        class="relative flex max-h-[90vh] w-full max-w-[640px] flex-col overflow-hidden rounded-xl bg-white shadow-2xl focus:outline-none"
      >
        <header class="flex shrink-0 items-start gap-3 border-b border-slate-100 px-5 py-4 sm:px-6">
          <span
            class="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border text-xs font-bold"
            :class="style.avatarClass"
          >
            {{ getCmsInitials(item.name) }}
          </span>

          <div class="min-w-0 flex-1">
            <h2
              id="partner-details-title"
              class="truncate text-sm font-semibold text-slate-900"
            >
              {{ item.name }}
            </h2>
            <p class="mt-1 flex items-center gap-1.5 text-[11px] text-slate-400">
              <span>{{ item.id }}</span>
              <span class="text-slate-300">•</span>
              <span class="truncate">{{ item.category }}</span>
            </p>
          </div>

          <span
            class="inline-flex shrink-0 items-center gap-1.5 rounded-full border px-2.5 py-1 text-[10px] font-semibold"
            :class="style.statusBadgeClass"
          >
            <span
              class="h-1.5 w-1.5 rounded-full"
              :class="style.dotClass"
            />
            {{ style.label }}
          </span>

          <button
            type="button"
            class="-mr-1 inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-slate-400 transition-colors hover:bg-slate-100 hover:text-slate-700"
            aria-label="Close partner details"
            @click="emit('close')"
          >
            <UIcon
              name="i-lucide-x"
              class="h-4 w-4"
            />
          </button>
        </header>

        <div class="min-h-0 flex-1 overflow-y-auto px-5 py-5 sm:px-6">
          <section>
            <h3 class="text-[10px] font-semibold tracking-[0.14em] text-slate-400 uppercase">
              Contract &amp; Overview
            </h3>

            <div class="mt-2.5 grid grid-cols-1 gap-x-6 gap-y-3.5 rounded-lg bg-slate-50 p-3.5 sm:grid-cols-2">
              <div class="min-w-0">
                <p class="text-[10px] text-slate-400">
                  Type
                </p>
                <p class="mt-1 truncate text-xs font-medium text-slate-800">
                  {{ item.partnerType || '—' }}
                </p>
              </div>
              <div class="min-w-0">
                <p class="text-[10px] text-slate-400">
                  Industry
                </p>
                <p class="mt-1 truncate text-xs font-medium text-slate-800">
                  {{ item.industry || '—' }}
                </p>
              </div>
              <div class="min-w-0">
                <p class="text-[10px] text-slate-400">
                  Contract End
                </p>
                <p class="mt-1 text-xs font-medium text-slate-800">
                  {{ formatCmsDate(item.contractEndDate) }}
                </p>
              </div>
              <div class="min-w-0">
                <p class="text-[10px] text-slate-400">
                  Active Project
                </p>
                <p class="mt-1 flex items-center gap-1.5 text-xs font-medium text-slate-800">
                  <span
                    class="h-1.5 w-1.5 shrink-0 rounded-full"
                    :class="item.hasActiveProject ? 'bg-emerald-500' : 'bg-slate-300'"
                  />
                  {{ activeProjectLabel }}
                </p>
              </div>
            </div>
          </section>

          <section class="mt-6">
            <h3 class="text-[10px] font-semibold tracking-[0.14em] text-slate-400 uppercase">
              Contact &amp; Representative
            </h3>

            <div class="mt-2.5 grid grid-cols-1 gap-x-6 gap-y-3.5 sm:grid-cols-2">
              <div class="min-w-0">
                <p class="text-[10px] text-slate-400">
                  Key Contact
                </p>
                <template v-if="item.keyContactName">
                  <p class="mt-1 truncate text-xs font-medium text-slate-800">
                    {{ item.keyContactName }}
                  </p>
                  <p
                    v-if="item.contactRole"
                    class="mt-0.5 truncate text-[10px] text-slate-400"
                  >
                    {{ item.contactRole }}
                  </p>
                </template>
                <p
                  v-else
                  class="mt-1 text-xs font-medium text-slate-400"
                >
                  —
                </p>
              </div>

              <div class="min-w-0">
                <p class="text-[10px] text-slate-400">
                  Email
                </p>
                <a
                  v-if="item.email"
                  :href="`mailto:${item.email}`"
                  class="mt-1 block truncate text-xs font-medium text-blue-600 transition-colors hover:text-blue-700 hover:underline"
                >
                  {{ item.email }}
                </a>
                <p
                  v-else
                  class="mt-1 text-xs font-medium text-slate-400"
                >
                  —
                </p>
                <p class="mt-0.5 text-[10px] text-slate-400">
                  Primary Channel
                </p>
              </div>

              <div class="min-w-0">
                <p class="text-[10px] text-slate-400">
                  Location
                </p>
                <p class="mt-1 truncate text-xs font-medium text-slate-800">
                  {{ item.location || '—' }}
                </p>
              </div>

              <div class="min-w-0">
                <p class="text-[10px] text-slate-400">
                  Internal Sponsor
                </p>
                <p class="mt-1 truncate text-xs font-medium text-slate-800">
                  {{ item.internalSponsor || '—' }}
                </p>
              </div>
            </div>
          </section>

          <section class="mt-6">
            <h3 class="text-[10px] font-semibold tracking-[0.14em] text-slate-400 uppercase">
              Workflow &amp; Compliance
            </h3>

            <div class="mt-2.5 divide-y divide-slate-100 overflow-hidden rounded-lg border border-slate-100">
              <div class="flex flex-wrap items-center justify-between gap-x-3 gap-y-1.5 px-3.5 py-2.5">
                <span class="text-[11px] text-slate-500">Current Stage</span>
                <span
                  class="ml-auto inline-flex items-center gap-1.5 rounded-full border px-2 py-0.5 text-[10px] font-semibold whitespace-nowrap"
                  :class="style.statusBadgeClass"
                >
                  <span
                    class="h-1.5 w-1.5 rounded-full"
                    :class="style.dotClass"
                  />
                  {{ stageLabel }}
                </span>
              </div>

              <div class="flex items-center justify-between gap-3 px-3.5 py-2.5">
                <span class="text-[11px] text-slate-500">MSA</span>
                <span
                  class="inline-flex items-center gap-1.5 text-[11px] font-semibold"
                  :class="msaTone"
                >
                  <UIcon
                    v-if="item.msaStatus === 'Signed & Audited'"
                    name="i-lucide-check"
                    class="h-3.5 w-3.5"
                  />
                  {{ item.msaStatus }}
                </span>
              </div>

              <div class="flex items-center justify-between gap-3 px-3.5 py-2.5">
                <span class="text-[11px] text-slate-500">NDA</span>
                <span
                  class="inline-flex items-center gap-1.5 text-[11px] font-semibold"
                  :class="ndaTone"
                >
                  <UIcon
                    v-if="item.ndaStatus === 'Verified'"
                    name="i-lucide-check"
                    class="h-3.5 w-3.5"
                  />
                  {{ item.ndaStatus }}
                </span>
              </div>
            </div>

            <div
              v-if="item.notes"
              class="mt-3 rounded-lg bg-slate-50 p-3.5"
            >
              <p class="text-[10px] text-slate-400">
                Notes
              </p>
              <p class="mt-1 whitespace-pre-line text-xs leading-5 text-slate-600">
                {{ item.notes }}
              </p>
            </div>
          </section>
        </div>

        <footer class="flex shrink-0 flex-col gap-2.5 border-t border-slate-100 px-5 py-3.5 sm:flex-row sm:items-center sm:justify-between sm:px-6">
          <p class="text-[11px] text-slate-400">
            Last updated {{ formatCmsRelativeTime(item.lastUpdated) }}
          </p>

          <div class="flex items-center justify-end gap-2">
            <UButton
              color="neutral"
              variant="outline"
              size="sm"
              label="Close"
              class="h-9 rounded-lg px-3.5 text-xs"
              @click="emit('close')"
            />
            <UButton
              color="primary"
              variant="solid"
              size="sm"
              icon="i-lucide-pencil"
              label="Edit Partner Details"
              class="h-9 rounded-lg px-3.5 text-xs"
              @click="emit('edit')"
            />
          </div>
        </footer>
      </div>
    </div>
  </Teleport>
</template>
