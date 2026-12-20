<script setup lang="ts">
import type { Partner } from './partnership.types'
import PartnershipStatusBadge from './PartnershipStatusBadge.vue'

interface Props {
  partners: Partner[]
}

defineProps<Props>()

const avatarPalette = [
  'bg-blue-100 text-blue-700',
  'bg-emerald-100 text-emerald-700',
  'bg-violet-100 text-violet-700',
  'bg-amber-100 text-amber-700',
  'bg-rose-100 text-rose-700',
  'bg-sky-100 text-sky-700'
]

const avatarClass = (name: string) => {
  const hash = [...name].reduce((total, char) => total + char.charCodeAt(0), 0)
  return avatarPalette[hash % avatarPalette.length] ?? avatarPalette[0]
}

const initials = (name: string) =>
  name
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map((word) => word[0])
    .join('')
    .toUpperCase()

const goToDetail = (id: string) => {
  navigateTo(`/partnership/${id}`)
}
</script>

<template>
  <div class="overflow-hidden rounded-xl border border-slate-200/80 bg-white shadow-2xs">
    <div class="overflow-x-auto">
      <table class="w-full min-w-[1120px] table-fixed border-collapse text-left text-xs">
        <thead class="border-b border-slate-100 bg-slate-50/70">
          <tr>
            <th scope="col" class="h-12 w-[18%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase">
              Company Brand
            </th>
            <th scope="col" class="h-12 w-[20%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase">
              Company Legal Name
            </th>
            <th scope="col" class="h-12 w-[14%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase">
              Type Partner
            </th>
            <th scope="col" class="h-12 w-[11%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase">
              City
            </th>
            <th scope="col" class="h-12 w-[10%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase">
              Country
            </th>
            <th scope="col" class="h-12 w-[11%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase">
              Register Status
            </th>
            <th scope="col" class="h-12 w-[10%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase">
              Active Status
            </th>
            <th scope="col" class="h-12 w-[6%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase text-center">
              Action
            </th>
          </tr>
        </thead>

        <tbody class="divide-y divide-slate-100">
          <tr
            v-for="partner in partners"
            :key="partner.id"
            class="group transition-colors hover:bg-slate-50/70"
          >
            <td class="px-4 py-3.5 align-middle">
              <div class="flex min-w-0 items-center gap-3">
                <span
                  class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-[10px] font-bold"
                  :class="avatarClass(partner.name)"
                >
                  {{ initials(partner.name) }}
                </span>
                <div class="min-w-0">
                  <p class="truncate text-[13px] font-semibold text-slate-900" :title="partner.name">
                    {{ partner.name }}
                  </p>
                  <p class="truncate font-mono text-[10px] text-slate-400" :title="partner.id">
                    {{ partner.id }}
                  </p>
                </div>
              </div>
            </td>

            <td class="px-4 py-3.5 align-middle">
              <span class="block truncate text-slate-600" :title="partner.legalName">
                {{ partner.legalName }}
              </span>
            </td>

            <td class="px-4 py-3.5 align-middle">
              <div class="min-w-0 truncate" :title="partner.category">
                <PartnershipStatusBadge variant="category" :status="partner.category" />
              </div>
            </td>

            <td class="px-4 py-3.5 align-middle">
              <span class="block truncate text-slate-600" :title="partner.city">
                {{ partner.city }}
              </span>
            </td>

            <td class="px-4 py-3.5 align-middle">
              <span class="block truncate text-slate-600" :title="partner.country">
                {{ partner.country }}
              </span>
            </td>

            <td class="px-4 py-3.5 align-middle">
              <PartnershipStatusBadge variant="register" :status="partner.registerStatus" />
            </td>

            <td class="px-4 py-3.5 align-middle">
              <PartnershipStatusBadge variant="active" :status="partner.isActive ? 'Active' : 'Inactive'" />
            </td>

            <td class="px-4 py-3.5 align-middle text-center">
              <button
                type="button"
                class="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-500 transition-colors hover:border-blue-200 hover:bg-blue-50 hover:text-blue-600 cursor-pointer"
                title="View detail"
                aria-label="View partner detail"
                @click="goToDetail(partner.id)"
              >
                <UIcon name="i-lucide-eye" class="h-4 w-4" />
              </button>
            </td>
          </tr>

          <tr v-if="partners.length === 0">
            <td :colspan="8" class="px-6 py-16 text-center">
              <div class="flex flex-col items-center gap-2">
                <div class="flex h-12 w-12 items-center justify-center rounded-full bg-slate-50">
                  <UIcon name="i-lucide-search-x" class="h-6 w-6 text-slate-400" />
                </div>
                <p class="mt-1 text-sm font-semibold text-slate-700">No partners found</p>
                <p class="text-xs text-slate-400">Try adjusting your search or active status filter.</p>
              </div>
            </td>
          </tr>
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
