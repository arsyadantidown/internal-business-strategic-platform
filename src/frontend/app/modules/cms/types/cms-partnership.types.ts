export interface PartnershipTypeItem {
  id: string
  code: string
  name: string
  description: string | null
}
export interface PartnershipKpiData {
  total_partnerships: number
  active_partnerships: number
  inactive_partnerships: number
  completed_partnerships: number
  incomplete_partnerships: number
}

export interface PartnershipKpiResponse {
  success: boolean
  message: string
  data: PartnershipKpiData
  meta?: unknown | null
}

export interface PartnershipCategoryItem {
  id: string
  code: string
  name: string
  description: string | null
  partner_types: PartnershipTypeItem[]
}

export interface PartnershipExportParams {
  search?: string | null
  include_inactive?: boolean
  completion_status?: 'COMPLETE' | 'INCOMPLETE' | null
}

export interface PartnershipCategoriesResponse {
  success: boolean
  message: string
  data: PartnershipCategoryItem[]
}

export interface PartnershipContactPayload {
  name: string
  honorific?: string | null
  position?: string | null
  phone_number?: string | null
  email?: string | null
}

export interface PartnershipContractPeriodPayload {
  start_date: string
  end_date: string
  contract_type: 'NEW' | 'RENEWAL'
  exclusivity_status: 'EXCLUSIVE' | 'NON_EXCLUSIVE' | 'PROJECT_BASED_EXCLUSIVITY'
}

export interface PartnershipDocumentPayload {
  document_type: 'NDA' | 'PKS'
  file_url?: string | null
  notes?: string | null
}

export interface PartnershipInitiativePayload {
  project_id: string
  product_id?: string | null
  end_user_id: string
  contract_lead: 'PARTNER' | 'BANGUNINDO'
}

export interface PartnershipResourcesPayload {
  folder_link?: string | null
  notes?: string | null
}

export interface PartnershipDocumentUploadResponse {
  success: boolean
  message: string
  data?: PartnershipDocumentItem
}

export interface PartnershipCreatePayload {
  partner_type_id: string
  company_brand: string
  company_legal_name: string
  city?: string | null
  country?: string | null
  website?: string | null
  resources?: PartnershipResourcesPayload
  register_status: string
  business_description?: string | null
  core_solution_category?: string | null
  partner_label?: string | null
  product?: string | null
  primary_contact: PartnershipContactPayload
  secondary_contact?: PartnershipContactPayload | null
  contract_periods: PartnershipContractPeriodPayload[]

  documents: PartnershipDocumentPayload[]
  initiatives: PartnershipInitiativePayload[]
}

export interface PartnershipCreatedDocumentItem {
  id: string
  document_type: 'NDA' | 'PKS' | string
}

export interface PartnershipCreateResponseData {
  id: string
  partner_id: string
  company_brand: string
  company_legal_name: string
  documents: PartnershipCreatedDocumentItem[]
}

export interface PartnershipCreateResponse {
  success: boolean
  message: string
  data: PartnershipCreateResponseData
  meta?: unknown | null
}

export interface PartnershipCompletionStatus {
  status: 'COMPLETE' | 'INCOMPLETE' | string
  completed_fields: number
  total_required_fields: number
  missing_fields: string[]
}

export interface PartnershipPagination {
  page: number
  page_size: number
  total: number
  total_pages: number
}

export interface PartnershipListParams {
  page?: number
  page_size?: number
  search?: string
  include_inactive?: boolean
  completion_status?: 'COMPLETE' | 'INCOMPLETE'
}

export interface PartnershipListItem {
  id: string
  partner_id: string
  company_brand: string
  company_legal_name: string
  partner_type: string
  city: string | null
  country: string | null
  register_status: string
  created_by: string | null
  updated_by: string | null
  is_active: boolean
  created_at: string
  updated_at: string
  completion_status?: PartnershipCompletionStatus
}

export interface PartnershipListResponse {
  success: boolean
  message: string
  data: {
    items: PartnershipListItem[]
    pagination: PartnershipPagination
  }
  meta: unknown | null
}
export interface PartnershipDeleteResponse {
  success: boolean
  message: string
  data?: unknown
}

export interface PartnershipDocumentItem {
  id: string
  document_type: string
  file_name: string | null
  file_url: string | null
  mime_type: string | null
  file_size: number | null
  notes: string | null
  uploaded_at: string
}

export interface PartnershipDocumentDeleteResponse {
  success: boolean
  message: string
  data?: unknown
}

export interface PartnershipDetailData {
  id: string
  partner_identity: {
    partner_category: { id: string; code: string; name: string; description: string | null }
    partner_type: { id: string; code: string; name: string; description: string | null }
    company_brand: string
    company_legal_name: string
    business_description: string | null
    core_solution_category: string | null
    city: string | null
    country: string | null
    website: string | null
    partner_label: string | null
    product: string | null
  }
  partnership_status: {
    register_status: string
  }
  completion_status: PartnershipCompletionStatus
  contract: {
    periods: Array<{
      id: string
      start_date: string
      end_date: string
      contract_type: string
      exclusivity_status: string
    }>
    documents: PartnershipDocumentItem[]
  }
  contacts: {
    primary: (PartnershipContactPayload & { id: string }) | null
    secondary: (PartnershipContactPayload & { id: string; company_name?: string | null }) | null
  }
  initiatives: Array<{
    id: string
    project: { id: string; project_code: string; project_name: string }
    product: { id: string; product_name: string; product_description: string } | null
    end_user: { id: string; customer_name: string }
    contract_lead: string
  }>
  resources: {
    folder_link: string | null
    notes?: string | null
  }
}

export interface PartnershipDetailResponse {
  success: boolean
  message: string
  data: PartnershipDetailData
  meta: unknown | null
}

export interface PartnershipUpdatePayload {
  partner_type_id?: string
  is_active?: boolean
  company_brand?: string
  company_legal_name?: string
  city?: string | null
  country?: string | null
  website?: string | null
  resources?: PartnershipResourcesPayload
  register_status?: string
  business_description?: string | null
  core_solution_category?: string | null
  partner_label?: string | null
  product?: string | null
  primary_contact?: PartnershipContactPayload | null
  secondary_contact?: PartnershipContactPayload | null
  contract_periods?: PartnershipContractPeriodPayload[]
  initiatives?: PartnershipInitiativePayload[]
  documents?: PartnershipDocumentPayload[]
}

export interface PartnershipUpdateResponse {
  success: boolean
  message: string
  data: PartnershipDetailData
}
