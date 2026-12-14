import type { CmsFilterOption } from '../types/cms.types'

/**
 * Single source of truth for the "Jenis Partner" -> "Tipe Partner" mapping.
 * Update this map to change the available partner types per category.
 */
export const cmsPartnershipTypeMap: Record<string, string[]> = {
  'Product Partner': ['Technology Partner', 'R&D Partner'],
  'Channel Partner': ['Referral Partner', 'Reseller Partner', 'Technology Distributor'],
  'Service Partner': ['Implementation Partner', 'Solution Partner', 'Consulting Partner'],
  'Marketing Partner': ['Education and Talent Partner', 'Community/Industry Association Partner']
}

export const cmsPartnershipCategoryOptions: CmsFilterOption[] = Object.keys(
  cmsPartnershipTypeMap
).map(category => ({ label: category, value: category }))

const baseRegisterStatusValues = ['Need Renewal', 'Complete', 'On Progress', 'Ended']

export const cmsRegisterStatusOptions: CmsFilterOption[] = baseRegisterStatusValues.map(
  value => ({ label: value, value })
)

/**
 * "Partner With Distributor" is only available for Technology Partner.
 */
export const getRegisterStatusOptions = (partnerType: string): CmsFilterOption[] => {
  const values
    = partnerType === 'Technology Partner'
      ? [...baseRegisterStatusValues, 'Partner With Distributor']
      : [...baseRegisterStatusValues]
  return values.map(value => ({ label: value, value }))
}

export const cmsNewRenewalOptions: CmsFilterOption[] = [
  { label: 'New', value: 'New' },
  { label: 'Renewal', value: 'Renewal' }
]

export const cmsExclusivityStatusOptions: CmsFilterOption[] = [
  { label: 'Eksklusif', value: 'Eksklusif' },
  { label: 'Non-eksklusif', value: 'Non-eksklusif' },
  { label: 'Project-based Exclusivity', value: 'Project-based Exclusivity' }
]

export const cmsYesNoOptions: CmsFilterOption[] = [
  { label: 'Yes', value: 'yes' },
  { label: 'No', value: 'no' }
]

export const cmsContractLeadOptions: CmsFilterOption[] = [
  { label: 'Partner', value: 'Partner' },
  { label: 'Bangunindo', value: 'Bangunindo' }
]

export const showBusinessDescription = (partnerType: string) =>
  partnerType !== 'Technology Distributor'

export const showProductDescription = (partnerType: string) =>
  partnerType === 'Technology Distributor'

export const showCoreSolutionCategory = (partnerType: string) =>
  partnerType === 'Technology Partner' || partnerType === 'Implementation Partner'

export const showPartnerLabel = (partnerType: string) =>
  partnerType === 'Technology Partner'

export const showSecondaryContact = (partnerType: string) =>
  partnerType !== 'Technology Distributor'

export const showSecondaryCompanyName = (partnerType: string) =>
  partnerType === 'Technology Partner'

export const showInitiativesSection = (partnerType: string) =>
  partnerType === 'Reseller Partner' || partnerType === 'Implementation Partner'

/**
 * Primary Contact is optional when a Technology Partner is registered
 * with a distributor.
 */
export const isPrimaryContactRequired = (partnerType: string, registerStatus: string) =>
  !(partnerType === 'Technology Partner' && registerStatus === 'Partner With Distributor')

export const getPrimaryContactLabel = (partnerType: string) => {
  if (partnerType === 'Technology Partner') return 'Primary Contact (Principal)'
  if (partnerType === 'Technology Distributor') return 'Primary Contact (Channel Manager)'
  return 'Primary Contact'
}

export const getSecondaryContactLabel = (partnerType: string) =>
  partnerType === 'Technology Partner' ? 'Secondary Contact (Distributor)' : 'Secondary Contact'
