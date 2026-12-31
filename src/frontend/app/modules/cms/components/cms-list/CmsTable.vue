<script setup lang="ts">
import type { CmsContent, CmsContentKind } from '../../types/cms.types'
import { formatCmsScheduledAt, getCmsInitials } from '../../utils/cmsFormat'
import { useAppDate } from '~/composables/useAppDate'
import CmsStatusBadge from './CmsStatusBadge.vue'
import PortofolioStatusBadge from '~/modules/portofolio/components/portofolio-list/PortofolioStatusBadge.vue'

interface Props {
  contents: CmsContent[]
  kind: CmsContentKind
  isLoading?: boolean
}

defineProps<Props>()

const emit = defineEmits<{
  (e: 'view' | 'edit' | 'delete' | 'toggle-active', content: CmsContent): void
}>()
const { dayjs, formatDate } = useAppDate() // <-- Ambil helper dari composable
// Helper format jam yang aman dengan dayjs
const formatTimeOnly = (dateStr?: string | null) => {
  if (!dateStr || !dayjs(dateStr).isValid()) return ''
  return dayjs(dateStr).format('HH:mm')
}
// Helper format tanggal yang aman (jika sudah berupa string relatif seperti "2 days ago", tidak akan error)
const formatDisplayDate = (dateStr?: string | null) => {
  if (!dateStr) return '-'
  if (!dayjs(dateStr).isValid()) return dateStr // Jika "2 days ago", tampilkan langsung
  return formatDate(dateStr) // Jika tanggal valid, format jadi misal "Nov 14, 2026"
}
const avatarPalette = [
  'bg-blue-100 text-blue-700',
  'bg-emerald-100 text-emerald-700',
  'bg-violet-100 text-violet-700',
  'bg-amber-100 text-amber-700',
  'bg-sky-100 text-sky-700',
  'bg-rose-100 text-rose-700'
]

const avatarClass = (name: string) => {
  const hash = [...(name || 'Admin')].reduce((total, char) => total + char.charCodeAt(0), 0)
  return avatarPalette[hash % avatarPalette.length]
}
</script>

<template>
  <div class="overflow-x-auto">
    <table class="w-full min-w-[860px] border-collapse text-left text-xs">
      <thead class="border-b border-slate-100 bg-slate-50/75">
        <!-- Header Portfolio (Tetap) -->
        <tr
          v-if="kind === 'portfolio'"
          class="text-[10px] font-bold uppercase tracking-wide text-slate-500"
        >
          <th class="py-2.5 pl-4 pr-3">Content</th>
          <th class="px-3 py-2.5">Client / Industry</th>
          <th class="px-3 py-2.5">Author</th>
          <th class="px-3 py-2.5">Updated</th>
          <th class="px-3 py-2.5">Status</th>
          <th class="py-2.5 pl-3 pr-4 text-right">Actions</th>
        </tr>

        <!-- Header Partnership (Baru) -->
        <tr v-else class="text-[10px] font-bold uppercase tracking-wide text-slate-500">
          <th class="py-2.5 pl-4 pr-3">Company Brand</th>
          <th class="px-3 py-2.5">Company Legal Name</th>
          <th class="px-3 py-2.5">Type Partner</th>
          <th class="px-3 py-2.5">City</th>
          <th class="px-3 py-2.5">Country</th>
          <th class="px-3 py-2.5">Register Status</th>
          <th class="px-3 py-2.5">Active Status</th>
          <th class="px-3 py-2.5">Completion Status</th>
          <th class="px-3 py-2.5">Updated By</th>
          <th class="px-3 py-2.5">Last Updated</th>
          <th class="py-2.5 pl-3 pr-4 text-right">Actions</th>
        </tr>
      </thead>

      <tbody class="divide-y divide-slate-100">
        <!-- Loading State Row -->
        <tr v-if="isLoading">
          <td :colspan="kind === 'portfolio' ? 6 : 11" class="px-6 py-12 text-center">
            <div class="flex flex-col items-center justify-center gap-2">
              <UIcon name="i-lucide-loader-2" class="h-6 w-6 animate-spin text-blue-600" />
              <p class="text-xs font-medium text-slate-500">Loading {{ kind }} data...</p>
            </div>
          </td>
        </tr>

        <!-- Data Rows -->
        <template v-else>
          <tr
            v-for="content in contents"
            :key="content.id"
            class="cursor-pointer transition-colors"
            :class="
              content.kind === 'partnership' && content.completionStatus === 'Incomplete'
                ? 'bg-rose-50/80 hover:bg-rose-100/70'
                : 'hover:bg-slate-50/70'
            "
            @click="emit('view', content)"
          >
            <template v-if="content.kind === 'portfolio'">
              <!-- Content Title & Summary -->
              <td class="py-2.5 pl-4 pr-3">
                <p
                  class="max-w-[320px] truncate text-xs font-semibold text-slate-900"
                  :title="content.title"
                >
                  {{ content.title }}
                </p>
                <p
                  class="mt-0.5 max-w-[320px] truncate text-[10px] font-medium text-slate-400"
                  :title="content.summary"
                >
                  {{ content.summary }}
                </p>
              </td>

              <!-- Client / Industry -->
              <td class="px-3 py-2.5">
                <template v-if="content.kind === 'portfolio'">
                  <p class="max-w-[190px] truncate text-[11px] font-semibold text-slate-700">
                    {{ content.client }}
                  </p>
                  <p class="mt-0.5 max-w-[190px] truncate text-[10px] font-medium text-slate-400">
                    {{ content.industry }}
                  </p>
                </template>
                <template v-else>
                  <span
                    class="inline-flex items-center rounded-md border border-violet-200 bg-violet-50 px-2 py-0.5 text-[10px] font-semibold text-violet-700"
                  >
                    {{ content.category }}
                  </span>
                  <p class="mt-1 max-w-[190px] truncate text-[10px] font-medium text-slate-400">
                    {{ content.partnerType }} · {{ content.industry }}
                  </p>
                </template>
              </td>
            </template>
            <!-- 2. KOLOM PARTNERSHIP (Baru) -->
            <template v-else>
              <!-- Company Brand -->
              <td class="py-2.5 pl-4 pr-3">
                <p class="max-w-[180px] truncate text-xs font-semibold text-slate-900">
                  {{ content.companyBrand || content.title || '-' }}
                </p>
              </td>

              <!-- Company Legal Name -->
              <td class="px-3 py-2.5">
                <p class="max-w-[200px] truncate text-[11px] font-medium text-slate-700">
                  {{ content.companyLegalName || '-' }}
                </p>
              </td>

              <!-- Type Partner -->
              <td class="whitespace-nowrap px-3 py-2.5">
                <span
                  class="inline-flex items-center rounded-md border border-violet-200 bg-violet-50 px-2 py-0.5 text-[10px] font-semibold text-violet-700"
                >
                  {{ content.partnerType || '-' }}
                </span>
              </td>

              <!-- City -->
              <td class="whitespace-nowrap px-3 py-2.5 text-[11px] text-slate-600">
                {{ content.city || '-' }}
              </td>

              <!-- Country -->
              <td class="whitespace-nowrap px-3 py-2.5 text-[11px] text-slate-600">
                {{ content.country || '-' }}
              </td>

              <!-- Register Status -->
              <td class="whitespace-nowrap px-3 py-2.5">
                <span
                  class="inline-flex items-center rounded-md bg-slate-100 px-2 py-0.5 text-[10px] font-semibold text-slate-700"
                >
                  {{ content.registerStatus || '-' }}
                </span>
              </td>

              <!-- Active Status -->
              <td class="whitespace-nowrap px-3 py-2.5">
                <span
                  class="inline-flex items-center rounded-md px-2 py-0.5 text-[10px] font-semibold"
                  :class="
                    content.activeStatus === 'Active'
                      ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                      : 'bg-slate-100 text-slate-600 border border-slate-200'
                  "
                >
                  {{ content.activeStatus || '-' }}
                </span>
              </td>

              <!-- Completion Status -->
              <td class="whitespace-nowrap px-3 py-2.5">
                <span
                  class="inline-flex items-center rounded-md px-2 py-0.5 text-[10px] font-semibold"
                  :class="
                    content.completionStatus === 'Completed'
                      ? 'bg-blue-50 text-blue-700 border border-blue-200'
                      : 'bg-amber-50 text-amber-700 border border-amber-200'
                  "
                >
                  {{ content.completionStatus || '-' }}
                </span>
              </td>
            </template>

            <!-- Author -->
            <td class="whitespace-nowrap px-3 py-2.5">
              <div class="flex items-center gap-1.5">
                <span
                  class="flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-[9px] font-bold"
                  :class="avatarClass(content.author)"
                >
                  {{ getCmsInitials(content.author || 'Admin') }}
                </span>
                <span
                  class="max-w-[120px] truncate text-[11px] font-medium text-slate-600"
                  :title="content.author"
                >
                  {{ content.author || 'Admin' }}
                </span>
              </div>
            </td>

            <!-- Updated Time -->
            <td class="whitespace-nowrap px-3 py-2.5">
              <p class="text-[11px] font-semibold text-slate-600">
                {{ formatDisplayDate(content.updatedAt) }}
              </p>
              <p class="text-[10px] font-medium text-slate-400">
                {{ formatTimeOnly(content.updatedAt) }}
              </p>
            </td>

            <!-- Status Badge -->
            <td v-if="content.kind === 'portfolio'" class="whitespace-nowrap px-3 py-2.5">
              <PortofolioStatusBadge :status="content.projectStatus" />
            </td>

            <!-- Actions -->
            <td class="whitespace-nowrap py-2.5 pl-3 pr-4 text-right" @click.stop>
              <div class="inline-flex items-center gap-0.5">
                <button
                  type="button"
                  class="inline-flex h-7 w-7 items-center justify-center rounded-md text-slate-400 transition-colors hover:bg-blue-50 hover:text-blue-600 cursor-pointer"
                  title="View content"
                  aria-label="View content"
                  @click="emit('view', content)"
                >
                  <UIcon name="i-lucide-eye" class="h-3.5 w-3.5" />
                </button>

                <button
                  type="button"
                  class="inline-flex h-7 w-7 items-center justify-center rounded-md text-slate-400 transition-colors hover:bg-amber-50 hover:text-amber-600 cursor-pointer"
                  title="Edit content"
                  aria-label="Edit content"
                  @click="emit('edit', content)"
                >
                  <UIcon name="i-lucide-pencil" class="h-3.5 w-3.5" />
                </button>

                <button
                  type="button"
                  class="inline-flex h-7 w-7 items-center justify-center rounded-md text-slate-400 transition-colors hover:bg-rose-50 hover:text-rose-600 cursor-pointer"
                  title="Delete content"
                  aria-label="Delete content"
                  @click="emit('delete', content)"
                >
                  <UIcon name="i-lucide-trash-2" class="h-3.5 w-3.5" />
                </button>

                <button
                  v-if="content.kind === 'partnership'"
                  type="button"
                  class="ml-1 inline-flex items-center rounded-full border px-3 py-1 text-[11px] font-semibold transition-colors cursor-pointer"
                  :class="
                    content.activeStatus === 'Active'
                      ? 'border-rose-200 bg-rose-50 text-rose-600 hover:bg-rose-100'
                      : 'border-emerald-200 bg-emerald-50 text-emerald-700 hover:bg-emerald-100'
                  "
                  @click="emit('toggle-active', content)"
                >
                  {{ content.activeStatus === 'Active' ? 'Deactivate' : 'Activate' }}
                </button>
              </div>
            </td>
          </tr>

          <!-- Empty State -->
          <tr v-if="contents.length === 0">
            <td :colspan="kind === 'portfolio' ? 6 : 11" class="px-6 py-16 text-center">
              <div class="flex flex-col items-center justify-center max-w-sm mx-auto text-center">
                <div
                  class="flex h-12 w-12 items-center justify-center rounded-full bg-slate-100 text-slate-400 mb-3"
                >
                  <UIcon name="i-lucide-folder-search" class="h-6 w-6 text-slate-400" />
                </div>
                <h3 class="text-sm font-semibold text-slate-800">No {{ kind }} content found</h3>
                <p class="mt-1 text-xs text-slate-500 leading-relaxed">
                  We couldn't find any results matching your search or active filter criteria. Try
                  adjusting your filters or search keywords.
                </p>
              </div>
            </td>
          </tr>
        </template>
      </tbody>
    </table>
  </div>
</template>
