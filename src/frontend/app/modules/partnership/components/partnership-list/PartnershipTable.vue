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
  return avatarPalette[hash % avatarPalette.length]
}

const initials = (name: string) =>
  name
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map(word => word[0])
    .join('')
    .toUpperCase()

const goToDetail = () => {
  navigateTo('/partnership/PTN-2026-001')
}
</script>

<template>
  <div class="overflow-hidden rounded-xl border border-slate-200/80 bg-white shadow-2xs">
    <div class="overflow-x-auto">
      <table class="w-full min-w-[920px] table-fixed border-collapse text-left text-xs">
        <thead class="border-b border-slate-100 bg-slate-50/70">
          <tr>
            <th
              scope="col"
              class="h-12 w-[13%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Partner ID
            </th>
            <th
              scope="col"
              class="h-12 w-[20%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Partner Name
            </th>
            <th
              scope="col"
              class="h-12 w-[16%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Categories
            </th>
            <th
              scope="col"
              class="h-12 w-[12%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Industry
            </th>
            <th
              scope="col"
              class="h-12 w-[15%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Expertise
            </th>
            <th
              scope="col"
              class="h-12 w-[12%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Location
            </th>
            <th
              scope="col"
              class="h-12 w-[12%] px-4 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Status
            </th>
          </tr>
        </thead>

        <tbody class="divide-y divide-slate-100">
          <tr
            v-for="partner in partners"
            :key="partner.id"
            class="group cursor-pointer transition-colors hover:bg-slate-50/70"
            @click="goToDetail()"
          >
            <td class="px-4 py-3.5 align-middle">
              <span
                class="block truncate font-mono text-[12px] font-medium text-slate-500"
                :title="partner.id"
              >
                {{ partner.id }}
              </span>
            </td>

            <td class="px-4 py-3.5 align-middle">
              <div class="flex min-w-0 items-center gap-3">
                <span
                  class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-[10px] font-bold"
                  :class="avatarClass(partner.name)"
                >
                  {{ initials(partner.name) }}
                </span>
                <span
                  class="min-w-0 truncate text-[13px] font-semibold text-slate-900 transition-colors group-hover:text-blue-600 group-hover:underline"
                  :title="partner.name"
                >
                  {{ partner.name }}
                </span>
              </div>
            </td>

            <td class="px-4 py-3.5 align-middle">
              <div
                class="min-w-0 truncate"
                :title="partner.category"
              >
                <PartnershipStatusBadge
                  variant="category"
                  :status="partner.category"
                />
              </div>
            </td>

            <td class="px-4 py-3.5 align-middle">
              <span
                class="block truncate text-slate-600"
                :title="partner.industry"
              >
                {{ partner.industry }}
              </span>
            </td>

            <td class="px-4 py-3.5 align-middle">
              <span
                class="block truncate text-slate-600"
                :title="partner.expertise"
              >
                {{ partner.expertise }}
              </span>
            </td>

            <td class="px-4 py-3.5 align-middle">
              <span
                class="block truncate text-slate-600"
                :title="partner.location"
              >
                {{ partner.location }}
              </span>
            </td>

            <td class="px-4 py-3.5 align-middle">
              <PartnershipStatusBadge
                variant="partner"
                :status="partner.status"
              />
            </td>
          </tr>

          <tr v-if="partners.length === 0">
            <td
              :colspan="7"
              class="px-6 py-16 text-center"
            >
              <div class="flex flex-col items-center gap-2">
                <div class="flex h-12 w-12 items-center justify-center rounded-full bg-slate-50">
                  <UIcon
                    name="i-lucide-search-x"
                    class="h-6 w-6 text-slate-400"
                  />
                </div>
                <p class="mt-1 text-sm font-semibold text-slate-700">
                  No partners found
                </p>
                <p class="text-xs text-slate-400">
                  Try adjusting your search or filters.
                </p>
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
