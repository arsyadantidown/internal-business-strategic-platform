<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import type {
  ContractEndPreset,
  LastUpdatedPreset,
  PartnershipAdvancedFilters
} from './partnership.types'
import { createAdvancedFilters, partnerTypes } from './partnership.data'

interface Props {
  modelValue: PartnershipAdvancedFilters
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'apply', value: PartnershipAdvancedFilters): void
  (e: 'close'): void
}>()

const isOpen = ref(true)

watch(isOpen, (value) => {
  if (!value) emit('close')
})

const draft = ref<PartnershipAdvancedFilters>({
  ...props.modelValue,
  partnerTypes: [...props.modelValue.partnerTypes]
})

const contractEndOptions: { value: ContractEndPreset, label: string }[] = [
  { value: 'any', label: 'Any time' },
  { value: '30', label: 'Next 30 days' },
  { value: '90', label: 'Next 90 days' },
  { value: '180', label: 'Next 180 days' },
  { value: 'custom', label: 'Custom range' }
]

const lastUpdatedOptions: { value: LastUpdatedPreset, label: string }[] = [
  { value: 'any', label: 'Any time' },
  { value: '7', label: 'Last 7 days' },
  { value: '30', label: 'Last 30 days' },
  { value: '90', label: 'Last 90 days' },
  { value: 'custom', label: 'Custom range' }
]

const partnerTypeOrder = [
  'Strategic Partner',
  'Implementation Partner',
  'Consulting Partner',
  'Reseller',
  'Technology Provider',
  'Other'
]

const orderedPartnerTypes = computed(() =>
  [...partnerTypes].sort((a, b) => {
    const aIndex = partnerTypeOrder.indexOf(a.value)
    const bIndex = partnerTypeOrder.indexOf(b.value)
    return (aIndex === -1 ? partnerTypeOrder.length : aIndex)
      - (bIndex === -1 ? partnerTypeOrder.length : bIndex)
  })
)

const activeProjectChoice = computed<'any' | 'with' | 'without'>({
  get() {
    if (draft.value.activeProjectWith && !draft.value.activeProjectWithout) return 'with'
    if (!draft.value.activeProjectWith && draft.value.activeProjectWithout) return 'without'
    return 'any'
  },
  set(value) {
    draft.value.activeProjectWith = value === 'with'
    draft.value.activeProjectWithout = value === 'without'
  }
})

const isPartnerTypeSelected = (value: string) => draft.value.partnerTypes.includes(value)

const contractEndError = computed(() => {
  if (draft.value.contractEndPreset !== 'custom') return ''
  const { contractEndStart: start, contractEndEnd: end } = draft.value
  return start && end && end < start ? 'End date cannot be earlier than the start date.' : ''
})

const lastUpdatedError = computed(() => {
  if (draft.value.lastUpdatedPreset !== 'custom') return ''
  const { lastUpdatedStart: start, lastUpdatedEnd: end } = draft.value
  return start && end && end < start ? 'End date cannot be earlier than the start date.' : ''
})

const hasDateError = computed(() => Boolean(contractEndError.value || lastUpdatedError.value))

const dateFieldUi = (invalid: boolean) => ({
  root: '!w-full',
  base: `!h-[44px] !w-full !rounded-lg !border !bg-white !px-3 !text-sm !text-slate-700 transition-colors focus:!outline-none focus:!ring-2 ${
    invalid
      ? '!border-rose-300 focus:!border-rose-500 focus:!ring-rose-500/15'
      : '!border-slate-200 focus:!border-primary focus:!ring-primary/15'
  }`
})

const modalUi = {
  content:
    'w-[calc(100vw-2rem)] max-w-[840px] divide-y-0 overflow-hidden rounded-2xl bg-white shadow-2xl ring-1 ring-slate-200',
  header: 'shrink-0 p-0',
  body: 'min-h-0 flex-1 overflow-y-auto p-0',
  footer: 'shrink-0 p-0'
}

const sectionLegendClass
  = 'block text-sm font-semibold tracking-wider text-slate-700 uppercase'

const radioUi = {
  root: '',
  fieldset: 'mt-0 flex flex-col gap-y-3',
  legend: sectionLegendClass,
  item: 'flex min-h-[30px] items-center',
  container: 'flex h-[30px] items-center',
  base: 'size-[18px] rounded-full bg-white ring-1 ring-slate-300 ring-inset transition-colors data-[state=checked]:ring-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/30 focus-visible:ring-offset-2',
  indicator: 'bg-primary after:size-[6px] after:bg-white',
  wrapper: 'ms-3',
  label: 'text-base'
}

const checkboxUi = {
  fieldset: 'mt-0 grid grid-cols-2 gap-x-6 gap-y-3',
  legend: `${sectionLegendClass} col-span-2`,
  item: 'flex min-h-[30px] items-center',
  container: 'flex h-[30px] items-center',
  base: 'size-[18px] rounded bg-white ring-1 ring-slate-300 ring-inset transition-colors data-[state=checked]:ring-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/30 focus-visible:ring-offset-2',
  indicator: 'bg-primary text-white',
  icon: 'size-3',
  wrapper: 'ms-3',
  label: 'text-base'
}

const apply = () => {
  if (hasDateError.value) return
  emit('apply', { ...draft.value, partnerTypes: [...draft.value.partnerTypes] })
}

const reset = () => {
  draft.value = createAdvancedFilters()
}
</script>

<template>
  <UModal
    v-model:open="isOpen"
    :ui="modalUi"
  >
    <template #header>
      <div class="flex h-[74px] w-full items-center justify-between gap-4 border-b border-slate-100 px-8">
        <div class="flex min-w-0 items-center gap-2">
          <UIcon
            name="i-lucide-sliders-horizontal"
            class="size-5 shrink-0 text-slate-700"
          />
          <h2 class="text-lg font-semibold text-slate-900">
            More Filters
          </h2>
        </div>
        <UButton
          icon="i-lucide-x"
          color="neutral"
          variant="ghost"
          size="sm"
          aria-label="Tutup"
          class="shrink-0 text-slate-400 hover:text-slate-600"
          @click="isOpen = false"
        />
      </div>
    </template>

    <template #body>
      <div class="px-8 pt-6 pb-8">
        <div class="grid grid-cols-1 gap-x-12 gap-y-6 md:grid-cols-2 md:gap-y-0">
          <section>
            <URadioGroup
              v-model="draft.contractEndPreset"
              :items="contractEndOptions"
              name="more-filters-contract-end"
              :ui="radioUi"
            >
              <template #legend>
                Contract End Date
              </template>
              <template #label="{ item }">
                <span
                  :class="
                    draft.contractEndPreset === item.value
                      ? 'font-medium text-slate-900'
                      : 'text-slate-600'
                  "
                >
                  {{ item.label }}
                </span>
              </template>
            </URadioGroup>

            <div
              v-if="draft.contractEndPreset === 'custom'"
              class="mt-3 rounded-xl border border-slate-100 bg-slate-50/70 p-3 sm:p-4"
            >
              <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <div>
                  <label class="mb-1.5 block text-sm font-medium text-slate-500">From</label>
                  <UInput
                    v-model="draft.contractEndStart"
                    type="date"
                    :max="draft.contractEndEnd || undefined"
                    variant="none"
                    size="lg"
                    class="w-full"
                    :ui="dateFieldUi(Boolean(contractEndError))"
                  />
                </div>
                <div>
                  <label class="mb-1.5 block text-sm font-medium text-slate-500">To</label>
                  <UInput
                    v-model="draft.contractEndEnd"
                    type="date"
                    :min="draft.contractEndStart || undefined"
                    variant="none"
                    size="lg"
                    class="w-full"
                    :ui="dateFieldUi(Boolean(contractEndError))"
                  />
                </div>
              </div>
              <p
                v-if="contractEndError"
                class="mt-3 flex items-center gap-1.5 text-sm font-medium text-rose-600"
              >
                <UIcon
                  name="i-lucide-circle-alert"
                  class="size-4"
                />
                {{ contractEndError }}
              </p>
            </div>
          </section>

          <section>
            <URadioGroup
              v-model="draft.lastUpdatedPreset"
              :items="lastUpdatedOptions"
              name="more-filters-last-updated"
              :ui="radioUi"
            >
              <template #legend>
                Last Updated
              </template>
              <template #label="{ item }">
                <span
                  :class="
                    draft.lastUpdatedPreset === item.value
                      ? 'font-medium text-slate-900'
                      : 'text-slate-600'
                  "
                >
                  {{ item.label }}
                </span>
              </template>
            </URadioGroup>

            <div
              v-if="draft.lastUpdatedPreset === 'custom'"
              class="mt-3 rounded-xl border border-slate-100 bg-slate-50/70 p-3 sm:p-4"
            >
              <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <div>
                  <label class="mb-1.5 block text-sm font-medium text-slate-500">From</label>
                  <UInput
                    v-model="draft.lastUpdatedStart"
                    type="date"
                    :max="draft.lastUpdatedEnd || undefined"
                    variant="none"
                    size="lg"
                    class="w-full"
                    :ui="dateFieldUi(Boolean(lastUpdatedError))"
                  />
                </div>
                <div>
                  <label class="mb-1.5 block text-sm font-medium text-slate-500">To</label>
                  <UInput
                    v-model="draft.lastUpdatedEnd"
                    type="date"
                    :min="draft.lastUpdatedStart || undefined"
                    variant="none"
                    size="lg"
                    class="w-full"
                    :ui="dateFieldUi(Boolean(lastUpdatedError))"
                  />
                </div>
              </div>
              <p
                v-if="lastUpdatedError"
                class="mt-3 flex items-center gap-1.5 text-sm font-medium text-rose-600"
              >
                <UIcon
                  name="i-lucide-circle-alert"
                  class="size-4"
                />
                {{ lastUpdatedError }}
              </p>
            </div>
          </section>

          <div class="h-px bg-slate-100 md:col-span-2 md:my-6" />

          <section>
            <UCheckboxGroup
              v-model="draft.partnerTypes"
              :items="orderedPartnerTypes"
              :ui="checkboxUi"
            >
              <template #legend>
                Partner Type
              </template>
              <template #label="{ item }">
                <span
                  :class="
                    isPartnerTypeSelected(item.value)
                      ? 'font-medium text-slate-900'
                      : 'text-slate-600'
                  "
                >
                  {{ item.label }}
                </span>
              </template>
            </UCheckboxGroup>
          </section>

          <section>
            <URadioGroup
              v-model="activeProjectChoice"
              :items="[
                { value: 'any', label: 'Any (Show all partners)' },
                { value: 'with', label: 'With Active Project' },
                { value: 'without', label: 'Without Active Project' }
              ]"
              name="more-filters-active-project"
              :ui="radioUi"
            >
              <template #legend>
                Has Active Project
              </template>
              <template #label="{ item }">
                <span
                  :class="
                    activeProjectChoice === item.value
                      ? 'font-medium text-slate-900'
                      : 'text-slate-600'
                  "
                >
                  {{ item.label }}
                </span>
              </template>
            </URadioGroup>
          </section>
        </div>
      </div>
    </template>

    <template #footer>
      <div class="flex w-full flex-col gap-3 border-t border-slate-100 bg-slate-50 px-8 py-4 sm:flex-row sm:items-center sm:justify-end">
        <UButton
          variant="outline"
          color="neutral"
          label="Reset"
          class="h-10 w-full px-6 text-sm font-medium text-slate-700 sm:w-auto"
          @click="reset"
        />
        <UButton
          color="primary"
          variant="solid"
          icon="i-lucide-check"
          label="Apply Filters"
          class="h-10 w-full px-6 text-sm font-medium sm:w-auto"
          :disabled="hasDateError"
          @click="apply"
        />
      </div>
    </template>
  </UModal>
</template>
