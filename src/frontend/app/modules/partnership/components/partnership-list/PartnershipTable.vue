<script setup lang="ts">
import type { PartnershipListItem } from '~/modules/cms/types/cms-partnership.types'
import { useAppDate } from '~/composables/useAppDate'
import { getCmsInitials } from '~/modules/cms/utils/cmsFormat'
import PartnershipStatusBadge from './PartnershipStatusBadge.vue'

interface Props {
  partners: PartnershipListItem[]
  isLoading?: boolean
}

defineProps<Props>()

const { dayjs, formatDate } = useAppDate()

const avatarPalette = [
  'bg-blue-100 text-blue-700',
  'bg-emerald-100 text-emerald-700',
  'bg-violet-100 text-violet-700',
  'bg-amber-100 text-amber-700',
  'bg-rose-100 text-rose-700',
  'bg-sky-100 text-sky-700'
]

const avatarClass = (name: string) => {
  const hash = [...(name || 'Admin')].reduce((total, char) => total + char.charCodeAt(0), 0)
  return avatarPalette[hash % avatarPalette.length] ?? avatarPalette[0]
}

const formatDisplayDate = (dateStr?: string | null) => {
  if (!dateStr) return '-'
  if (!dayjs(dateStr).isValid()) return dateStr
  return formatDate(dateStr)
}

const formatTimeOnly = (dateStr?: string | null) => {
  if (!dateStr || !dayjs(dateStr).isValid()) return ''
  return dayjs(dateStr).format('HH:mm')
}

const isIncomplete = (partner: PartnershipListItem) =>
  partner.completion_status?.status === 'INCOMPLETE'

const goToDetail = (id: string) => {
  navigateTo(`/partnership/${id}`)
}
</script>

<template>
  <div class="overflow-hidden rounded-xl border border-slate-200/80 bg-white shadow-2xs">
    <div class="overflow-x-auto">
      <table class="w-full min-w-[1280px] border-collapse text-left text-xs">
        <thead class="border-b border-slate-100 bg-slate-50/75">
          <tr class="text-[10px] font-bold tracking-wide text-slate-500 uppercase">
            <th scope="col" class="py-3 pl-4 pr-3">Company Brand</th>
            <th scope="col" class="px-3 py-3">Company Legal Name</th>
            <th scope="col" class="px-3 py-3">Type Partner</th>
            <th scope="col" class="px-3 py-3">City</th>
            <th scope="col" class="px-3 py-3">Country</th>
            <th scope="col" class="px-3 py-3">Register Status</th>
            <th scope="col" class="px-3 py-3">Active Status</th>
            <th scope="col" class="px-3 py-3">Completion Status</th>
            <th scope="col" class="px-3 py-3">Updated By</th>
            <th scope="col" class="px-3 py-3">Last Updated</th>
            <th scope="col" class="py-3 pl-3 pr-4 text-center">Action</th>
          </tr>
        </thead>

        <tbody class="divide-y divide-slate-100">
          <!-- Loading State -->
          <tr v-if="isLoading">
            <td :colspan="11" class="px-6 py-12 text-center">
              <div class="flex flex-col items-center justify-center gap-2">
                <UIcon name="i-lucide-loader-2" class="h-6 w-6 animate-spin text-blue-600" />
                <p class="text-xs font-medium text-slate-500">Loading partnership data...</p>
              </div>
            </td>
          </tr>

          <template v-else>
            <tr
              v-for="partner in partners"
              :key="partner.id"
              class="group cursor-pointer transition-colors"
              :class="
                isIncomplete(partner)
                  ? 'bg-rose-50/80 hover:bg-rose-100/70'
                  : 'hover:bg-slate-50/70'
              "
              @click="goToDetail(partner.id)"
            >
              <!-- Company Brand -->
              <td class="py-3.5 pl-4 pr-3 align-middle">
                <div class="flex min-w-0 items-center gap-3">
                  <span
                    class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-[10px] font-bold"
                    :class="avatarClass(partner.company_brand)"
                  >
                    {{ getCmsInitials(partner.company_brand) }}
                  </span>
                  <div class="min-w-0">
                    <p
                      class="max-w-[180px] truncate text-[13px] font-semibold text-slate-900"
                      :title="partner.company_brand"
                    >
                      {{ partner.company_brand }}
                    </p>
                    <p
                      class="max-w-[180px] truncate font-mono text-[10px] text-slate-400"
                      :title="partner.partner_id"
                    >
                      {{ partner.partner_id }}
                    </p>
                  </div>
                </div>
              </td>

              <!-- Company Legal Name -->
              <td class="px-3 py-3.5 align-middle">
                <span
                  class="block max-w-[200px] truncate text-slate-600"
                  :title="partner.company_legal_name"
                >
                  {{ partner.company_legal_name || '-' }}
                </span>
              </td>

              <!-- Type Partner -->
              <td class="whitespace-nowrap px-3 py-3.5 align-middle">
                <span
                  class="inline-flex items-center rounded-md border border-violet-200 bg-violet-50 px-2 py-0.5 text-[10px] font-semibold text-violet-700"
                >
                  {{ partner.partner_type || '-' }}
                </span>
              </td>

              <!-- City -->
              <td class="whitespace-nowrap px-3 py-3.5 align-middle text-slate-600">
                {{ partner.city || '-' }}
              </td>

              <!-- Country -->
              <td class="whitespace-nowrap px-3 py-3.5 align-middle text-slate-600">
                {{ partner.country || '-' }}
              </td>

              <!-- Register Status -->
              <td class="whitespace-nowrap px-3 py-3.5 align-middle">
                <span
                  class="inline-flex items-center rounded-md bg-slate-100 px-2 py-0.5 text-[10px] font-semibold text-slate-700"
                >
                  {{ partner.register_status || '-' }}
                </span>
              </td>

              <!-- Active Status -->
              <td class="whitespace-nowrap px-3 py-3.5 align-middle">
                <PartnershipStatusBadge
                  variant="active"
                  :status="partner.is_active ? 'Active' : 'Inactive'"
                />
              </td>

              <!-- Completion Status -->
              <td class="whitespace-nowrap px-3 py-3.5 align-middle">
                <span
                  class="inline-flex items-center rounded-md border px-2 py-0.5 text-[10px] font-semibold"
                  :class="
                    partner.completion_status?.status === 'COMPLETE'
                      ? 'border-blue-200 bg-blue-50 text-blue-700'
                      : 'border-amber-200 bg-amber-50 text-amber-700'
                  "
                >
                  {{
                    partner.completion_status?.status === 'COMPLETE'
                      ? 'Completed'
                      : partner.completion_status?.status === 'INCOMPLETE'
                        ? 'Incomplete'
                        : '-'
                  }}
                </span>
              </td>

              <!-- Updated By -->
              <td class="whitespace-nowrap px-3 py-3.5 align-middle">
                <div class="flex items-center gap-1.5">
                  <span
                    class="flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-[9px] font-bold"
                    :class="avatarClass(partner.updated_by || partner.created_by || 'Admin')"
                  >
                    {{ getCmsInitials(partner.updated_by || partner.created_by || 'Admin') }}
                  </span>
                  <span
                    class="max-w-[120px] truncate text-[11px] font-medium text-slate-600"
                    :title="partner.updated_by || partner.created_by || 'Admin'"
                  >
                    {{ partner.updated_by || partner.created_by || 'Admin' }}
                  </span>
                </div>
              </td>

              <!-- Last Updated -->
              <td class="whitespace-nowrap px-3 py-3.5 align-middle">
                <p class="text-[11px] font-semibold text-slate-600">
                  {{ formatDisplayDate(partner.updated_at) }}
                </p>
                <p class="text-[10px] font-medium text-slate-400">
                  {{ formatTimeOnly(partner.updated_at) }}
                </p>
              </td>

              <!-- Action -->
              <td class="py-3.5 pl-3 pr-4 text-center align-middle">
                <button
                  type="button"
                  class="inline-flex h-8 w-8 cursor-pointer items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-500 transition-colors hover:border-blue-200 hover:bg-blue-50 hover:text-blue-600"
                  title="View detail"
                  aria-label="View partner detail"
                  @click.stop="goToDetail(partner.id)"
                >
                  <UIcon name="i-lucide-eye" class="h-4 w-4" />
                </button>
              </td>
            </tr>

            <!-- Empty State -->
            <tr v-if="partners.length === 0">
              <td :colspan="11" class="px-6 py-16 text-center">
                <div class="flex flex-col items-center gap-2">
                  <div class="flex h-12 w-12 items-center justify-center rounded-full bg-slate-50">
                    <UIcon name="i-lucide-search-x" class="h-6 w-6 text-slate-400" />
                  </div>
                  <p class="mt-1 text-sm font-semibold text-slate-700">No partners found</p>
                  <p class="text-xs text-slate-400">
                    Try adjusting your search or filter criteria.
                  </p>
                </div>
              </td>
            </tr>
          </template>
        </tbody>
      </table>
    </div>

    <div
      v-if="$slots.footer"
      class="flex min-h-[60px] items-center border-t border-slate-100 bg-slate-50/60 px-5"
    >
      <slot name="footer" />
    </div>
  </div>
</template>
