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
