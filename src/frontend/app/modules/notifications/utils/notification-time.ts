import dayjs from 'dayjs'

export const formatNotificationTime = (value: string): string => {
  const minutes = Math.max(0, Math.floor(dayjs().diff(dayjs(value), 'minute')))

  if (minutes < 1) return 'baru saja'
  if (minutes < 60) return `${minutes} menit lalu`

  const hours = Math.floor(minutes / 60)
  if (hours < 24) return `${hours} jam lalu`

  const days = Math.floor(hours / 24)
  if (days < 7) return `${days} hari lalu`

  return dayjs(value).format('D MMM YYYY')
}
