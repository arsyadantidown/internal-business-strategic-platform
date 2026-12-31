export type CmsActivityAction = 'CREATED' | 'UPDATED' | 'DELETED' | 'EXPORTED' | 'IMPORTED'
export type CmsActivityEntityType = 'PROJECT' | 'PARTNERSHIP'

export interface CmsActivityParams {
  page?: number
  page_size?: number
  action?: CmsActivityAction | null
  entity_type?: CmsActivityEntityType | null
}

export interface CmsActivityActor {
  id: string
  name: string
  role_id: string
  role_name: string
}

export interface CmsActivityEntity {
  id: string
  name: string
}

export interface CmsActivityFieldChange {
  old: unknown
  new: unknown
}

export interface CmsActivityItem {
  id: string
  action: CmsActivityAction | string
  actor: CmsActivityActor
  entity_type: CmsActivityEntityType | string
  entity: CmsActivityEntity
  details?: {
    changes?: Record<string, CmsActivityFieldChange>
    [key: string]: unknown
  } | null
  date: string
}

export interface CmsActivityPagination {
  page: number
  page_size: number
  total: number
  total_pages: number
}

export interface CmsActivityResponse {
  success: boolean
  message: string
  data: {
    items: CmsActivityItem[]
    pagination: CmsActivityPagination
  }
  meta?: unknown | null
}
