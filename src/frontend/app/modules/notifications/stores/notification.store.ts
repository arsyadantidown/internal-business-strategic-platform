import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import type { HeaderNotification, HeaderNotificationTab } from '../types/header-notification.types'

const hoursAgo = (hours: number) =>
  new Date(Date.now() - hours * 60 * 60 * 1000).toISOString()

const createNotifications = (): HeaderNotification[] => [
  {
    id: 'NTF-001',
    type: 'status-update',
    title: 'Partnership status updated',
    message: 'LogiChain Systems berpindah dari Under Review ke Active setelah proses verifikasi.',
    createdAt: hoursAgo(2),
    isRead: false,
    meta: {
      referenceId: 'PIN-2026-016',
      fromStatus: 'Under Review',
      toStatus: 'Active'
    }
  },
  {
    id: 'NTF-002',
    type: 'partner-verification',
    title: 'Verifikasi mitra ditugaskan',
    message: 'PT Nusantara Teknologi telah mengirimkan data kemitraan dan menunggu peninjauan dokumen.',
    createdAt: hoursAgo(3),
    isRead: false,
    meta: {
      assignedTo: 'Alya Prameswari',
      actionLabel: 'Tinjau'
    }
  },
  {
    id: 'NTF-003',
    type: 'partner-verification',
    title: 'Verifikasi mitra ditugaskan',
    message: 'IoT Dynamics menunggu peninjauan profil dan dokumen pendukung.',
    createdAt: hoursAgo(6),
    isRead: false,
    meta: {
      assignedTo: 'Budi Santoso',
      actionLabel: 'Tinjau'
    }
  },
  {
    id: 'NTF-004',
    type: 'review',
    title: 'Partnership moved to review',
    message: 'PT Nusantara Teknologi has been moved from Draft to Under Review for capability assessment.',
    createdAt: hoursAgo(19),
    isRead: true,
    meta: {
      fromStatus: 'Draft',
      toStatus: 'Under Review'
    }
  },
  {
    id: 'NTF-005',
    type: 'partner-verification',
    title: 'Verifikasi mitra ditugaskan',
    message: 'GovTech Integrators perlu diverifikasi untuk profil dan dokumen legal.',
    createdAt: hoursAgo(26),
    isRead: true,
    meta: {
      assignedTo: 'Citra Lestari',
      actionLabel: 'Tinjau'
    }
  },
  {
    id: 'NTF-006',
    type: 'review',
    title: 'Contract ends in 30 days',
    message: 'Kontrak kemitraan Schneider Electric akan segera berakhir. Tinjau opsi perpanjangan.',
    createdAt: hoursAgo(48),
    isRead: true,
    meta: {
      referenceId: 'PIN-2026-003'
    }
  },
  {
    id: 'NTF-007',
    type: 'review',
    title: 'Partnership moved to review',
    message: 'SmartFactory Solutions telah dipindah ke Under Review untuk penilaian kapabilitas.',
    createdAt: hoursAgo(96),
    isRead: true,
    meta: {
      fromStatus: 'Draft',
      toStatus: 'Under Review'
    }
  },
  {
    id: 'NTF-008',
    type: 'partner-verification',
    title: 'Verifikasi mitra ditugaskan',
    message: 'Insight Retail menunggu peninjauan dokumen sebelum kemitraan dilanjutkan.',
    createdAt: hoursAgo(120),
    isRead: true,
    meta: {
      assignedTo: 'Dewi Anggraini',
      actionLabel: 'Tinjau'
    }
  },
  {
    id: 'NTF-009',
    type: 'status-update',
    title: 'Partnership status updated',
    message: 'GreenGrid Solutions berpindah dari Under Review ke Active.',
    createdAt: hoursAgo(144),
    isRead: true,
    meta: {
      fromStatus: 'Under Review',
      toStatus: 'Active'
    }
  },
  {
    id: 'NTF-010',
    type: 'review',
    title: 'Contract ends in 30 days',
    message: 'Kontrak Global Cloud Services akan segera berakhir. Koordinasikan perpanjangan.',
    createdAt: hoursAgo(72),
    isRead: true,
    meta: {
      referenceId: 'PIN-2026-005'
    }
  },
  {
    id: 'NTF-011',
    type: 'status-update',
    title: 'Partnership status updated',
    message: 'RenewCo berpindah dari Under Review ke Active setelah dokumen lengkap.',
    createdAt: hoursAgo(192),
    isRead: true,
    meta: {
      fromStatus: 'Under Review',
      toStatus: 'Active'
    }
  },
  {
    id: 'NTF-012',
    type: 'review',
    title: 'Contract ends in 30 days',
    message: 'Kontrak EcoGrid Energy mendekati tanggal berakhir. Siapkan dokumen perpanjangan.',
    createdAt: hoursAgo(168),
    isRead: true,
    meta: {
      referenceId: 'PIN-2026-013'
    }
  }
]

export const useNotificationStore = defineStore('notification', () => {
  const notifications = ref<HeaderNotification[]>(createNotifications())
  const activeTab = ref<HeaderNotificationTab>('all')

  const totalCount = computed(() => notifications.value.length)
  const unreadCount = computed(() => notifications.value.filter(item => !item.isRead).length)
  const readCount = computed(() => notifications.value.filter(item => item.isRead).length)
  const hasUnread = computed(() => unreadCount.value > 0)

  const filteredNotifications = computed(() =>
    notifications.value.filter((item) => {
      if (activeTab.value === 'unread') return !item.isRead
      if (activeTab.value === 'read') return item.isRead
      return true
    })
  )

  const setTab = (tab: HeaderNotificationTab) => {
    activeTab.value = tab
  }

  const markAsRead = (id: string) => {
    notifications.value = notifications.value.map(item =>
      item.id === id && !item.isRead ? { ...item, isRead: true } : item
    )
  }

  const markAllAsRead = () => {
    notifications.value = notifications.value.map(item =>
      item.isRead ? item : { ...item, isRead: true }
    )
  }

  return {
    notifications,
    activeTab,
    totalCount,
    unreadCount,
    readCount,
    hasUnread,
    filteredNotifications,
    setTab,
    markAsRead,
    markAllAsRead
  }
})
