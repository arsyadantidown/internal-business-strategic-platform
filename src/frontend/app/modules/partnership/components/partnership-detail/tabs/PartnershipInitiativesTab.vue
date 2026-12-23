<script setup lang="ts">
import { computed } from 'vue'
import type { PartnershipDetailData } from '~/modules/cms/types/cms-partnership.types'

interface Props {
  detail: PartnershipDetailData
}

const props = defineProps<Props>()

const totalProjects = computed(() => props.detail.initiatives.length)
const uniqueProducts = computed(() => {
  const names = props.detail.initiatives
    .map((i) => i.product?.product_name)
    .filter((n): n is string => Boolean(n))
  return Array.from(new Set(names))
})
const firstEndUser = computed(() => props.detail.initiatives[0]?.end_user.customer_name || '-')
</script>

<template>
  <div class="space-y-4">
    <!-- Top KPI Row -->
    <div class="grid grid-cols-1 gap-4 md:grid-cols-3">
      <div class="flex items-center gap-3.5 rounded-xl border border-slate-200 bg-white p-4">
        <div
          class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-600"
        >
          <UIcon name="i-lucide-rocket" class="h-5 w-5" />
        </div>
        <div>
          <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
            Total Projects
          </p>
          <p class="text-sm font-bold text-slate-900">{{ totalProjects }} Project</p>
          <p class="text-[11px] text-slate-500">Active Collaboration</p>
        </div>
      </div>

      <div class="flex items-center gap-3.5 rounded-xl border border-slate-200 bg-white p-4">
        <div
          class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-purple-50 text-purple-600"
        >
          <UIcon name="i-lucide-box" class="h-5 w-5" />
        </div>
        <div>
          <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">
            Associated Products
          </p>
          <p class="text-sm font-bold text-slate-900">{{ uniqueProducts.length }} Products</p>
          <p class="text-[11px] text-slate-500">Bangunindo Solutions</p>
        </div>
      </div>

      <div class="flex items-center gap-3.5 rounded-xl border border-slate-200 bg-white p-4">
        <div
          class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-emerald-50 text-emerald-600"
        >
          <UIcon name="i-lucide-building-2" class="h-5 w-5" />
        </div>
        <div class="min-w-0">
          <p class="text-[10px] font-semibold uppercase tracking-wide text-slate-400">End User</p>
          <p class="truncate text-sm font-bold text-slate-900">{{ firstEndUser }}</p>
          <p class="text-[11px] text-slate-500">Enterprise Client</p>
        </div>
      </div>
    </div>

    <!-- Initiatives Detail & Table -->
    <section class="rounded-xl border border-slate-200 bg-white p-5">
      <div class="mb-4 flex items-center gap-2">
        <span class="h-4 w-1 rounded-full bg-blue-600" />
        <h2 class="text-sm font-bold text-slate-900">Initiatives Detail</h2>
        <span class="rounded-full bg-blue-50 px-2 py-0.5 text-[10px] font-semibold text-blue-700">
          Reseller &amp; Implementation Partner Only
        </span>
      </div>

      <div v-if="detail.initiatives.length" class="overflow-x-auto">
        <table class="w-full min-w-[640px] text-left text-xs">
          <thead>
            <tr
              class="border-b border-slate-100 text-[10px] font-semibold uppercase tracking-wide text-slate-400"
            >
              <th class="pb-3 pr-4">Project</th>
              <th class="pb-3 pr-4">End User</th>
              <th class="pb-3 pr-4">Products</th>
              <th class="pb-3 pr-4">Contract Lead</th>
              <th class="pb-3">Status</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100">
            <tr v-for="init in detail.initiatives" :key="init.id">
              <td class="py-3 pr-4">
                <p class="font-semibold text-slate-800">{{ init.project.project_name }}</p>
                <p class="text-[11px] text-slate-400">{{ init.project.project_code }}</p>
              </td>
              <td class="py-3 pr-4 text-slate-700">{{ init.end_user.customer_name }}</td>
              <td class="py-3 pr-4">
                <span
                  v-if="init.product?.product_name"
                  class="inline-flex rounded-full bg-blue-50 px-2.5 py-0.5 text-[11px] font-semibold text-blue-700"
                >
                  {{ init.product.product_name }}
                </span>
                <span v-else class="text-slate-400">-</span>
              </td>
              <td class="py-3 pr-4 font-medium text-slate-800">{{ init.contract_lead }}</td>
              <td class="py-3">
                <span
                  class="inline-flex rounded-full bg-emerald-50 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-700"
                >
                  Active
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-else class="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3.5">
        <div class="flex items-start gap-2.5 text-rose-700">
          <UIcon name="i-lucide-alert-triangle" class="mt-0.5 h-4 w-4 shrink-0" />
          <div class="text-xs">
            <p class="font-bold">Data masih kosong, harap lengkapi data.</p>
            <p class="mt-0.5 text-rose-600">
              Tipe partner ini wajib memiliki minimal 1 data initiative.
            </p>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>
