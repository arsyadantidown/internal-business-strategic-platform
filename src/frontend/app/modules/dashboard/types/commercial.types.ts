export type CommercialBusinessUnit = 'ITMS' | 'CSD' | 'SI'

export interface CommercialDashboardParams {
  year?: number | null
  business_unit?: CommercialBusinessUnit | string | null
}

export interface CommercialSummary {
  total_deals: number
  pipeline: number
  won: number
  lost: number
  win_rate_percent: number
  conversion_rate_percent: number
  pipeline_value: string
  won_value: string
  lost_value: string
  avg_won_value: string
}

export interface CommercialFunnelItem {
  code: 'ON_GOING' | 'ON_PROPOSAL' | 'CLOSED' | 'CANCELED' | string
  name: string
  count: number
  value: string
}

export interface CommercialBreakdownBase {
  total: number
  pipeline: number
  won: number
  lost: number
  win_rate_percent: number
  pipeline_value: string
  won_value: string
}

export interface CommercialBusinessUnitItem extends CommercialBreakdownBase {
  business_unit: string
}

export interface CommercialYearItem extends CommercialBreakdownBase {
  year: number
}

export interface CommercialAccountManagerItem extends CommercialBreakdownBase {
  account_manager: string
}

export interface CommercialIndustryItem extends CommercialBreakdownBase {
  industry: string
}

export interface CommercialCustomerTypeItem extends CommercialBreakdownBase {
  customer_type: string
}

export interface CommercialCompanySizeItem extends CommercialBreakdownBase {
  company_size: string
}

export interface CommercialTopCustomerItem {
  customer_name: string
  deals: number
  won: number
  won_value: string
}

export interface CommercialTopPartnerItem {
  partner: string
  role: string
  deals: number
  won: number
}

export interface CommercialDashboardData {
  as_of: string
  filters: {
    year: number | null
    business_unit: string | null
  }
  financial_visible: boolean
  summary: CommercialSummary
  funnel: CommercialFunnelItem[]
  by_business_unit: CommercialBusinessUnitItem[]
  by_year: CommercialYearItem[]
  by_account_manager: CommercialAccountManagerItem[]
  by_industry: CommercialIndustryItem[]
  by_customer_type: CommercialCustomerTypeItem[]
  by_company_size: CommercialCompanySizeItem[]
  top_customers: CommercialTopCustomerItem[]
  top_partners: CommercialTopPartnerItem[]
  open_proposals: unknown[]
}

export interface CommercialDashboardResponse {
  success: boolean
  message: string
  data: CommercialDashboardData
  meta: unknown | null
}
