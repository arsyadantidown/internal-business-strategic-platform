import type { CmsWorkflowStage } from '../../types/cms.types'

export interface CmsWorkflowStageStyle {
  label: string
  icon: string
  iconClass: string
  description: string
  avatarClass: string
  columnClass: string
  dotClass: string
  countBadgeClass: string
  statusBadgeClass: string
}

export const stageStyles: Record<CmsWorkflowStage, CmsWorkflowStageStyle> = {
  Draft: {
    label: 'Draft',
    icon: 'i-lucide-file-text',
    iconClass: 'bg-slate-100 text-slate-600',
    description: 'Partner record is being prepared.',
    avatarClass: 'border-slate-200 bg-slate-100 text-slate-600',
    columnClass: 'bg-slate-100/70',
    dotClass: 'bg-slate-400',
    countBadgeClass: 'bg-slate-200 text-slate-600',
    statusBadgeClass: 'border-slate-200/50 bg-slate-50 text-slate-700'
  },
  Verification: {
    label: 'Verification',
    icon: 'i-lucide-shield-check',
    iconClass: 'bg-amber-50 text-amber-600',
    description: 'Documents and partner profile checked.',
    avatarClass: 'border-amber-100 bg-amber-50 text-amber-700',
    columnClass: 'bg-amber-50',
    dotClass: 'bg-amber-500',
    countBadgeClass: 'bg-amber-100 text-amber-700',
    statusBadgeClass: 'border-amber-200/50 bg-amber-50 text-amber-700'
  },
  Evaluation: {
    label: 'Evaluation',
    icon: 'i-lucide-clipboard-check',
    iconClass: 'bg-purple-50 text-purple-600',
    description: 'Capability and fit under review.',
    avatarClass: 'border-purple-100 bg-purple-50 text-purple-700',
    columnClass: 'bg-purple-50',
    dotClass: 'bg-purple-500',
    countBadgeClass: 'bg-purple-100 text-purple-700',
    statusBadgeClass: 'border-purple-200/50 bg-purple-50 text-purple-700'
  },
  Active: {
    label: 'Active',
    icon: 'i-lucide-check',
    iconClass: 'bg-emerald-50 text-emerald-600',
    description: 'Partnership approved & operating.',
    avatarClass: 'border-emerald-100 bg-emerald-50 text-emerald-700',
    columnClass: 'bg-emerald-50',
    dotClass: 'bg-emerald-500',
    countBadgeClass: 'bg-emerald-100 text-emerald-700',
    statusBadgeClass: 'border-emerald-200/50 bg-emerald-50 text-emerald-700'
  },
  Closed: {
    label: 'Closed',
    icon: 'i-lucide-x',
    iconClass: 'bg-rose-50 text-rose-600',
    description: 'Contract expired or terminated.',
    avatarClass: 'border-rose-100 bg-rose-50 text-rose-700',
    columnClass: 'bg-rose-50',
    dotClass: 'bg-rose-500',
    countBadgeClass: 'bg-rose-100 text-rose-700',
    statusBadgeClass: 'border-rose-200/50 bg-rose-50 text-rose-700'
  }
}
