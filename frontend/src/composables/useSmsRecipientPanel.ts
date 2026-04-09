import { ref, computed } from 'vue'
import { storeToRefs } from 'pinia'
import { ElMessage } from 'element-plus'
import { getUserList } from '@/api/user'
import { useSmsNotificationStore } from '@/stores/smsNotification'
import type { UserInfo } from '@/types/user'
import { UserRole } from '@/types/user'

/** 顶栏「通知接收人」弹窗与 Pinia 中的开关/接收人列表联动 */
export function useSmsRecipientPanel() {
  const smsStore = useSmsNotificationStore()
  const { smsNotification } = storeToRefs(smsStore)

  const systemUsers = ref<UserInfo[]>([])
  const userSearchKeyword = ref('')
  const loadingUsers = ref(false)

  const recipientIds = computed({
    get: () => smsNotification.value.recipients.map((r) => r.id),
    set: () => {},
  })

  function formatUserLabel(user: UserInfo) {
    const name = user.realName?.trim() || user.username
    return user.username && user.username !== name ? `${name}（${user.username}）` : name
  }

  const filteredSystemUsers = computed(() => {
    const kw = userSearchKeyword.value.trim().toLowerCase()
    // 只允许选择普通用户
    const baseList = systemUsers.value.filter((u) => u.role === UserRole.USER)
    if (!kw) return baseList
    return baseList.filter((u) => {
      const rn = (u.realName || '').toLowerCase()
      const un = (u.username || '').toLowerCase()
      const idStr = String(u.id)
      const label = formatUserLabel(u).toLowerCase()
      return rn.includes(kw) || un.includes(kw) || idStr.includes(kw) || label.includes(kw)
    })
  })

  const fetchSystemUsers = async () => {
    loadingUsers.value = true
    try {
      const res = await getUserList({
        current: 1,
        size: 100,
        status: 1,
      })
      systemUsers.value = res.records
    } catch {
      ElMessage.error('获取用户列表失败')
    } finally {
      loadingUsers.value = false
    }
  }

  const onRecipientChange = (ids: number[]) => {
    smsNotification.value.recipients = ids
      .map((id) => {
        const existing = smsNotification.value.recipients.find((r) => r.id === id)
        if (existing) return existing
        const user = systemUsers.value.find((u) => u.id === id)
        return user ? { id: user.id, realName: user.realName || user.username } : null
      })
      .filter((r): r is { id: number; realName: string } => r !== null)
  }

  const resetSearch = () => {
    userSearchKeyword.value = ''
  }

  const persistSettings = () => {
    smsStore.persistSettings()
  }

  return {
    smsNotification,
    systemUsers,
    userSearchKeyword,
    loadingUsers,
    recipientIds,
    filteredSystemUsers,
    formatUserLabel,
    fetchSystemUsers,
    onRecipientChange,
    resetSearch,
    persistSettings,
  }
}
