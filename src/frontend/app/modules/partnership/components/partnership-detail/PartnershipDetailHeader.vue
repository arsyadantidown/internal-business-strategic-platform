<script setup lang="ts">
import { computed } from 'vue'
import type { PartnershipDetailData } from '~/modules/cms/types/cms-partnership.types'
import { showPartnerLabel } from '~/modules/cms/data/partnership.data'

interface Props {
  detail: PartnershipDetailData
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'back'): void
}>()

const partnerTypeName = computed(() => props.detail.partner_identity.partner_type.name || '')
const isComplete = computed(() => props.detail.completion_status?.status === 'COMPLETE')

const initials = computed(() => {
  const name =
    props.detail.partner_identity.company_brand ||
    props.detail.partner_identity.company_legal_name ||
    'PT'
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((word) => word[0]?.toUpperCase() || '')
    .join('')
})
</script>

<template>
  <header class="space-y-4">
    <!-- Breadcrumb -->
    <nav class="flex items-center gap-1.5 text-xs text-slate-500">
      <span>Partnership</span>
      <UIcon name="i-lucide-chevron-right" class="h-3.5 w-3.5 text-slate-400" />
      <span>Partner Directory</span>
      <UIcon name="i-lucide-chevron-right" class="h-3.5 w-3.5 text-slate-400" />
      <span class="font-medium text-slate-800">
        {{ detail.partner_identity.company_legal_name }}
      </span>
    </nav>

    <!-- Main Header Row -->
    <div class="flex flex-wrap items-start justify-between gap-4">
      <div class="flex min-w-0 items-center gap-4">
        <div
          class="flex h-14 w-14 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-blue-500 to-indigo-600 text-lg font-bold text-white shadow-sm"
        >
          {{ initials }}
        </div>

        <div class="min-w-0">
          <p class="text-[11px] font-medium text-slate-400">
            {{ detail.id }}
          </p>
          <h1 class="truncate text-xl font-bold tracking-tight text-slate-900">
            {{ detail.partner_identity.company_legal_name }}
          </h1>
          <p class="truncate text-xs text-slate-500">
            {{ detail.partner_identity.company_brand }}
          </p>

          <!-- Badges -->
          <div class="mt-2 flex flex-wrap items-center gap-2">
            <span
              class="inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold"
              :class="
                isComplete
                  ? 'border-emerald-200 bg-emerald-50 text-emerald-700'
                  : 'border-rose-200 bg-rose-50 text-rose-700'
              "
            >
              <span
                class="h-1.5 w-1.5 rounded-full"
                :class="isComplete ? 'bg-emerald-500' : 'bg-rose-500'"
              />
              {{
                detail.partnership_status.register_status ||
                (isComplete ? 'Complete' : 'Incomplete')
              }}
            </span>

            <span
              class="inline-flex items-center gap-1 rounded-full border border-blue-200 bg-blue-50 px-2.5 py-0.5 text-[11px] font-semibold text-blue-700"
            >
              <UIcon name="i-lucide-star" class="h-3 w-3" />
              {{ detail.partner_identity.partner_category.name }}
            </span>

            <span
              class="inline-flex items-center rounded-full border border-purple-200 bg-purple-50 px-2.5 py-0.5 text-[11px] font-semibold text-purple-700"
            >
              {{ partnerTypeName }}
            </span>

            <span
              v-if="showPartnerLabel(partnerTypeName) && detail.partner_identity.partner_label"
              class="inline-flex items-center gap-1 rounded-full border border-slate-200 bg-slate-100 px-2.5 py-0.5 text-[11px] font-semibold text-slate-700"
            >
              {{ detail.partner_identity.partner_label }}
              <span class="font-normal text-slate-500">Partner Label</span>
            </span>
          </div>
        </div>
      </div>

      <button
        type="button"
        class="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 transition-colors hover:bg-slate-50 cursor-pointer"
        @click="emit('back')"
      >
        <UIcon name="i-lucide-arrow-left" class="h-3.5 w-3.5" />
        Back to Directory
      </button>
    </div>
  </header>
</template>
