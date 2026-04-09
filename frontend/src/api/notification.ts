import { request } from './request'

export interface SendNotificationParams {
  recipientIds: number[]
  type: 'detection' | 'offline'
  /** 检测类型 */
  summary?: string
  cameraName?: string
  cameraLocation?: string
  /** 关联的检测记录 ID（写入后端 detection_record_id） */
  recordId?: number
  detectionRecordId?: number
}

export interface NotificationRecord {
  id: number
  userId: number
  type: string
  /** 检测类型 */
  summary: string
  cameraName: string
  cameraLocation: string
  /** 关联检测记录 ID */
  detectionRecordId: number | null
  /** 清扫任务是否完成 0/1（原 record_id 字段语义） */
  recordId: number
  isRead: number
  senderId: number
  createTime: string
}

export function sendNotification(data: SendNotificationParams) {
  return request.post<{ count: number }>('/notification/send', data)
}

export function getNotificationHistory(params: { current: number; size: number }) {
  return request.get<{
    records: NotificationRecord[]
    total: number
    size: number
    current: number
    pages: number
  }>('/notification/history', { params })
}

/** 清空当前用户在服务端的发送记录（与短信通知页「清空所有记录」一致） */
export function clearNotificationSentHistory() {
  return request.delete<{ deleted: number }>('/notification/history/clear')
}
