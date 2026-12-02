export type HeaderNotificationType = 'status-update' | 'partner-verification' | 'review'

export type HeaderNotificationTab = 'all' | 'unread' | 'read'

export interface HeaderNotificationMeta {
  referenceId?: string
  fromStatus?: string
  toStatus?: string
  assignedTo?: string
  actionLabel?: string
}

export interface HeaderNotification {
  id: string
  type: HeaderNotificationType
  title: string
  message: string
  createdAt: string
  isRead: boolean
  meta?: HeaderNotificationMeta
}

export type Notification = HeaderNotification
