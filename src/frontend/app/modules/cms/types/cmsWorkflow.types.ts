import type { Partner } from '~/modules/partnership/components/partnership-list/partnership.types'
import type { CmsWorkflowStage } from './cms.types'

export type CmsWorkflowViewMode = 'board' | 'table'

export type CmsMsaStatus = 'Not Started' | 'Pending' | 'Signed & Audited'

export type CmsNdaStatus = 'Pending' | 'Verified'

export interface CmsPartnerProfile {
  name: string
  partnerType: Partner['partnerType']
  industry: string
  location: string
  contractEndDate: string
  hasActiveProject: boolean
  activeCount: number
  keyContactName: string
  contactRole: string
  email: string
  internalSponsor: string
  msaStatus: CmsMsaStatus
  ndaStatus: CmsNdaStatus
  notes: string
  lastUpdated: string
}

export type CmsPartnerProfileInput = Omit<CmsPartnerProfile, 'lastUpdated'>

export interface CmsWorkflowItem extends Partner, CmsPartnerProfile {
  stage: CmsWorkflowStage
  isOverride: boolean
  hasProfileOverride: boolean
}

export interface CmsWorkflowStageMeta {
  stage: CmsWorkflowStage
  label: string
  description: string
  icon: string
  dotClass: string
  chipClass: string
  columnClass: string
}

export interface CmsCollaborationHistoryRow {
  partnerId: string
  partnerName: string
  stage: CmsWorkflowStage
  portfolioId: string
  portfolioTitle: string
  role: string
  focusTag: string
  contentStatus: string
  lastUpdated: string
}
