export interface EngineeringDashboardParams {
  year?: number | null
  business_unit?: string | null
}

export interface EngineeringDashboardFilters {
  year: number | null
  business_unit: string | null
}

export interface EngineeringDashboardSummary {
  total_projects: number
  active_projects: number
  completed_projects: number
  overdue_projects: number
  on_track_rate: number
  completion_rate: number
  average_project_performance: number | null
}

export interface EngineeringStatusCount {
  id: string
  code: string
  name: string
  count: number
}

export interface EngineeringIndustryItem {
  id: string
  code: string
  name: string
  project_count: number
}

export interface EngineeringFeaturedPortfolioItem {
  id: string
  project_code: string
  project_name: string
  cover_image_url: string | null
}

export interface EngineeringDashboardData {
  as_of: string
  filters: EngineeringDashboardFilters
  financial_visible: boolean
  summary: EngineeringDashboardSummary
  status_counts: EngineeringStatusCount[]
  by_industry: EngineeringIndustryItem[]
  featured_portfolio: EngineeringFeaturedPortfolioItem[]
  internal_resource_utilization: Record<string, unknown> | null
  historical_comparisons: Record<string, unknown> | null
}

export interface EngineeringDashboardResponse {
  success: boolean
  message: string
  data: EngineeringDashboardData
  meta: unknown | null
}
