<script setup lang="ts">
import { ref, watchEffect } from 'vue'
import type { Partner, PartnerRowAction } from './partnership.types'
import PartnershipStatusBadge from './PartnershipStatusBadge.vue'

interface Props {
  partners: Partner[]
  selectedIds: string[]
  allPageSelected: boolean
  somePageSelected: boolean
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'toggle-row', id: string): void
  (e: 'toggle-all'): void
  (e: 'action', payload: { action: PartnerRowAction, partner: Partner }): void
}>()

const goToDetail = () => {
  navigateTo('/partnership/PTN-2026-001')
}

const headerCheckbox = ref<HTMLInputElement | null>(null)

watchEffect(() => {
  if (headerCheckbox.value) {
    headerCheckbox.value.indeterminate = props.somePageSelected && !props.allPageSelected
  }
})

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

const rowMenuItems = (partner: Partner) => [
  [
    {
      label: 'View Details',
      icon: 'i-lucide-eye',
      onSelect: () => emit('action', { action: 'view', partner })
    },
    {
      label: 'Edit Partner',
      icon: 'i-lucide-pencil',
      onSelect: () => emit('action', { action: 'edit', partner })
    },
    {
      label: 'Renew Contract',
      icon: 'i-lucide-calendar-plus',
      onSelect: () => emit('action', { action: 'renew', partner })
    }
  ],
  [
    {
      label: 'Delete Partner',
      icon: 'i-lucide-trash-2',
      color: 'error' as const,
      onSelect: () => emit('action', { action: 'delete', partner })
    }
  ]
]
</script>

<template>
  <div class="overflow-hidden rounded-xl border border-slate-200/80 bg-white shadow-2xs">
    <div class="overflow-x-auto">
      <table class="w-full min-w-[900px] table-fixed border-collapse text-left text-xs">
        <thead class="border-b border-slate-100 bg-slate-50/70">
          <tr>
            <th
              scope="col"
              class="h-12 w-10 pr-2 pl-4 align-middle"
            >
              <input
                ref="headerCheckbox"
                type="checkbox"
                class="h-4 w-4 cursor-pointer accent-blue-600"
                :checked="allPageSelected"
                aria-label="Select all rows on this page"
                @change="emit('toggle-all')"
              >
            </th>
            <th
              scope="col"
              class="h-12 w-[120px] px-3 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Partner ID
            </th>
            <th
              scope="col"
              class="h-12 px-3 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Partner Name
            </th>
            <th
              scope="col"
              class="h-12 w-[140px] px-3 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Categories
            </th>
            <th
              scope="col"
              class="h-12 w-[100px] px-3 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Industry
            </th>
            <th
              scope="col"
              class="h-12 w-[120px] px-3 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Expertise
            </th>
            <th
              scope="col"
              class="h-12 w-[110px] px-3 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Location
            </th>
            <th
              scope="col"
              class="h-12 w-[130px] px-3 align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Status
            </th>
            <th
              scope="col"
              class="h-12 w-[64px] pr-3 pl-1 text-right align-middle text-[11px] font-semibold tracking-wider text-slate-500 uppercase"
            >
              Actions
            </th>
          </tr>
        </thead>

        <tbody class="divide-y divide-slate-100">
          <tr
            v-for="partner in partners"
            :key="partner.id"
            class="cursor-pointer transition-colors hover:bg-slate-50/70"
            @click="goToDetail()"
          >
            <td class="py-3.5 pr-2 pl-4" @click.stop>
              <input
                type="checkbox"
                class="h-4 w-4 cursor-pointer accent-blue-600"
                :checked="selectedIds.includes(partner.id)"
                :aria-label="`Select ${partner.name}`"
                @change="emit('toggle-row', partner.id)"
              >
            </td>

            <td class="px-3 py-3.5">
              <span
                class="block truncate font-mono text-[12px] font-medium text-slate-500"
                :title="partner.id"
              >
                {{ partner.id }}
              </span>
            </td>

            <td class="px-3 py-3.5">
              <div class="flex min-w-0 items-center gap-2.5">
                <span
                  class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-[10px] font-bold"
                  :class="avatarClass(partner.name)"
                >
                  {{ initials(partner.name) }}
                </span>
                <span
                  class="min-w-0 truncate text-[13px] font-semibold text-slate-900"
                  :title="partner.name"
                >
                  {{ partner.name }}
                </span>
              </div>
            </td>

            <td class="px-3 py-3.5">
              <PartnershipStatusBadge
                variant="category"
                :status="partner.category"
              />
            </td>

            <td class="px-3 py-3.5">
              <span
                class="block truncate text-slate-600"
                :title="partner.industry"
              >
                {{ partner.industry }}
              </span>
            </td>

            <td class="px-3 py-3.5">
              <span
                class="block truncate text-slate-600"
                :title="partner.expertise"
              >
                {{ partner.expertise }}
              </span>
            </td>

            <td class="px-3 py-3.5">
              <span
                class="block truncate text-slate-600"
                :title="partner.location"
              >
                {{ partner.location }}
              </span>
            </td>

            <td class="px-3 py-3.5">
              <PartnershipStatusBadge
                variant="partner"
                :status="partner.status"
              />
            </td>

            <td class="py-3.5 pr-3 pl-1 text-right" @click.stop>
              <UDropdownMenu
                :items="rowMenuItems(partner)"
                :content="{ align: 'end' }"
              >
                <button
                  type="button"
                  class="inline-flex h-8 w-8 items-center justify-center rounded-lg text-slate-400 transition-colors hover:bg-slate-100 hover:text-slate-700 cursor-pointer"
                  aria-label="Partner actions"
                >
                  <UIcon
                    name="i-lucide-ellipsis-vertical"
                    class="h-4 w-4"
                  />
                </button>
              </UDropdownMenu>
            </td>
          </tr>

          <tr v-if="partners.length === 0">
            <td
              :colspan="9"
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
