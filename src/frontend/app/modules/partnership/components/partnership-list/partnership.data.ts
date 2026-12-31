import type {
  FilterOption,
  Partner,
  PartnershipFilterState
} from './partnership.types'

export const createPartnershipFilters = (): PartnershipFilterState => ({
  search: '',
  isActive: 'all',
  categories: [],
  statuses: [],
  contractStatuses: [],
  industries: [],
  expertises: [],
  locations: []
})

export const activeStatusOptions: FilterOption[] = [
  { label: 'All Status', value: 'all' },
  { label: 'Active', value: 'active' },
  { label: 'Inactive', value: 'inactive' }
]

export const partners: Partner[] = [
  { id: 'PIN-2026-001', name: 'Accenture', legalName: 'Accenture plc', category: 'Technology Partner', industry: 'Technology', expertise: 'Business Consulting', city: 'New York', country: 'United States', location: 'United States', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2027-05-31', lastUpdated: '2026-10-01T08:44:00', partnerType: 'Strategic Partner', hasActiveProject: true },
  { id: 'PIN-2026-002', name: 'Toshiba Infrastructure Systems', legalName: 'Toshiba Infrastructure Systems & Solutions Corporation', category: 'Service Partner', industry: 'Manufacturing', expertise: 'Industrial Automation', city: 'Tokyo', country: 'Japan', location: 'Japan', registerStatus: 'Expired', isActive: false, status: 'Expired', contractStatus: 'Expired', contractEndDate: '2025-04-30', lastUpdated: '2026-09-27T09:18:00', partnerType: 'Technology Provider', hasActiveProject: false },
  { id: 'PIN-2026-003', name: 'Schneider Electric', legalName: 'Schneider Electric SE', category: 'Service Partner', industry: 'Energy & Utilities', expertise: 'Industrial Automation', city: 'Paris', country: 'France', location: 'Europe', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2026-10-05', lastUpdated: '2026-10-02T13:58:00', partnerType: 'Strategic Partner', hasActiveProject: true },
  { id: 'PIN-2026-004', name: 'Enterprise Software Group', legalName: 'Enterprise Software Group Pte. Ltd.', category: 'Technology Partner', industry: 'Technology', expertise: 'Cloud Platform', city: 'Singapore', country: 'Singapore', location: 'Singapore', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2027-08-15', lastUpdated: '2026-09-28T15:22:00', partnerType: 'Reseller', hasActiveProject: true },
  { id: 'PIN-2026-005', name: 'Global Cloud Solutions', legalName: 'PT Global Cloud Solutions Indonesia', category: 'Channel Partner', industry: 'Technology', expertise: 'Cloud Platform', city: 'Jakarta', country: 'Indonesia', location: 'Indonesia', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2026-11-01', lastUpdated: '2026-09-29T17:10:00', partnerType: 'Reseller', hasActiveProject: true },
  { id: 'PIN-2026-006', name: 'PT Nusantara Teknologi', legalName: 'PT Nusantara Teknologi Solusi', category: 'Technology Partner', industry: 'Technology', expertise: 'Digital Transformation', city: 'Bandung', country: 'Indonesia', location: 'Indonesia', registerStatus: 'Under Review', isActive: false, status: 'Under Review', contractStatus: 'Pending', contractEndDate: '2027-01-15', lastUpdated: '2026-09-20T10:05:00', partnerType: 'Implementation Partner', hasActiveProject: false },
  { id: 'PIN-2026-007', name: 'DataSphere Analytics', legalName: 'DataSphere Analytics Pte. Ltd.', category: 'Technology Partner', industry: 'Financial Services', expertise: 'Data Analytics', city: 'Singapore', country: 'Singapore', location: 'Singapore', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2027-03-22', lastUpdated: '2026-09-15T14:30:00', partnerType: 'Strategic Partner', hasActiveProject: true },
  { id: 'PIN-2026-008', name: 'AI Vision Labs', legalName: 'AI Vision Labs, Inc.', category: 'Technology Partner', industry: 'Technology', expertise: 'AI & Machine Learning', city: 'San Francisco', country: 'United States', location: 'United States', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2027-06-30', lastUpdated: '2026-09-10T11:20:00', partnerType: 'Technology Provider', hasActiveProject: true },
  { id: 'PIN-2026-009', name: 'CloudNine Infrastructure', legalName: 'CloudNine Infrastructure Sdn. Bhd.', category: 'Channel Partner', industry: 'Telecommunications', expertise: 'Network Solution', city: 'Kuala Lumpur', country: 'Malaysia', location: 'Malaysia', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2026-12-20', lastUpdated: '2026-08-05T09:00:00', partnerType: 'Reseller', hasActiveProject: true },
  { id: 'PIN-2026-010', name: 'SecureNet Cyber', legalName: 'SecureNet Cybersecurity LLC', category: 'Technology Partner', industry: 'Financial Services', expertise: 'Cybersecurity', city: 'Austin', country: 'United States', location: 'United States', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2027-02-28', lastUpdated: '2026-09-25T16:45:00', partnerType: 'Strategic Partner', hasActiveProject: true },
  { id: 'PIN-2026-011', name: 'IoT Dynamics', legalName: 'IoT Dynamics Co., Ltd.', category: 'Technology Partner', industry: 'Manufacturing', expertise: 'IoT Solution', city: 'Osaka', country: 'Japan', location: 'Japan', registerStatus: 'Under Review', isActive: false, status: 'Under Review', contractStatus: 'Pending', contractEndDate: '2027-04-10', lastUpdated: '2026-09-18T13:15:00', partnerType: 'Implementation Partner', hasActiveProject: false },
  { id: 'PIN-2026-012', name: 'Digital Consulting Partners', legalName: 'Digital Consulting Partners Pty Ltd', category: 'Service Partner', industry: 'Other', expertise: 'Business Consulting', city: 'Sydney', country: 'Australia', location: 'Australia', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2027-07-31', lastUpdated: '2026-09-05T10:00:00', partnerType: 'Consulting Partner', hasActiveProject: true },
  { id: 'PIN-2026-013', name: 'GreenGrid Energy Systems', legalName: 'GreenGrid Energy Systems GmbH', category: 'Service Partner', industry: 'Energy & Utilities', expertise: 'Digital Transformation', city: 'Berlin', country: 'Germany', location: 'Europe', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2026-10-20', lastUpdated: '2026-09-12T15:40:00', partnerType: 'Strategic Partner', hasActiveProject: true },
  { id: 'PIN-2026-014', name: 'FinEdge Financial Tech', legalName: 'FinEdge Financial Technologies Pte. Ltd.', category: 'Technology Partner', industry: 'Financial Services', expertise: 'Data Analytics', city: 'Singapore', country: 'Singapore', location: 'Singapore', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2027-05-18', lastUpdated: '2026-09-22T08:50:00', partnerType: 'Technology Provider', hasActiveProject: true },
  { id: 'PIN-2026-015', name: 'MedTech Solutions', legalName: 'MedTech Solutions Inc.', category: 'Service Partner', industry: 'Healthcare', expertise: 'AI & Machine Learning', city: 'Boston', country: 'United States', location: 'United States', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2027-09-30', lastUpdated: '2026-08-28T12:10:00', partnerType: 'Implementation Partner', hasActiveProject: true },
  { id: 'PIN-2026-016', name: 'LogiChain Systems', legalName: 'PT LogiChain Systems Nusantara', category: 'Channel Partner', industry: 'Transportation & Logistics', expertise: 'Network Solution', city: 'Surabaya', country: 'Indonesia', location: 'Indonesia', registerStatus: 'Under Review', isActive: false, status: 'Under Review', contractStatus: 'Pending', contractEndDate: '2026-11-15', lastUpdated: '2026-09-08T17:25:00', partnerType: 'Reseller', hasActiveProject: false },
  { id: 'PIN-2026-017', name: 'RetailFlow Digital', legalName: 'RetailFlow Digital Co., Ltd.', category: 'Marketing Partner', industry: 'Retail & Consumer Goods', expertise: 'Digital Transformation', city: 'Bangkok', country: 'Thailand', location: 'Thailand', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2026-10-28', lastUpdated: '2026-09-30T09:05:00', partnerType: 'Reseller', hasActiveProject: true },
  { id: 'PIN-2026-018', name: 'GovTech Integrators', legalName: 'PT GovTech Integrators Indonesia', category: 'Service Partner', industry: 'Government & Public Sector', expertise: 'Digital Transformation', city: 'Jakarta', country: 'Indonesia', location: 'Indonesia', registerStatus: 'Under Review', isActive: false, status: 'Under Review', contractStatus: 'Pending', contractEndDate: '2027-03-05', lastUpdated: '2026-09-02T11:55:00', partnerType: 'Strategic Partner', hasActiveProject: false },
  { id: 'PIN-2026-019', name: 'TelcoBridge Communications', legalName: 'TelcoBridge Communications Berhad', category: 'Channel Partner', industry: 'Telecommunications', expertise: 'Network Solution', city: 'Kuala Lumpur', country: 'Malaysia', location: 'Malaysia', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2027-04-25', lastUpdated: '2026-09-26T14:20:00', partnerType: 'Strategic Partner', hasActiveProject: true },
  { id: 'PIN-2026-020', name: 'RenewCo Energy', legalName: 'RenewCo Energy Pty Ltd', category: 'Service Partner', industry: 'Energy & Utilities', expertise: 'Industrial Automation', city: 'Melbourne', country: 'Australia', location: 'Australia', registerStatus: 'Expired', isActive: false, status: 'Expired', contractStatus: 'Expired', contractEndDate: '2026-02-28', lastUpdated: '2026-07-15T10:40:00', partnerType: 'Technology Provider', hasActiveProject: false },
  { id: 'PIN-2026-021', name: 'AdWorx Marketing', legalName: 'AdWorx Marketing JSC', category: 'Marketing Partner', industry: 'Retail & Consumer Goods', expertise: 'Business Consulting', city: 'Ho Chi Minh City', country: 'Vietnam', location: 'Vietnam', registerStatus: 'Expired', isActive: false, status: 'Expired', contractStatus: 'Expired', contractEndDate: '2026-01-31', lastUpdated: '2026-09-19T16:00:00', partnerType: 'Reseller', hasActiveProject: false },
  { id: 'PIN-2026-022', name: 'LegacyCore Systems', legalName: 'LegacyCore Systems Ltd.', category: 'Service Partner', industry: 'Manufacturing', expertise: 'Industrial Automation', city: 'London', country: 'United Kingdom', location: 'Europe', registerStatus: 'Terminated', isActive: false, status: 'Terminated', contractStatus: 'Terminated', contractEndDate: '2026-03-31', lastUpdated: '2026-06-20T09:30:00', partnerType: 'Consulting Partner', hasActiveProject: false },
  { id: 'PIN-2026-023', name: 'NorthStar Consulting', legalName: 'NorthStar Consulting Group LLC', category: 'Service Partner', industry: 'Other', expertise: 'Business Consulting', city: 'Chicago', country: 'United States', location: 'United States', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2027-08-12', lastUpdated: '2026-09-14T13:45:00', partnerType: 'Consulting Partner', hasActiveProject: true },
  { id: 'PIN-2026-024', name: 'Pacific Cloud Services', legalName: 'Pacific Cloud Services Inc.', category: 'Channel Partner', industry: 'Technology', expertise: 'Cloud Platform', city: 'Manila', country: 'Philippines', location: 'Philippines', registerStatus: 'Active', isActive: true, status: 'Active', contractStatus: 'Active', contractEndDate: '2027-02-14', lastUpdated: '2026-09-21T08:15:00', partnerType: 'Reseller', hasActiveProject: true },
  { id: 'PIN-2026-025', name: 'SmartFactory Automation', legalName: 'SmartFactory Automation Co., Ltd.', category: 'Technology Partner', industry: 'Manufacturing', expertise: 'Industrial Automation', city: 'Nagoya', country: 'Japan', location: 'Japan', registerStatus: 'Draft', isActive: false, status: 'Draft', contractStatus: 'Pending', contractEndDate: '2027-10-01', lastUpdated: '2026-09-29T10:50:00', partnerType: 'Technology Provider', hasActiveProject: false },
  { id: 'PIN-2026-026', name: 'Insight Retail Analytics', legalName: 'PT Insight Retail Analytics', category: 'Technology Partner', industry: 'Retail & Consumer Goods', expertise: 'Data Analytics', city: 'Jakarta', country: 'Indonesia', location: 'Indonesia', registerStatus: 'Draft', isActive: false, status: 'Draft', contractStatus: 'Pending', contractEndDate: '2027-06-18', lastUpdated: '2026-09-27T14:35:00', partnerType: 'Implementation Partner', hasActiveProject: false },
  { id: 'PIN-2026-027', name: 'CyberShield Defense', legalName: 'CyberShield Defense Corporation', category: 'Technology Partner', industry: 'Government & Public Sector', expertise: 'Cybersecurity', city: 'Washington, D.C.', country: 'United States', location: 'United States', registerStatus: 'Terminated', isActive: false, status: 'Terminated', contractStatus: 'Terminated', contractEndDate: '2026-04-15', lastUpdated: '2026-05-30T11:05:00', partnerType: 'Strategic Partner', hasActiveProject: false },
  { id: 'PIN-2026-028', name: 'Vertex AI Solutions', legalName: 'Vertex AI Solutions Pte. Ltd.', category: 'Technology Partner', industry: 'Healthcare', expertise: 'AI & Machine Learning', city: 'Singapore', country: 'Singapore', location: 'Singapore', registerStatus: 'Draft', isActive: false, status: 'Draft', contractStatus: 'Pending', contractEndDate: '2027-11-20', lastUpdated: '2026-09-30T15:10:00', partnerType: 'Technology Provider', hasActiveProject: false }
]

export const createAdvancedFilters = () => ({
  contractEndPreset: 'any' as const,
  contractEndStart: '',
  contractEndEnd: '',
  lastUpdatedPreset: 'any' as const,
  lastUpdatedStart: '',
  lastUpdatedEnd: '',
  partnerTypes: [] as string[],
  activeProjectWith: false,
  activeProjectWithout: false
})

export const partnershipCategories: FilterOption[] = []
export const partnershipStatuses: FilterOption[] = []
export const contractStatuses: FilterOption[] = []
export const industries: FilterOption[] = []
export const expertises: FilterOption[] = []
export const locations: FilterOption[] = []
export const partnerTypes: FilterOption[] = []
export const partnershipStats = []
