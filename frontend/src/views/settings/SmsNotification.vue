<template>
  <div class="sms-page">
    <!-- 搜索区（与检测记录页 search-content-standalone 一致） -->
    <div class="search-content search-content-standalone">
      <el-form :model="searchForm" label-position="right" label-width="80px" class="search-form ele-form-label-right">
        <el-row :gutter="8">
          <el-col :xs="24" :sm="24" :md="12" :lg="6">
            <el-form-item label="用户名称">
              <el-input
                v-model="searchForm.userKeyword"
                clearable
                placeholder="请输入"
                class="search-input"
              />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="24" :md="12" :lg="6">
            <el-form-item label="设备名称">
              <el-input
                v-model="searchForm.placeKeyword"
                clearable
                placeholder="请输入"
                class="search-input"
              />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="24" :md="18" :lg="8">
            <el-form-item label="发送时间">
              <el-date-picker
                v-model="searchForm.dateRange"
                type="datetimerange"
                range-separator="至"
                start-placeholder="开始时间"
                end-placeholder="结束时间"
                format="YYYY-MM-DD HH:mm:ss"
                class="search-daterange"
              />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="24" :md="6" :lg="4">
            <el-form-item class="search-buttons" label-width="0">
              <el-button type="primary" class="search-button" @click="handleSmsSearch">
                <el-icon><Search /></el-icon>
                搜索
              </el-button>
              <el-button class="search-button search-button-reset" @click="resetSmsSearch">
                <el-icon><RefreshRight /></el-icon>
                重置
              </el-button>
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
    </div>

    <el-card shadow="never" class="sms-card sms-card--history">
      <div class="ele-toolbar is-plain table-toolbar sms-table-toolbar">
        <div class="toolbar-left">
          <el-button type="primary" class="toolbar-btn" @click="goNewTask">
            <el-icon><Plus /></el-icon>
            新增
          </el-button>
          <el-popconfirm
            width="320"
            title="将删除数据库中由您发出的全部通知记录，接收人站内通知中对应条目也会被删除，且不可恢复。是否继续？"
            confirm-button-text="确定清空"
            confirm-button-type="danger"
            cancel-button-text="取消"
            @confirm="handleClearAllSmsHistory"
          >
            <template #reference>
              <el-button
                type="danger"
                class="toolbar-btn"
                :disabled="smsNotification.history.length === 0"
                :loading="clearingAllHistory"
              >
                <el-icon><Delete /></el-icon>
                清空所有记录
              </el-button>
            </template>
          </el-popconfirm>
        </div>
        <div class="toolbar-right">
          <el-tag
            v-if="smsNotification.history.length"
            size="small"
            type="info"
            effect="plain"
            round
            class="sms-toolbar-count"
          >
            共 {{ filteredHistory.length }} 条
            <template v-if="hasActiveFilters && filteredHistory.length !== smsNotification.history.length">
              / {{ smsNotification.history.length }}
            </template>
          </el-tag>
          <el-button
            link
            class="toolbar-refresh-btn"
            title="刷新数据"
            :loading="historyLoading"
            @click="refreshHistory"
          >
            <el-icon><RefreshRight /></el-icon>
          </el-button>
        </div>
      </div>

      <div class="sms-card__content">
      <div v-if="smsNotification.history.length > 0 && filteredHistory.length > 0" class="sms-history-compact">
        <el-scrollbar max-height="560px">
          <div class="sms-compact-list">
            <div
              v-for="record in filteredHistory"
              :key="recordRowKey(record)"
              class="sms-compact-item"
            >
              <div class="sms-compact-row">
                <div class="sms-compact-left">
                  <el-icon class="sms-compact-icon" :class="getRecordTypeClass(record.content)">
                    <Warning v-if="isOfflineRecord(record.content)" />
                    <VideoCamera v-else />
                  </el-icon>
                  <div class="sms-compact-info">
                    <div class="sms-compact-title-row">
                      <span class="sms-compact-camera">{{ record.camera }}</span>
                      <span v-if="record.cameraLocation" class="sms-compact-location">{{ record.cameraLocation }}</span>
                    </div>
                    <span class="sms-compact-summary">{{ getSmsRecordSummary(record.content) }}</span>
                  </div>
                </div>
                <div class="sms-compact-right">
                  <span class="sms-compact-time">{{ formatCompactTime(record.time) }}</span>
                  <el-tag size="small" round effect="plain" class="sms-compact-recipient-count">
                    {{ record.recipients.length }}人
                  </el-tag>
                  <el-tag
                    v-if="historyDetectionId(record) != null"
                    size="small"
                    round
                    effect="plain"
                    class="sms-compact-status"
                    :type="getCleanupStatusTagType(record)"
                  >
                    {{ getCleanupStatusText(record) }}
                  </el-tag>
                </div>
              </div>
            </div>
          </div>
        </el-scrollbar>
      </div>
      <div v-else-if="smsNotification.history.length === 0" class="sms-empty-history-inline">
        <el-icon><ChatLineRound /></el-icon>
        <span>暂无发送记录</span>
      </div>
      <div v-else class="sms-empty-history-inline sms-empty-filter">
        <el-icon><ChatLineRound /></el-icon>
        <span>无匹配记录，请调整搜索条件</span>
      </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'
import { useSmsNotificationStore } from '@/stores/smsNotification'
import {
  getNotificationHistory,
  clearNotificationSentHistory,
  type NotificationRecord,
} from '@/api/notification'
import { getDetectionRecordById, type DetectionRecord } from '@/api/detection'
import { getUserList } from '@/api/user'
import type { SmsHistoryItem } from '@/stores/smsNotification'
import { ElMessage } from 'element-plus'
import {
  ChatLineRound,
  VideoCamera,
  Warning,
  Search,
  RefreshRight,
  Delete,
  Plus,
} from '@element-plus/icons-vue'

const router = useRouter()
const smsStore = useSmsNotificationStore()
const { smsNotification } = storeToRefs(smsStore)

const historyLoading = ref(false)
const clearingAllHistory = ref(false)
const detectionStatusById = ref<Map<number, DetectionRecord>>(new Map())
const detectionStatusLoading = ref<Set<number>>(new Set())

const searchForm = ref({
  userKeyword: '',
  placeKeyword: '',
  dateRange: null as [Date, Date] | null,
})

const hasActiveFilters = computed(() => {
  const f = searchForm.value
  return !!(
    f.userKeyword.trim() ||
    f.placeKeyword.trim() ||
    (f.dateRange && f.dateRange.length === 2)
  )
})

function recordRowKey(record: SmsHistoryItem) {
  return record.id
}

function historyDetectionId(record: SmsHistoryItem): number | null {
  const v = record.detectionRecordId
  return v != null && Number(v) > 0 ? Number(v) : null
}

/** 用户 id -> 展示名（真实姓名优先） */
const userLabelById = ref<Map<number, string>>(new Map())

async function loadUserLabels() {
  try {
    const res = await getUserList({ current: 1, size: 200, status: 1 })
    const m = new Map<number, string>()
    for (const u of res.records || []) {
      const name = (u.realName && String(u.realName).trim()) || u.username || `用户${u.id}`
      m.set(u.id, name)
    }
    userLabelById.value = m
  } catch {
    /* 非关键 */
  }
}

function recipientDisplayName(r: { id: number; realName: string }): string {
  const fromMap = userLabelById.value.get(r.id)
  if (fromMap) return fromMap
  const rn = (r.realName || '').trim()
  if (rn && !/^用户\d+$/.test(rn)) return rn
  return rn || `用户${r.id}`
}

const filteredHistory = computed(() => {
  const list = smsNotification.value.history
  const userKw = searchForm.value.userKeyword.trim().toLowerCase()
  const placeKw = searchForm.value.placeKeyword.trim().toLowerCase()
  const range = searchForm.value.dateRange

  return list.filter((record) => {
    if (placeKw) {
      const cam = String(record.camera || '').toLowerCase()
      const loc = String(record.cameraLocation || '').toLowerCase()
      if (!cam.includes(placeKw) && !loc.includes(placeKw)) return false
    }
    if (userKw) {
      const inRecipients = record.recipients.some((r) => {
        const name = recipientDisplayName(r).toLowerCase()
        const idStr = String(r.id)
        return name.includes(userKw) || idStr.includes(userKw) || `用户${r.id}`.toLowerCase().includes(userKw)
      })
      const inContent = (record.content || '').toLowerCase().includes(userKw)
      if (!inRecipients && !inContent) return false
    }
    if (range && range.length === 2) {
      const [start, end] = range
      const t = record.time
      const startMs = start instanceof Date ? start.getTime() : new Date(start).getTime()
      const endMs = end instanceof Date ? end.getTime() : new Date(end).getTime()
      if (t < startMs || t > endMs) return false
    }
    return true
  })
})

const formatCompactTime = (timestamp: number): string => {
  const d = new Date(timestamp)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(d.getMonth() + 1)}/${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

function getCleanupStatusTagType(record: SmsHistoryItem): 'success' | 'warning' | 'info' {
  const id = historyDetectionId(record)
  if (id == null) return 'info'
  const detail = detectionStatusById.value.get(id)
  if (!detail) return 'warning'
  return Number(detail.processed) === 1 ? 'success' : 'warning'
}

function getCleanupStatusText(record: SmsHistoryItem): string {
  const id = historyDetectionId(record)
  if (id == null) return '无关联记录'
  const detail = detectionStatusById.value.get(id)
  if (!detail) {
    return detectionStatusLoading.value.has(id) ? '状态加载中' : '未清理'
  }
  return Number(detail.processed) === 1 ? '已清理' : '未清理'
}

async function loadDetectionStatusesForHistory(items: SmsHistoryItem[]) {
  const ids = Array.from(
    new Set(
      items
        .map((it) => historyDetectionId(it))
        .filter((id): id is number => id != null)
    )
  )
  const pending = ids.filter((id) => !detectionStatusById.value.has(id) && !detectionStatusLoading.value.has(id))
  if (!pending.length) return

  pending.forEach((id) => detectionStatusLoading.value.add(id))
  const tasks = pending.map(async (id) => {
    try {
      const detail = await getDetectionRecordById(id)
      if (detail && typeof detail.id === 'number') {
        detectionStatusById.value.set(id, detail)
      }
    } catch {
      // 非关键：请求失败保持“未清理”展示
    } finally {
      detectionStatusLoading.value.delete(id)
    }
  })
  await Promise.allSettled(tasks)
}

function handleSmsSearch() {
  refreshHistory()
}

function resetSmsSearch() {
  searchForm.value = { userKeyword: '', placeKeyword: '', dateRange: null }
}

async function handleClearAllSmsHistory() {
  clearingAllHistory.value = true
  try {
    const data = await clearNotificationSentHistory()
    smsStore.clearHistory()
    const n = typeof data?.deleted === 'number' ? data.deleted : 0
    ElMessage.success(n > 0 ? `已清空所有记录（已删除 ${n} 条服务端记录）` : '已清空所有记录')
  } catch {
    /* 错误提示由 request 拦截器处理 */
  } finally {
    clearingAllHistory.value = false
  }
}

/** 前往实时监控，新建/查看检测与通知相关任务 */
function goNewTask() {
  router.push({ name: 'Monitor' })
}

const getSmsRecordSummary = (content: string): string => {
  const detectionMatch = content.match(/检测内容：(.+?)，请及时/)
  if (detectionMatch) return detectionMatch[1]
  const offlineMatch = content.match(/状态变为(.+?)，请/)
  if (offlineMatch) return `设备${offlineMatch[1]}`
  const warningMatch = content.match(/检测到(.+?)，请/)
  if (warningMatch) return warningMatch[1]
  return content.length > 30 ? content.slice(0, 30) + '...' : content
}

const isOfflineRecord = (content: string): boolean => {
  return content.includes('设备状态警告')
}

const getRecordTypeClass = (content: string): string => {
  return isOfflineRecord(content) ? 'sms-icon--warning' : 'sms-icon--detection'
}

/** 后端 created_time 为 UTC（naive iso），无 Z 时按 UTC 解析，避免列表时间与正文差 8 小时 */
function parseBackendUtcMs(iso: string | undefined | null): number {
  if (!iso) return Date.now()
  const s = String(iso).trim()
  if (!s) return Date.now()
  if (/Z|[+-]\d{2}:?\d{2}$/.test(s)) {
    const t = Date.parse(s)
    return Number.isFinite(t) ? t : Date.now()
  }
  const normalized = s.includes('T') ? s : s.replace(' ', 'T')
  const t = Date.parse(`${normalized}Z`)
  return Number.isFinite(t) ? t : Date.now()
}

function simpleContentHash(content: string): string {
  let h = 0
  for (let i = 0; i < content.length; i++) {
    h = (h * 31 + content.charCodeAt(i)) | 0
  }
  return String(h)
}

function pushRecipientUnique(
  list: { id: number; realName: string }[],
  userId: number,
  label: string
) {
  if (!userId || list.some((x) => x.id === userId)) return
  list.push({ id: userId, realName: label })
}

function batchKeyToRowId(key: string): string {
  return `sms-${key.replace(/[^a-zA-Z0-9]+/g, '_')}`
}

/** 将接口返回的多行（每接收人一行）合并为「一次发送」一条 */
function groupNotificationRecords(
  records: NotificationRecord[],
  labels: Map<number, string>
): SmsHistoryItem[] {
  const map = new Map<string, SmsHistoryItem>()
  for (const r of records) {
    const t = parseBackendUtcMs(r.createTime)
    const dr = r.detectionRecordId != null && r.detectionRecordId !== undefined ? Number(r.detectionRecordId) : NaN
    const rid = Number.isFinite(dr) && dr > 0 ? dr : null
    const key =
      rid != null
        ? `rid:${rid}`
        : `b:${r.cameraName || ''}|${Math.floor(t / 1000)}|${simpleContentHash(r.summary || '')}`

    const label =
      r.userId && labels.has(r.userId) ? labels.get(r.userId)! : r.userId ? `用户${r.userId}` : ''

    let item = map.get(key)
    const loc = (r.cameraLocation || '').trim()
    if (!item) {
      item = {
        id: batchKeyToRowId(key),
        time: t,
        camera: r.cameraName || '',
        content: r.summary || '',
        recipients: [],
        detectionRecordId: rid,
        ...(loc ? { cameraLocation: loc } : {}),
      }
      map.set(key, item)
    } else if (loc && !(item.cameraLocation || '').trim()) {
      item.cameraLocation = loc
    }
    pushRecipientUnique(item.recipients, r.userId, label)
  }
  return Array.from(map.values())
}

/** 为缺 id 或重复的项补齐唯一 id（兼容旧数据） */
function assignUniqueIds(items: SmsHistoryItem[]): SmsHistoryItem[] {
  const seen = new Set<string>()
  return items.map((it) => {
    let id = it.id
    if (!id) {
      const dr = historyDetectionId(it)
      const base =
        dr != null
          ? `rid_${dr}`
          : `b_${simpleContentHash(it.content)}_${Math.floor(it.time / 1000)}`
      id = `mig_${base}`
    }
    let uid = id
    let n = 0
    while (seen.has(uid)) {
      uid = `${id}__${++n}`
    }
    seen.add(uid)
    return { ...it, id: uid }
  })
}

function isSameSmsBatch(a: SmsHistoryItem, b: SmsHistoryItem): boolean {
  const ra = historyDetectionId(a)
  const rb = historyDetectionId(b)
  if (ra != null && rb != null && ra === rb) return true
  return a.camera === b.camera && a.content === b.content
}

/** 以本次接口分组为准，去掉与之一致的本地乐观记录，避免重复条数 */
function mergeSmsHistoryFromApi(prev: SmsHistoryItem[], apiGrouped: SmsHistoryItem[]): SmsHistoryItem[] {
  const rest = prev.filter((p) => !apiGrouped.some((a) => isSameSmsBatch(a, p)))
  return [...apiGrouped, ...rest].sort((a, b) => b.time - a.time)
}

const fetchNotificationHistory = async () => {
  historyLoading.value = true
  try {
    await loadUserLabels()
    const res = await getNotificationHistory({ current: 1, size: 100 })
    const records = res.records || []
    const grouped = groupNotificationRecords(records, userLabelById.value)
    smsNotification.value.history = assignUniqueIds(
      mergeSmsHistoryFromApi(smsNotification.value.history, grouped)
    ).slice(0, 30)
    await loadDetectionStatusesForHistory(smsNotification.value.history)
    if (!smsNotification.value.lastSentTime && smsNotification.value.history.length > 0) {
      smsNotification.value.lastSentTime = smsNotification.value.history[0].time
    }
  } catch {
    /* non-critical */
  } finally {
    historyLoading.value = false
  }
}

function refreshHistory() {
  fetchNotificationHistory()
}

onMounted(() => {
  fetchNotificationHistory()
})
</script>

<style scoped lang="scss">
.sms-page {
  max-width: 100%;
  margin: 0 auto;
  padding: 0;
}

// 搜索区（与检测记录页 RecordManagement 一致）
.sms-page .search-content.search-content-standalone {
  border-radius: 8px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  background-color: #fff;
  margin-bottom: 16px;
  overflow: hidden;
  transition: all 0.3s;
  border: 1px solid #e4e7ed;
  padding: 16px 20px;

  &:hover {
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  }

  .search-form {
    :deep(.el-form-item) {
      margin-bottom: 0;
    }
    :deep(.el-row) {
      row-gap: 12px;
    }
  }
  .search-input,
  .search-daterange {
    width: 100%;
  }
  .search-buttons :deep(.el-form-item__content) {
    display: flex;
    gap: 8px;
    flex-wrap: nowrap;
    justify-content: flex-start;
    padding-left: 15px;
    padding-right: 15px;
  }
  .search-button {
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }
  .search-button-reset {
    width: 75px;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.12);
    transition:
      transform 0.2s ease,
      box-shadow 0.2s ease,
      background-color 0.2s ease,
      border-color 0.2s ease,
      color 0.2s ease;
    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
      background-color: #fff !important;
      border-color: #dcdfe6 !important;
      color: #606266 !important;
    }
    &:active {
      transform: translateY(0);
      box-shadow: 0 1px 4px rgba(0, 0, 0, 0.12);
    }
  }
  :deep(.el-form-item__label) {
    padding-right: 8px;
    font-size: 14px;
    color: #606266;
  }
}

@media (max-width: 992px) {
  .sms-page .search-content.search-content-standalone {
    .search-form {
      :deep(.el-form-item) {
        width: 100%;
      }
      :deep(.search-daterange) {
        width: 100%;
      }
      .search-buttons :deep(.el-form-item__content) {
        width: 100%;
        justify-content: space-between;
      }
    }
  }
}

.sms-card {
  border-radius: 12px;
  border: 1px solid var(--el-border-color-lighter);

  :deep(.el-card__body) {
    padding: 0;
  }
}

.sms-table-toolbar {
  border-bottom: 1px solid var(--el-border-color-extra-light);
}

.sms-card .ele-toolbar.table-toolbar {
  box-shadow: none !important;
}

.sms-card .ele-toolbar.is-plain.table-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 24px 12px 20px;
  background: #fff;
  border-radius: 12px 12px 0 0;
  flex-wrap: wrap;
  gap: 10px;

  .toolbar-left {
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
  }
  .toolbar-btn {
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }
  .toolbar-right {
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
    margin-left: auto;
  }
  .toolbar-refresh-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 6px;
    min-width: auto;
    width: auto;
    color: #000 !important;
    border: none !important;
    background: transparent !important;
    box-shadow: none !important;
    transition: transform 0.2s ease, color 0.2s ease;
    &:hover {
      color: #00b894 !important;
      background: transparent !important;
      border: none !important;
      box-shadow: none !important;
      transform: translateY(-2px);
    }
    &:active {
      transform: translateY(0);
    }
    &:focus {
      color: #000 !important;
      background: transparent !important;
      border: none !important;
      box-shadow: none !important;
    }
    :deep(.el-icon) {
      font-size: 18px;
    }
  }
}

.sms-toolbar-count {
  flex-shrink: 0;
}

.sms-card__content {
  padding: 18px;
}

.sms-history-compact {
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 10px;
  overflow: hidden;
}

.sms-compact-list {
  display: flex;
  flex-direction: column;
}

.sms-compact-item {
  border-bottom: 1px solid var(--el-border-color-extra-light);
  transition: background-color 0.2s;

  &:last-child {
    border-bottom: none;
  }
  &:hover {
    background-color: var(--el-fill-color-lighter);
  }
}

.sms-compact-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px;
  gap: 12px;
}

.sms-compact-left {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
  min-width: 0;
}

.sms-compact-icon {
  font-size: 16px;
  flex-shrink: 0;
  width: 28px;
  height: 28px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.sms-icon--detection {
  color: var(--el-color-primary);
  background-color: var(--el-color-primary-light-9);
}

.sms-icon--warning {
  color: var(--el-color-warning);
  background-color: var(--el-color-warning-light-9);
}

.sms-compact-info {
  display: flex;
  flex-direction: column;
  min-width: 0;
  gap: 2px;
}

.sms-compact-title-row {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.sms-compact-camera {
  font-size: 13px;
  font-weight: 600;
  color: var(--el-text-color-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sms-compact-location {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  flex-shrink: 0;
  max-width: 42%;
}

.sms-compact-summary {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sms-compact-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.sms-compact-status {
  font-size: 11px;
}

.sms-compact-time {
  font-size: 11px;
  color: var(--el-text-color-placeholder);
  white-space: nowrap;
}

.sms-compact-recipient-count {
  font-size: 11px;
}

.sms-empty-history-inline {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 40px 0;
  justify-content: center;
  color: var(--el-text-color-placeholder);
  font-size: 14px;

  .el-icon {
    font-size: 22px;
  }
}

.sms-empty-filter {
  color: var(--el-text-color-secondary);
}
</style>
