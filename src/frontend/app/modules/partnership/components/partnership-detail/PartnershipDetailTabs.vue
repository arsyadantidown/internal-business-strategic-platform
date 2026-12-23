<script setup lang="ts">
import { computed } from 'vue'
import type { PartnershipDetailTabKey } from './PartnershipDetailView.vue'

interface Props {
  modelValue: PartnershipDetailTabKey
  showInitiatives: boolean
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: PartnershipDetailTabKey): void
}>()

const tabs = computed(() => {
  const items: Array<{
    key: PartnershipDetailTabKey
    label: string
    icon: string
    badge?: string
  }> = [
    { key: 'overview', label: 'Overview', icon: 'i-lucide-layout-grid' },
    { key: 'contract', label: 'Contract & Legal', icon: 'i-lucide-file-text' }
  ]

  if (props.showInitiatives) {
    items.push({
      key: 'initiatives',
      label: 'Initiatives',
      icon: 'i-lucide-list',
      badge: 'Reseller & Implementation'
    })
  }

  items.push({
    key: 'contacts',
    label: 'Contacts & Docs',
    icon: 'i-lucide-contact'
  })

  return items
})
</script>

<template>
  <div class="flex flex-wrap items-center gap-6 border-b border-slate-200">
    <button
      v-for="tab in tabs"
      :key="tab.key"
      type="button"
      class="relative inline-flex items-center gap-1.5 pb-3 text-xs font-semibold transition-colors cursor-pointer"
      :class="
        modelValue === tab.key
          ? 'text-blue-600 after:absolute after:bottom-0 after:left-0 after:right-0 after:h-0.5 after:bg-blue-600'
          : 'text-slate-500 hover:text-slate-800'
      "
      @click="emit('update:modelValue', tab.key)"
    >
      <UIcon :name="tab.icon" class="h-3.5 w-3.5" />
      <span>{{ tab.label }}</span>
      <span
        v-if="tab.badge"
        class="rounded-full bg-slate-100 px-2 py-0.5 text-[10px] font-medium text-slate-500"
      >
        {{ tab.badge }}
      </span>
    </button>
  </div>
</template>
