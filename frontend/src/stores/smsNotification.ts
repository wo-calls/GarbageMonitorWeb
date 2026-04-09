import { defineStore } from 'pinia'
import { ref } from 'vue'

const STORAGE_KEY = 'garbage_sms_notification_v1'

export type SmsRecipient = { id: number; realName: string }

export type SmsHistoryItem = {
  /** 列表行唯一 id */
  id: string
  /** 展示用时间戳（毫秒），与后端 createTime 对齐为 UTC 解析后的本地时刻 */
  time: number
  camera: string
  /** 设备安装位置（与通知接口 cameraLocation 一致） */
  cameraLocation?: string
  content: string
  recipients: SmsRecipient[]
  /** 关联检测记录时存在，用于合并同一批发送的多条通知 */
  detectionRecordId?: number | null
}

export const useSmsNotificationStore = defineStore('smsNotification', () => {
  const smsNotification = ref({
    enabled: true,
    lastSentTime: null as number | null,
    recipients: [] as SmsRecipient[],
    history: [] as SmsHistoryItem[],
  })

  function initFromStorage() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY)
      if (!raw) return
      const d = JSON.parse(raw) as { enabled?: boolean; recipients?: SmsRecipient[] }
      if (typeof d.enabled === 'boolean') {
        smsNotification.value.enabled = d.enabled
      }
      if (Array.isArray(d.recipients)) {
        smsNotification.value.recipients = d.recipients.filter(
          (r) => r && typeof r.id === 'number'
        )
      }
    } catch {
      /* ignore */
    }
  }

  function persistSettings() {
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({
        enabled: smsNotification.value.enabled,
        recipients: smsNotification.value.recipients,
      })
    )
  }

  /** 清空本地会话中的发送记录（不影响通知开关与接收人） */
  function clearHistory() {
    smsNotification.value.history = []
    smsNotification.value.lastSentTime = null
  }

  initFromStorage()

  return { smsNotification, persistSettings, clearHistory }
})
