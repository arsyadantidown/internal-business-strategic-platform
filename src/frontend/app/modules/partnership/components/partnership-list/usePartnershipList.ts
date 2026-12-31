import { computed, ref, watch } from 'vue'
import type { Partner, PartnershipFilterState } from './partnership.types'
import { createPartnershipFilters, partners as allPartners } from './partnership.data'

export function usePartnershipList() {
  const filters = ref<PartnershipFilterState>(createPartnershipFilters())
  const currentPage = ref(1)
  const pageSize = ref(10)

  const matchesSearch = (partner: Partner, keyword: string) => {
    const haystack = [
      partner.name,
      partner.legalName,
      partner.category,
      partner.city,
      partner.country,
      partner.registerStatus,
      partner.isActive ? 'active' : 'inactive'
    ]
      .join(' ')
      .toLowerCase()
    return haystack.includes(keyword)
  }

  const filteredPartners = computed(() => {
    const keyword = filters.value.search.trim().toLowerCase()

    return allPartners.filter((partner) => {
      if (keyword && !matchesSearch(partner, keyword)) return false
      if (filters.value.isActive === 'active' && !partner.isActive) return false
      if (filters.value.isActive === 'inactive' && partner.isActive) return false
      return true
    })
  })

  const totalPages = computed(() => Math.max(1, Math.ceil(filteredPartners.value.length / pageSize.value)))

  const paginatedPartners = computed(() => {
    const start = (currentPage.value - 1) * pageSize.value
    return filteredPartners.value.slice(start, start + pageSize.value)
  })

  watch([totalPages, pageSize], () => {
    if (currentPage.value > totalPages.value) currentPage.value = totalPages.value
    if (currentPage.value < 1) currentPage.value = 1
  })

  watch(
    () => [filters.value.search, filters.value.isActive],
    () => {
      currentPage.value = 1
    }
  )

  const setPage = (page: number) => {
    currentPage.value = page
  }

  const setPageSize = (size: number) => {
    pageSize.value = size
    currentPage.value = 1
  }

  const resetFilters = () => {
    filters.value = createPartnershipFilters()
    currentPage.value = 1
  }

  return {
    filters,
    currentPage,
    pageSize,
    filteredPartners,
    paginatedPartners,
    totalPages,
    setPage,
    setPageSize,
    resetFilters
  }
}

export function downloadPartnersCsv(rows: Partner[], filename = 'partners') {
  const headers = [
    'Company Brand',
    'Company Legal Name',
    'Type Partner',
    'City',
    'Country',
    'Register Status',
    'Active Status'
  ]

  const escape = (value: string) => `"${value.replace(/"/g, '""')}"`

  const lines = rows.map((partner) =>
    [
      partner.name,
      partner.legalName,
      partner.category,
      partner.city,
      partner.country,
      partner.registerStatus,
      partner.isActive ? 'Active' : 'Inactive'
    ]
      .map((value) => escape(String(value)))
      .join(',')
  )

  const csv = [headers.map(escape).join(','), ...lines].join('\r\n')
  const blob = new Blob([`\uFEFF${csv}`], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `${filename}-${new Date().toISOString().slice(0, 10)}.csv`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}
