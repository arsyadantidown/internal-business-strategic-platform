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
    description: 'Record being prepared',
    avatarClass: 'border-slate-200 bg-slate-100 text-slate-600',
    columnClass: 'bg-slate-100/60',
    dotClass: 'bg-slate-400',
    countBadgeClass: 'bg-slate-200/80 text-slate-600',
    statusBadgeClass: 'border-slate-200/70 bg-slate-50 text-slate-600'
  },
  Verification: {
    label: 'Verification',
    icon: 'i-lucide-shield-check',
    iconClass: 'bg-amber-50 text-amber-600',
    description: 'Documents under check',
    avatarClass: 'border-amber-200 bg-amber-50 text-amber-700',
    columnClass: 'bg-amber-50/55',
    dotClass: 'bg-amber-500',
    countBadgeClass: 'bg-amber-100/80 text-amber-700',
    statusBadgeClass: 'border-amber-200/70 bg-amber-50/70 text-amber-700'
  },
  Evaluation: {
    label: 'Evaluation',
    icon: 'i-lucide-clipboard-check',
    iconClass: 'bg-violet-50 text-violet-600',
    description: 'Fit under review',
    avatarClass: 'border-violet-200 bg-violet-50 text-violet-700',
    columnClass: 'bg-violet-50/55',
    dotClass: 'bg-violet-500',
    countBadgeClass: 'bg-violet-100/80 text-violet-700',
    statusBadgeClass: 'border-violet-200/70 bg-violet-50/70 text-violet-700'
  },
  Active: {
    label: 'Active',
    icon: 'i-lucide-circle-check',
    iconClass: 'bg-emerald-50 text-emerald-600',
    description: 'Approved & operating',
    avatarClass: 'border-emerald-200 bg-emerald-50 text-emerald-700',
    columnClass: 'bg-emerald-50/55',
    dotClass: 'bg-emerald-500',
    countBadgeClass: 'bg-emerald-100/80 text-emerald-700',
    statusBadgeClass: 'border-emerald-200/70 bg-emerald-50/70 text-emerald-700'
  },
  Closed: {
    label: 'Closed',
    icon: 'i-lucide-archive',
    iconClass: 'bg-rose-50 text-rose-500',
    description: 'Expired or terminated',
    avatarClass: 'border-rose-200 bg-rose-50 text-rose-600',
    columnClass: 'bg-rose-50/45',
    dotClass: 'bg-rose-400',
    countBadgeClass: 'bg-rose-100/80 text-rose-600',
    statusBadgeClass: 'border-rose-200/70 bg-rose-50/70 text-rose-600'
  }
}
