<script setup lang="ts">
import type { ProductFilters, ProductItem, ProductStatusRef } from '../../types/product.types'
import ProductStatusBadge from './ProductStatusBadge.vue'

interface Props {
  items: ProductItem[]
  isLoading: boolean
  loadError: string
  totalCount: number
  totalResults: number
  filters: ProductFilters
  statuses: ProductStatusRef[]
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'add' | 'retry'): void
  (e: 'edit' | 'delete', item: ProductItem): void
  (e: 'update:filters', filters: ProductFilters): void
}>()

const handleStatusChange = (event: Event) => {
  const productStatusId = (event.target as HTMLSelectElement).value
  emit('update:filters', { ...props.filters, productStatusId })
}
</script>

<template>
  <div class="overflow-hidden rounded-xl border border-slate-200/80 bg-white shadow-xs">
    <div class="flex flex-col gap-3 border-b border-slate-100 p-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h2 class="text-sm font-semibold text-slate-900">
          Product Library
        </h2>
        <p class="text-[11px] font-medium text-slate-500">
          {{ totalResults }} of {{ totalCount }} products
        </p>
      </div>

      <div class="flex flex-wrap items-center gap-3">
        <p class="text-[11px] font-medium text-slate-400">
          Sorted alphabetically by product name
        </p>

        <div class="relative">
          <select
            :value="filters.productStatusId"
            class="h-8.5 cursor-pointer appearance-none rounded-lg border border-slate-200 bg-white pr-8 pl-3 text-xs font-medium text-slate-700 shadow-2xs transition-colors hover:border-slate-300 focus:border-blue-500 focus:outline-none"
            aria-label="Filter by product status"
            @change="handleStatusChange"
          >
            <option value="">
              Status: All statuses
            </option>
            <option
              v-for="status in statuses"
              :key="status.id"
              :value="status.id"
            >
              Status: {{ status.name }}
            </option>
          </select>
          <UIcon
            name="i-lucide-chevron-down"
            class="pointer-events-none absolute top-1/2 right-2.5 h-3.5 w-3.5 -translate-y-1/2 text-slate-400"
          />
        </div>
      </div>
    </div>

    <div class="overflow-x-auto">
      <table class="w-full min-w-[720px] text-left text-xs">
        <thead class="border-b border-slate-100 bg-slate-50/70">
          <tr>
            <th class="px-4 py-3 text-[10px] font-semibold tracking-wide text-slate-500 uppercase">
              Product
            </th>
            <th class="px-4 py-3 text-[10px] font-semibold tracking-wide text-slate-500 uppercase">
              Description
            </th>
            <th class="px-4 py-3 text-[10px] font-semibold tracking-wide text-slate-500 uppercase">
              Status
            </th>
            <th class="px-4 py-3 text-right text-[10px] font-semibold tracking-wide text-slate-500 uppercase">
              Actions
            </th>
          </tr>
        </thead>

        <tbody
          v-if="isLoading"
          class="divide-y divide-slate-100"
        >
          <tr
            v-for="row in 5"
            :key="row"
            class="animate-pulse"
          >
            <td class="px-4 py-3">
              <div class="h-3.5 w-36 rounded-full bg-slate-100" />
            </td>
            <td class="px-4 py-3">
              <div class="h-3.5 w-64 rounded-full bg-slate-100" />
            </td>
            <td class="px-4 py-3">
              <div class="h-5 w-20 rounded-full bg-slate-100" />
            </td>
            <td class="px-4 py-3 text-right">
              <div class="inline-flex h-6 w-14 rounded-md bg-slate-100" />
            </td>
          </tr>
        </tbody>

        <tbody
          v-else-if="loadError"
          class="divide-y divide-slate-100"
        >
          <tr>
            <td
              colspan="4"
              class="px-4 py-8"
            >
              <div class="flex flex-col items-center gap-2 text-center">
                <UIcon
                  name="i-lucide-alert-triangle"
                  class="h-7 w-7 text-amber-500"
                />
                <div>
                  <p class="text-xs font-semibold text-slate-800">
                    Failed to load products
                  </p>
                  <p class="mt-0.5 max-w-md text-[11px] text-slate-500">
                    {{ loadError }}
                  </p>
                </div>
                <button
                  type="button"
                  class="mt-1 inline-flex h-8.5 items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 text-xs font-semibold text-slate-700 shadow-xs transition-all hover:bg-slate-50 cursor-pointer"
                  @click="emit('retry')"
                >
                  <UIcon
                    name="i-lucide-rotate-ccw"
                    class="h-3.5 w-3.5"
                  />
                  <span>Retry</span>
                </button>
              </div>
            </td>
          </tr>
        </tbody>

        <tbody
          v-else-if="items.length === 0"
          class="divide-y divide-slate-100"
        >
          <tr>
            <td
              colspan="4"
              class="px-4 py-10"
            >
              <div class="flex flex-col items-center gap-2.5 text-center">
                <UIcon
                  name="i-lucide-package-open"
                  class="h-8 w-8 text-slate-300"
                />
                <div>
                  <p class="text-xs font-semibold text-slate-700">
                    No products found
                  </p>
                  <p class="mt-0.5 text-[11px] text-slate-500">
                    {{
                      totalCount === 0
                        ? 'Get started by adding your first product.'
                        : 'Change the status filter to see other products.'
                    }}
                  </p>
                </div>
                <button
                  v-if="totalCount === 0"
                  type="button"
                  class="mt-1 inline-flex h-8.5 items-center gap-1.5 rounded-lg bg-blue-600 px-3 text-xs font-semibold text-white shadow-xs transition-all hover:bg-blue-700 cursor-pointer"
                  @click="emit('add')"
                >
                  <UIcon
                    name="i-lucide-plus"
                    class="h-3.5 w-3.5"
                  />
                  <span>Add Product</span>
                </button>
              </div>
            </td>
          </tr>
        </tbody>

        <tbody
          v-else
          class="divide-y divide-slate-100"
        >
          <tr
            v-for="item in items"
            :key="item.id"
            class="transition-colors hover:bg-slate-50/70"
          >
            <td class="px-4 py-3">
              <div class="flex items-center gap-2.5">
                <div class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-blue-600">
                  <UIcon
                    name="i-lucide-package"
                    class="h-4 w-4"
                  />
                </div>
                <p class="max-w-[220px] truncate font-semibold text-slate-800">
                  {{ item.productName }}
                </p>
              </div>
            </td>

            <td class="max-w-md px-4 py-3">
              <p
                class="line-clamp-2 text-[11px] leading-4 text-slate-500"
                :title="item.productDescription"
              >
                {{ item.productDescription || 'No description provided' }}
              </p>
            </td>

            <td class="px-4 py-3">
              <ProductStatusBadge
                :status="item.productStatus"
                :label="item.productStatusName"
              />
            </td>

            <td class="px-4 py-3">
              <div class="flex justify-end gap-1.5">
                <button
                  type="button"
                  class="inline-flex h-6.5 w-6.5 items-center justify-center rounded-lg text-slate-400 transition-colors hover:bg-blue-50 hover:text-blue-600 cursor-pointer"
                  title="Edit product"
                  aria-label="Edit product"
                  @click="emit('edit', item)"
                >
                  <UIcon
                    name="i-lucide-pencil"
                    class="h-3.5 w-3.5"
                  />
                </button>

                <button
                  type="button"
                  class="inline-flex h-6.5 w-6.5 items-center justify-center rounded-lg text-slate-400 transition-colors hover:bg-rose-50 hover:text-rose-600 cursor-pointer"
                  title="Delete product"
                  aria-label="Delete product"
                  @click="emit('delete', item)"
                >
                  <UIcon
                    name="i-lucide-trash-2"
                    class="h-3.5 w-3.5"
                  />
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div
      v-if="$slots.footer"
      class="border-t border-slate-100 px-4 py-3"
    >
      <slot name="footer" />
    </div>
  </div>
</template>
