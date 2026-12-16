import type { CmsFilterOption } from '../types/cms.types'

/**
 * Mock lookup data for the Add Partnership form.
 * These helpers mimic async API calls so they can be swapped for real
 * endpoints later without touching the form/component layer.
 */

const mockProjects: CmsFilterOption[] = [
  { label: 'Penyediaan Layanan Enterprise Aset Management', value: 'PRJ-2026-001' },
  { label: 'Observability Jaringan', value: 'PRJ-2026-002' },
  { label: 'BSFI', value: 'PRJ-2026-003' },
  { label: 'ERP Enterprise', value: 'PRJ-2026-004' }
]

const mockCustomers: CmsFilterOption[] = [
  { label: 'PLN', value: 'CUST-001' },
  { label: 'Telkomsel', value: 'CUST-002' },
  { label: 'Energi Negara', value: 'CUST-003' },
  { label: 'Bank Online', value: 'CUST-004' },
  { label: 'KOMDIGI', value: 'CUST-005' }
]

const mockProducts: CmsFilterOption[] = [
  { label: 'Bliv', value: 'Bliv' },
  { label: 'Semeru', value: 'Semeru' },
  { label: 'Zabbix', value: 'Zabbix' }
]

const simulateLatency = (ms = 150) => new Promise(resolve => setTimeout(resolve, ms))

export const partnershipLookupApi = {
  async getProjects(): Promise<CmsFilterOption[]> {
    await simulateLatency()
    return [...mockProjects]
  },

  async getCustomers(): Promise<CmsFilterOption[]> {
    await simulateLatency()
    return [...mockCustomers]
  },

  async getProducts(): Promise<CmsFilterOption[]> {
    await simulateLatency()
    return [...mockProducts]
  }
}
