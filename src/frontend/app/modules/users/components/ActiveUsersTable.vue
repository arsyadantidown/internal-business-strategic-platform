<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import type { UserItem, UserPaginationMeta } from '../types/types'
import type { RoleItem } from '~/modules/roles/types/role.types'

interface Props {
  users: UserItem[]
  pagination: UserPaginationMeta
  roles?: RoleItem[]
  isLoading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  users: () => [],
  roles: () => [],
  isLoading: false
})

const emit = defineEmits<{
  (
    e: 'filter-change',
    filter: { search: string; roleId: string; isActive: string; page: number }
  ): void
  (e: 'edit', user: UserItem): void
  (e: 'delete', user: UserItem): void
}>()

const getActionItems = (user: UserItem) => [
  [
    {
      label: 'Edit',
      icon: 'i-lucide-pencil',
      class: 'cursor-pointer',
      onSelect: () => emit('edit', user)
    }
  ]
]

// State untuk dropdown action per baris user

const { formatDateTime } = useAppDate()

const search = ref('')
const selectedRole = ref('')
const selectedStatus = ref('')
let searchTimeout: any = null

const triggerFilterChange = (newPage = 1) => {
  emit('filter-change', {
    search: search.value.trim(),
    roleId: selectedRole.value,
    isActive: selectedStatus.value,
    page: newPage
  })
}
// Filter tampilan users
const displayedUsers = computed(() => {
  if (selectedRole.value === '__NO_ROLE__') {
    return props.users.filter((u) => !u.role_id || !u.role_name)
  }
  return props.users
})
// Debounce search 350ms agar tidak spam request saat mengetik
watch(search, () => {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    triggerFilterChange(1)
  }, 350)
})

watch([selectedRole, selectedStatus], () => {
  triggerFilterChange(1)
})

const changePage = (page: number) => {
  if (page >= 1 && page <= props.pagination.total_pages && page !== props.pagination.page) {
    triggerFilterChange(page)
  }
}

// Helper warna badge role
const getRoleBadgeClass = (roleName?: string | null) => {
  const r = String(roleName || '').toLowerCase()
  if (r.includes('commercial')) {
    return 'bg-purple-50 text-purple-700 border-purple-200'
  }
  if (r.includes('engineer')) {
    return 'bg-blue-50 text-blue-700 border-blue-200'
  }
  if (r.includes('executive') || r.includes('admin')) {
    return 'bg-amber-50 text-amber-700 border-amber-200'
  }
  return 'bg-slate-50 text-slate-700 border-slate-200'
}
</script>

<template>
  <div class="overflow-hidden rounded-xl border border-slate-200/80 bg-white shadow-2xs font-sans">
    <!-- 1. Header Section -->
    <div
      class="flex flex-col gap-4 border-b border-slate-100 p-6 lg:flex-row lg:items-center lg:justify-between"
    >
      <div>
        <h2 class="text-base font-bold tracking-tight text-slate-900">Users</h2>
        <p class="text-sm text-slate-500">List of users with assigned roles.</p>
      </div>

      <!-- Search & Filters -->
      <div class="flex flex-wrap items-center gap-2">
        <!-- Search Input -->
        <div class="relative w-52 sm:w-60">
          <div
            class="pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3 text-slate-400"
          >
            <UIcon name="i-lucide-search" class="h-4 w-4" />
          </div>

          <input
            v-model="search"
            type="text"
            placeholder="Search name or email..."
            class="h-10 w-full rounded-lg border border-slate-200 bg-white py-2 pr-3 pl-9 text-xs text-slate-800 placeholder-slate-400 transition-colors focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          />
        </div>

        <!-- Filter by Role -->
        <select
          v-model="selectedRole"
          class="h-10 rounded-lg border border-slate-200 bg-white px-3 text-xs font-semibold text-slate-700 shadow-2xs focus:border-blue-500 focus:outline-none cursor-pointer"
        >
          <option value="">Filter by Role</option>
          <option value="__NO_ROLE__">No Role Assigned</option>
          <option v-for="role in roles" :key="role.id" :value="role.id">
            {{ role.name }}
          </option>
        </select>

        <!-- Filter by Status -->
        <select
          v-model="selectedStatus"
          class="h-10 rounded-lg border border-slate-200 bg-white px-3 text-xs font-semibold text-slate-700 shadow-2xs focus:border-blue-500 focus:outline-none cursor-pointer"
        >
          <option value="">Filter by Status</option>
          <option value="true">Active</option>
          <option value="false">Inactive</option>
        </select>
      </div>
    </div>

    <!-- 2. Table Section -->
    <div class="overflow-x-auto">
      <table class="w-full text-left text-xs">
        <!-- Table Header -->
        <thead class="border-b border-slate-200 bg-slate-50 text-xs font-semibold text-slate-600">
          <tr>
            <th class="px-7 py-4">Name</th>
            <th class="px-4 py-4">Email</th>
            <th class="px-4 py-4">Role</th>
            <th class="px-4 py-4">Status</th>
            <th class="px-4 py-4">Last Login</th>
            <th class="px-7 py-4 text-right">Actions</th>
          </tr>
        </thead>

        <tbody class="divide-y divide-slate-100">
          <!-- Loading Indicator -->
          <tr v-if="isLoading">
            <td colspan="6" class="h-[310px]">
              <div class="flex flex-col items-center justify-center text-center">
                <UIcon name="i-lucide-loader-2" class="mb-3 h-6 w-6 animate-spin text-blue-500" />
                <p class="text-sm text-slate-400">Loading users...</p>
              </div>
            </td>
          </tr>

          <!-- Data Users -->
          <template v-else-if="displayedUsers.length > 0">
            <tr
              v-for="item in displayedUsers"
              :key="item.id"
              class="bg-white transition-colors hover:bg-slate-50/60"
            >
              <!-- Name -->
              <td class="whitespace-nowrap px-7 py-4 font-bold text-slate-900">
                {{ item.full_name }}
              </td>

              <!-- Email -->
              <td class="whitespace-nowrap px-4 py-4 text-slate-500">
                {{ item.email }}
              </td>

              <!-- Role Badge -->
              <td class="whitespace-nowrap px-4 py-4">
                <span
                  class="inline-flex items-center rounded-md border px-2.5 py-1 text-[10px] font-semibold"
                  :class="getRoleBadgeClass(item.role_name)"
                >
                  {{ item.role_name || 'Belum Memiliki Role' }}
                </span>
              </td>

              <!-- Status Badge -->
              <td class="whitespace-nowrap px-4 py-4">
                <span
                  class="inline-flex items-center rounded-full border px-2.5 py-0.5 text-[10px] font-semibold"
                  :class="
                    item.is_active
                      ? 'border-emerald-200 bg-emerald-50 text-emerald-700'
                      : 'border-slate-200 bg-slate-100 text-slate-600'
                  "
                >
                  {{ item.is_active ? 'Active' : 'Inactive' }}
                </span>
              </td>

              <!-- Last Login -->
              <td class="whitespace-nowrap px-4 py-4 text-[11px] text-slate-400">
                {{ formatDateTime(item.last_login_at) }}
              </td>

              <!-- Actions -->
              <td class="whitespace-nowrap px-7 py-4 text-right">
                <UDropdownMenu :items="getActionItems(item)" :content="{ align: 'end' }">
                  <button
                    type="button"
                    class="inline-flex h-8 w-8 cursor-pointer items-center justify-center rounded-lg text-slate-400 transition-colors hover:bg-slate-100 hover:text-slate-700"
                    aria-label="User actions"
                  >
                    <UIcon name="i-lucide-ellipsis-vertical" class="h-4 w-4" />
                  </button>
                </UDropdownMenu>
              </td>
            </tr>
          </template>

          <!-- Empty State -->
          <tr v-else>
            <td colspan="6" class="h-[310px]">
              <div class="flex flex-col items-center justify-center px-4 text-center">
                <div
                  class="mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-slate-50"
                >
                  <UIcon name="i-lucide-clock-3" class="h-6 w-6 text-slate-400" />
                </div>

                <h3 class="text-sm font-semibold text-slate-800">No users found</h3>

                <p class="mt-2 max-w-md text-xs leading-relaxed text-slate-400">
                  No users match your current filters. Try adjusting your search or filters.
                </p>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 3. Footer & Pagination -->
    <div
      class="flex flex-col gap-3 border-t border-slate-200 bg-slate-50 px-6 py-5 sm:flex-row sm:items-center sm:justify-between"
    >
      <!-- Result Information -->
      <p class="text-[11px] text-slate-500">
        Showing
        <span class="font-semibold text-slate-700">
          {{ pagination.total ? (pagination.page - 1) * pagination.page_size + 1 : 0 }}
        </span>
        to
        <span class="font-semibold text-slate-700">
          {{ Math.min(pagination.page * pagination.page_size, pagination.total) }}
        </span>
        of
        <span class="font-semibold text-slate-700">
          {{ pagination.total }}
        </span>
        results
      </p>

      <!-- Pagination Buttons -->
      <div class="flex items-center">
        <!-- Previous -->
        <button
          type="button"
          class="inline-flex h-8 w-8 cursor-pointer items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-500 transition-colors hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-40"
          :disabled="pagination.page <= 1"
          @click="changePage(pagination.page - 1)"
        >
          <UIcon name="i-lucide-chevron-left" class="h-3.5 w-3.5" />
        </button>

        <!-- Page Numbers -->
        <button
          v-for="p in pagination.total_pages"
          :key="p"
          type="button"
          class="inline-flex h-8 w-8 cursor-pointer items-center justify-center rounded-lg text-xs font-semibold transition-colors"
          :class="
            pagination.page === p
              ? 'border border-blue-400 bg-[#e8f2fe] text-[#2563eb]'
              : 'border border-slate-200 bg-white text-slate-600 hover:bg-slate-100'
          "
          @click="changePage(p)"
        >
          {{ p }}
        </button>

        <!-- Next -->
        <button
          type="button"
          class="inline-flex h-8 w-8 cursor-pointer items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-500 transition-colors hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-40"
          :disabled="pagination.page >= pagination.total_pages"
          @click="changePage(pagination.page + 1)"
        >
          <UIcon name="i-lucide-chevron-right" class="h-3.5 w-3.5" />
        </button>
      </div>
    </div>
  </div>
</template>
