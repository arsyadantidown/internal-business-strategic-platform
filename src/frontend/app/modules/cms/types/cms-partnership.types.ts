export interface PartnershipTypeItem {
  id: string
  code: string
  name: string
  description: string | null
}

export interface PartnershipCategoryItem {
  id: string
  code: string
  name: string
  description: string | null
  partner_types: PartnershipTypeItem[]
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
  exclusivity_status: 'NON_EXCLUSIVE' | 'PROJECT_BASED_EXCLUSIVITY'
  previous_period_id?: string | null
}

export interface PartnershipAgreementPayload {
  agreement_type: 'NDA' | 'PKS'
  status: 'NOT_STARTED' | 'ACTIVE' | 'EXPIRED' | 'TERMINATED'
  file_url?: string | null
  previous_agreement_id?: string | null
}

export interface PartnershipInitiativePayload {
  project_id: string
  product_id?: string | null
  end_user_id: string
  contract_lead: 'PARTNER' | 'BANGUNINDO'
}

export interface PartnershipCreatePayload {
  partner_type_id: string
  company_brand: string
  company_legal_name: string
  city?: string | null
  country?: string | null
  website?: string | null
  folder_link?: string | null
  register_status: string
  business_description?: string | null
  core_solution_category?: string | null
  partner_label?: string | null
  product?: string | null
  primary_contact: PartnershipContactPayload
  secondary_contact?: PartnershipContactPayload | null
  contract_periods: PartnershipContractPeriodPayload[]
  agreements: PartnershipAgreementPayload[]
  documents: never[]
  initiatives: PartnershipInitiativePayload[]
}

export interface PartnershipCreateResponse {
  success: boolean
  message: string
  data: any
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
  is_active: boolean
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
