<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'
import { useCmsPartnershipStore } from '~/modules/cms/stores/cms-partnership.store'
import { showInitiativesSection } from '~/modules/cms/data/partnership.data'
import PartnershipDetailHeader from './PartnershipDetailHeader.vue'
import PartnershipDetailTabs from './PartnershipDetailTabs.vue'
import PartnershipOverviewTab from './tabs/PartnershipOverviewTab.vue'
import PartnershipContractLegalTab from './tabs/PartnershipContractLegalTab.vue'
import PartnershipInitiativesTab from './tabs/PartnershipInitiativesTab.vue'
import PartnershipContactsDocsTab from './tabs/PartnershipContactsDocsTab.vue'

export type PartnershipDetailTabKey = 'overview' | 'contract' | 'initiatives' | 'contacts'

const route = useRoute()
const router = useRouter()
const cmsPartnershipStore = useCmsPartnershipStore()
const { partnershipDetail, isLoadingDetail } = storeToRefs(cmsPartnershipStore)

const activeTab = ref<PartnershipDetailTabKey>('overview')

const partnerId = computed(() => {
  const raw = route.params.id
  return Array.isArray(raw) ? raw[0] || '' : String(raw || '')
})

const partnerTypeName = computed(
  () => partnershipDetail.value?.partner_identity.partner_type.name || ''
)

const isInitiativeVisible = computed(() => showInitiativesSection(partnerTypeName.value))

const loadDetail = async (id: string) => {
  if (!id) return
  activeTab.value = 'overview'
  await cmsPartnershipStore.fetchPartnershipDetail(id)
}

onMounted(() => {
  loadDetail(partnerId.value)
})

watch(partnerId, (nextId) => {
  loadDetail(nextId)
})

watch(isInitiativeVisible, (visible) => {
  if (!visible && activeTab.value === 'initiatives') {
    activeTab.value = 'overview'
  }
})

const handleBack = () => {
  router.back()
}
</script>

<template>
  <div class="min-h-screen bg-slate-50/70 px-6 py-5 font-sans">
    <!-- Loading -->
    <div
      v-if="isLoadingDetail"
      class="flex flex-col items-center justify-center gap-3 rounded-2xl border border-slate-200 bg-white py-24"
    >
      <UIcon name="i-lucide-loader-2" class="h-8 w-8 animate-spin text-blue-600" />
      <p class="text-sm font-medium text-slate-500">Loading partnership detail...</p>
    </div>

    <!-- Empty / Not Found -->
    <div
      v-else-if="!partnershipDetail"
      class="flex flex-col items-center justify-center gap-3 rounded-2xl border border-slate-200 bg-white py-24 text-center"
    >
      <div class="flex h-12 w-12 items-center justify-center rounded-full bg-rose-50 text-rose-600">
        <UIcon name="i-lucide-alert-circle" class="h-6 w-6" />
      </div>
      <h2 class="text-base font-bold text-slate-900">Partnership detail tidak ditemukan</h2>
      <p class="max-w-md text-xs text-slate-500">
        Pastikan ID partnership pada URL valid atau kembali ke halaman Partner Directory.
      </p>
      <button
        type="button"
        class="mt-2 inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 cursor-pointer"
        @click="handleBack"
      >
        <UIcon name="i-lucide-arrow-left" class="h-3.5 w-3.5" />
        Back to Directory
      </button>
    </div>

    <!-- Content -->
    <div v-else class="space-y-5">
      <PartnershipDetailHeader :detail="partnershipDetail" @back="handleBack" />

      <PartnershipDetailTabs v-model="activeTab" :show-initiatives="isInitiativeVisible" />

      <PartnershipOverviewTab v-if="activeTab === 'overview'" :detail="partnershipDetail" />
      <PartnershipContractLegalTab
        v-else-if="activeTab === 'contract'"
        :detail="partnershipDetail"
      />
      <PartnershipInitiativesTab
        v-else-if="activeTab === 'initiatives' && isInitiativeVisible"
        :detail="partnershipDetail"
      />
      <PartnershipContactsDocsTab
        v-else-if="activeTab === 'contacts'"
        :detail="partnershipDetail"
      />
    </div>
  </div>
</template>
