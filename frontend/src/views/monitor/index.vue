<template>
  <div class="monitor">
    <!-- 上方面板（与检测记录页 search-content 一致的独立卡片） -->
    <div class="search-content search-content-standalone monitor-toolbar-panel">
      <div class="panel-inner">
        <el-form label-position="right" label-width="80px" class="search-form ele-form-label-right monitor-search-form">
          <el-row :gutter="8">
            <el-col :xs="24" :sm="24" :md="12" :lg="6">
              <el-form-item label="设备名称">
                <el-select
                  v-model="cameraSelectId"
                  placeholder="请选择"
                  clearable
                  filterable
                  class="search-select camera-select"
                  @change="onCameraSelectChange"
                >
                  <el-option
                    v-for="cam in filteredCamerasForAdd"
                    :key="cam.id"
                    :label="cam.name"
                    :value="cam.id"
                    :disabled="(cam.status !== 1 && !cam.isSimulated)"
                  >
                    <span>{{ cam.name }}</span>
                  </el-option>
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="24" :md="12" :lg="5">
              <el-form-item label="检测间隔">
                <el-select v-model="detectionInterval" placeholder="请选择" class="search-select filter-select interval-select" @change="onStreamParamChange">
                  <el-option label="1秒" :value="1" />
                  <el-option label="3秒" :value="3" />
                  <el-option label="5秒" :value="5" />
                  <el-option label="10秒" :value="10" />
                  <el-option label="30秒" :value="30" />
                  <el-option label="1分钟" :value="60" />
                  <el-option label="5分钟" :value="300" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="24" :md="12" :lg="5">
              <el-form-item label="上传间隔">
                <el-select v-model="uploadInterval" placeholder="请选择" class="search-select filter-select interval-select" @change="onStreamParamChange">
                  <el-option label="1秒" :value="1" />
                  <el-option label="3秒" :value="3" />
                  <el-option label="5秒" :value="5" />
                  <el-option label="10秒" :value="10" />
                  <el-option label="30秒" :value="30" />
                  <el-option label="1分钟" :value="60" />
                  <el-option label="5分钟" :value="300" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="24" :md="6" :lg="4">
              <el-form-item class="search-buttons" label-width="0">
                <el-tooltip content="切换单/多画面" placement="top" effect="dark">
                  <el-button
                    type="primary"
                    size="default"
                    plain
                    @click="toggleDisplayMode"
                  >
                    <el-icon><Grid /></el-icon>
                    {{ isMultiMode ? '多画面' : '单画面' }}
                  </el-button>
                </el-tooltip>
                <el-tooltip content="清空所有显示" placement="top" effect="dark">
                  <el-button
                    type="danger"
                    size="default"
                    plain
                    @click="clearAllCameras"
                    :disabled="displayCameras.length === 0"
                  >
                    <el-icon><Delete /></el-icon>
                    清空
                  </el-button>
                </el-tooltip>
                <el-button @click="refreshCameras" class="search-button search-button-reset">
                  <el-icon><RefreshRight /></el-icon>
                  刷新
                </el-button>
              </el-form-item>
            </el-col>
          </el-row>
        </el-form>
      </div>
    </div>

    <div class="monitor-container">
      <!-- 左侧：摄像头视频区域 -->
      <div class="video-panel">
        <!-- 单/多宫格布局 -->
        <div class="video-grid" :class="gridClass" :style="{ overflow: showScrollbar ? 'auto' : 'hidden' }">
          <template v-if="displayCameras.length > 0">
            <div
              v-for="camera in displayCameras"
              :key="camera.id"
              class="video-item"
              :class="{ active: activeCamera?.id === camera.id }"
              @click="activeCamera = camera; fetchRecentDetections(camera.id)"
            >
              <div class="video-wrapper">
                <div class="video-controls">
                  <el-tooltip content="移除此摄像头" placement="top" effect="dark">
                    <el-button
                      class="remove-camera-btn"
                      type="danger"
                      size="small"
                      circle
                      @click.stop="removeCamera(camera)"
                    >
                      <el-icon><Close /></el-icon>
                    </el-button>
                  </el-tooltip>
                </div>
                <VideoPlayer
                  :camera="camera"
                  :is-active="isActiveCamera(camera.id) && wsClient.isConnected()"
                  :server-draw-enabled="serverDrawEnabled"
                  @click="handleCameraClick"
                  @detection-result="onLiveDetectionResult"
                  @record-saved="onRecordSaved"
                />
              </div>
            </div>
          </template>
          <template v-else>
            <div class="empty-state">
              <el-empty 
                description="请从上方下拉选择要查看的摄像头"
                :image-size="200"
              >
                <template #image>
                  <el-icon :size="60" style="margin-bottom: 15px;"><Monitor /></el-icon>
                </template>
              </el-empty>
            </div>
          </template>
        </div>
      </div>
      
      <!-- 右侧面板 -->
      <div class="right-panel">
        <!-- 右侧上方：检测记录 -->
        <div class="detection-panel">
          <div class="panel-header">
            <h3>检测记录</h3>
            <span v-if="activeCamera" class="camera-name-tip">- {{ activeCamera.name }}</span>
          </div>

          <template v-if="activeCamera">
            <div class="detection-text-list" v-loading="loadingRecentDetections">
              <!-- 保存检测记录状态提示（最多显示3条） -->
              <div
                v-for="status in recordSaveStatusList.filter(s => s.cameraId === activeCamera?.id)"
                :key="status.recordId"
                class="detection-text-item detection-text-item--saved"
              >
                <span class="detection-time">{{ status.time }}</span>
                <span class="detection-desc">
                  <el-tag type="success" size="small">已保存记录</el-tag>
                  <span class="record-id">#{{ status.recordId }}</span>
                </span>
              </div>
              <!-- 实时检测结果列表（随视频检测逐条追加） -->
              <div
                v-for="(item, index) in liveDetectionList.filter(i => i.cameraId === activeCamera?.id)"
                :key="item.id"
                :class="['detection-text-item', index === 0 ? 'detection-text-item--live' : '']"
              >
                <span class="detection-time">{{ item.time }}</span>
                <span class="detection-desc">{{ getLiveDetectionText(item.result) }}</span>
              </div>
              <!-- 近期检测记录（接口历史） -->
              <template v-if="recentDetections.length > 0">
                <div
                  v-for="detection in recentDetections"
                  :key="detection.id"
                  class="detection-text-item"
                >
                  <span class="detection-time">{{ formatTime(detection.detectionTime) }}</span>
                  <span class="detection-desc">{{ getDetectionText(detection) }}</span>
                </div>
              </template>
              <template v-else-if="liveDetectionList.filter(i => i.cameraId === activeCamera?.id).length === 0 && recordSaveStatusList.filter(s => s.cameraId === activeCamera?.id).length === 0">
                <div class="empty-state">
                  <el-empty
                    description="暂无检测记录"
                    :image-size="80"
                  >
                    <template #image>
                      <el-icon :size="32" style="margin-bottom: 8px;"><Document /></el-icon>
                    </template>
                  </el-empty>
                </div>
              </template>
            </div>
          </template>
          <template v-else>
            <div class="empty-state">
              <el-empty
                description="请先选择一个摄像头"
                :image-size="80"
              >
                <template #image>
                  <el-icon :size="32" style="margin-bottom: 8px;"><Select /></el-icon>
                </template>
              </el-empty>
            </div>
          </template>
        </div>
      </div>
    </div>

    <!-- 摄像头详情抽屉 -->
    <el-drawer
      v-model="drawerVisible"
      title="摄像头详情"
      size="400px"
      :show-close="true"
      :with-header="true"
    >
      <template v-if="activeCamera">
        <div class="camera-info">
          <div class="info-item">
            <span class="label">设备名称：</span>
            <span class="value">{{ activeCamera.name }}</span>
          </div>
          <div class="info-item">
            <span class="label">安装位置：</span>
            <span class="value">{{ activeCamera.location }}</span>
          </div>
          <div class="info-item">
            <span class="label">RTSP地址：</span>
            <span class="value">{{ activeCamera.isSimulated ? (activeCamera.simulatedVideoPath ? `模拟视频：${activeCamera.simulatedVideoPath}` : '模拟视频源（默认）') : (activeCamera.rtspUrl || '-') }}</span>
          </div>
          <div class="info-item">
            <span class="label">设备状态：</span>
            <el-tag :type="getStatusTagType(activeCamera.status)">
              {{ formatDeviceStatus(activeCamera.status) }}
            </el-tag>
          </div>
        </div>

        <!-- 检测结果 -->
        <div class="detection-results" v-if="activeDetection">
          <h3>最新检测结果</h3>
          
          <template v-if="activeDetection.detections && activeDetection.detections.length > 0">
            <div class="detected-objects">
              <h4>检测到的垃圾</h4>
              <el-table :data="activeDetection.detections" stripe style="width: 100%">
                <el-table-column prop="class" label="垃圾类别" min-width="200">
                  <template #default="scope">
                    <span class="class-label" :style="{ backgroundColor: getClassColor(scope.row.class), color: '#fff', padding: '2px 6px', borderRadius: '4px' }">
                      {{ scope.row.class_zh || scope.row.class }}
                    </span>
                  </template>
                </el-table-column>
                <el-table-column prop="category_zh" label="垃圾大类" min-width="120">
                  <template #default="scope">
                    {{ getDisplayCategory(scope.row) }}
                  </template>
                </el-table-column>
                <el-table-column prop="confidence" label="置信度" min-width="150">
                  <template #default="scope">
                    {{ (scope.row.confidence * 100).toFixed(2) }}%
                  </template>
                </el-table-column>
              </el-table>
            </div>
            
            <!-- 跟踪对象 -->
            <div class="tracked-objects" v-if="activeDetection.trackedObjects && activeDetection.trackedObjects.length > 0">
              <h4>跟踪中的垃圾</h4>
              <el-table :data="activeDetection.trackedObjects" stripe style="width: 100%">
                <el-table-column prop="trackId" label="跟踪ID" width="80" />
                <el-table-column prop="class" label="垃圾类别" width="120">
                  <template #default="scope">
                    <span class="class-label" :style="{ backgroundColor: getClassColor(scope.row.class), color: '#fff', padding: '2px 6px', borderRadius: '4px' }">
                      {{ scope.row.class_zh || scope.row.class }}
                    </span>
                  </template>
                </el-table-column>
                <el-table-column prop="category_zh" label="垃圾大类" width="100">
                  <template #default="scope">
                    {{ getDisplayCategory(scope.row) }}
                  </template>
                </el-table-column>
                <el-table-column prop="confidence" label="置信度" width="100">
                  <template #default="scope">
                    {{ (scope.row.confidence * 100).toFixed(2) }}%
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </template>
          
          <div v-else class="no-detection">
            <el-empty description="当前画面未检测到垃圾" :image-size="100" />
          </div>
        </div>
      </template>
    </el-drawer>

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { storeToRefs } from 'pinia'
import { useSmsNotificationStore } from '@/stores/smsNotification'
import { ElMessage } from 'element-plus'
import type { Camera } from '@/types/camera'
import { getCameraList } from '@/api/camera'
import wsClient from '@/utils/websocket'
import type { WebSocketMessage } from '@/utils/websocket'
import VideoPlayer from '@/components/VideoPlayer/index.vue'
import { pageDetectionRecords, type DetectionRecord, type DetectionRecordQueryParams } from '@/api/detection'
import { sendNotification } from '@/api/notification'
import { getDisplayCategory } from '@/utils/garbageCategory'
import { formatDeviceStatus } from '@/utils/format'
import { 
  Monitor, RefreshRight, VideoCameraFilled, Select, Document,
  PictureFilled, Warning, Picture as PictureIcon, Close, Delete, Message,
  VideoCamera, InfoFilled, LocationFilled, Grid
} from '@element-plus/icons-vue'

// 短信通知配置（与「短信通知」独立页面共用 Pinia）
const { smsNotification } = storeToRefs(useSmsNotificationStore())

// 单/多画面模式切换
const isMultiMode = ref(false)
const MAX_DISPLAY_CAMERAS_SINGLE = 1
const MAX_DISPLAY_CAMERAS_MULTI = 4
const MAX_DISPLAY_CAMERAS = computed(() => isMultiMode.value ? MAX_DISPLAY_CAMERAS_MULTI : MAX_DISPLAY_CAMERAS_SINGLE)
// 摄像头列表
const cameras = ref<Camera[]>([])
// 当前显示的摄像头列表
const displayCameras = ref<Camera[]>([])
// 头部「添加摄像头」下拉选中的 id（选择后即加入画面并清空）
const cameraSelectId = ref<number | null>(null)
// 检测间隔（秒），默认5秒
const detectionInterval = ref<number>(5)
// 上传间隔（秒），默认5秒
const uploadInterval = ref<number>(5)

// 摄像头列表（用于添加摄像头下拉）
const filteredCamerasForAdd = computed(() => {
  return cameras.value
})

// 当前选中的摄像头
const activeCamera = ref<Camera>()
// 当前活跃的检测结果
const activeDetection = ref<any>(null)
// 抽屉可见性
const drawerVisible = ref(false)
// 加载状态
const loading = ref(false)
// 服务器端绘制检测框状态
const serverDrawEnabled = ref(false)

// 近期检测记录
const recentDetections = ref<DetectionRecord[]>([])
const loadingRecentDetections = ref(false)
// 当前选中摄像头的实时检测结果列表（随视频检测追加，最新在顶部）
const liveDetectionList = ref<{ id: string; cameraId: number; result: { has_garbage?: boolean; detections?: any[]; timestamp?: string }; time: string }[]>([])
const LIVE_DETECTION_LIST_MAX = 50
// 每个摄像头上次添加实时检测记录的时间戳，用于按检测间隔节流
const lastLiveDetectionTimeMap = ref<Record<number, number>>({})
// 保存检测记录的状态列表（用于右侧面板显示，最多保留3条）
const recordSaveStatusList = ref<{ cameraId: number; saved: boolean; recordId: number; time: string }[]>([])
const RECORD_SAVE_STATUS_MAX = 3
// 每个摄像头上次显示"已保存记录"的时间戳，用于按上传间隔节流
const lastRecordSaveTimeMap = ref<Record<number, number>>({})
// 是否正在批量检测状态（用于避免检测状态下每个摄像头弹窗）
const isCheckingAllStatus = ref(false)

// 网络状态
const networkState = ref({
  wsConnected: false,
  checkingConnection: false
})

// 防止弹窗重复显示
const messageDebounce = ref({
  lastMessageTime: 0,
  messageDebounceInterval: 3000 // 同类消息在3秒内不重复显示
})

// 格式化处理时间
const formatProcessTime = (time?: number): string => {
  if (!time) return '未知'
  return `${time.toFixed(3)}秒`
}

// 格式化置信度等级
const formatConfidenceLevel = (level: number): string => {
  const levels = ['忽略', '很低', '低', '中', '高', '特别高']
  return levels[level] || '未知'
}

// 格式化置信度等级（垃圾分类场景）
const formatGarbageConfidenceLevel = (level: number): string => {
  const levels = ['忽略', '置信度很低', '置信度低', '置信度中等', '置信度高', '置信度很高']
  return levels[level] || '未知'
}

// 获取置信度等级类型
const getConfidenceLevelType = (level: number): 'success' | 'warning' | 'info' | 'danger' | 'primary' => {
  const types = ['info', 'info', 'success', 'warning', 'danger', 'danger']
  return types[level] as 'success' | 'warning' | 'info' | 'danger' | 'primary'
}

// 获取摄像头列表
const fetchCameras = async () => {
  if (loading.value) return // 防止重复调用
  
  try {
    loading.value = true
    const res = await getCameraList({
      current: 1,
      size: 100, // 获取更多摄像头
    })
    cameras.value = res.records
    // 初始化显示的摄像头
    updateDisplayCameras()
  } catch (error) {
    console.error('获取摄像头列表失败:', error)
    return // 如果获取列表失败，直接返回
  } finally {
    loading.value = false
  }
}

// 更新显示的摄像头列表
const updateDisplayCameras = () => {
  // 用列表中的最新数据更新 displayCameras（含 simulatedVideoPath），并过滤离线
  const oldDisplayCameras = displayCameras.value.slice()
  displayCameras.value = displayCameras.value
    .map((dc) => cameras.value.find((c) => c.id === dc.id))
    .filter((c): c is Camera => !!c && (c.status === 1 || !!c.isSimulated))
    .slice(0, MAX_DISPLAY_CAMERAS.value)

  // 检查是否有摄像头被移除，确保停止其视频流
  oldDisplayCameras.forEach(camera => {
    if (!displayCameras.value.some(c => c.id === camera.id)) {
      wsClient.send({
        type: 'stop_stream',
        data: {
          cameraId: camera.id
        }
      })
    }
  })
}

// 检查摄像头是否在显示列表中（即是否激活）
const isActiveCamera = (cameraId: number) => {
  return displayCameras.value.some(camera => camera.id === cameraId)
}

// 检查所有摄像头状态
const checkAllCamerasStatus = async () => {
  if (loading.value) return // 如果正在加载中，直接返回
  
  loading.value = true
  isCheckingAllStatus.value = true
  try {
    // 清除所有非故障摄像头的状态
    cameras.value.forEach(camera => {
      if (camera.status !== 2) {
        camera.status = 0
      }
    })
    
    // 串行检查每个摄像头的状态，跳过故障状态的设备
    for (const camera of cameras.value) {
      // 跳过故障状态的设备
      if (camera.status === 2) {
        continue
      }
      
      // 发送检测请求
      wsClient.send({
        type: 'check_camera',
        data: {
          cameraId: camera.id,
          rtspUrl: camera.rtspUrl
        }
      })
      
      // 等待检测完成
      await new Promise<void>((resolve) => {
        // 创建一个超时检测
        const timeoutId = setTimeout(() => {
          resolve()
        }, 3000) // 给每个摄像头3秒的检测时间
        
        // 创建一个一次性的消息处理器
        const handler = (message: WebSocketMessage) => {
          if (message.type === 'camera_status' && message.data.cameraId === camera.id) {
            clearTimeout(timeoutId) // 清除超时定时器
            wsClient.removeMessageHandler(handler) // 移除这个临时处理器
            resolve()
          }
        }
        
        wsClient.addMessageHandler(handler)
      })
      
      // 检测完成后等待一小段时间再检测下一个，避免并发
      await new Promise(resolve => setTimeout(resolve, 500))
    }
    ElMessage.success('状态检测完成')
  } catch (error) {
    console.error('检查摄像头状态失败:', error)
    ElMessage.error('状态检测失败')
  } finally {
    loading.value = false
    isCheckingAllStatus.value = false
  }
}

// 处理摄像头点击
const handleCameraClick = (camera: Camera) => {
  activeCamera.value = camera
  liveDetectionList.value = []
  lastLiveDetectionTimeMap.value = {}
  lastRecordSaveTimeMap.value = {}
  drawerVisible.value = true
}

// 处理WebSocket消息
const handleWebSocketMessage = (message: WebSocketMessage) => {
  const { type, data } = message

  switch (type) {
    case 'detection_result':
      // 更新通用检测结果
      const cameraId = data.cameraId
      const targetCamera = cameras.value.find(c => c.id === cameraId)
      
      if (targetCamera) {
        // 如果检测的是当前选中的摄像头，更新活跃检测结果
        if (activeCamera.value && activeCamera.value.id === cameraId) {
          activeDetection.value = data
        }
        
        // 更新服务器端绘制检测框状态
        if (data.serverDrawEnabled !== undefined) {
          serverDrawEnabled.value = data.serverDrawEnabled
        }
        
        // 检测到垃圾且需要保存记录时发送短信通知
        console.log('检测结果:', {
          has_garbage: data.has_garbage,
          should_save: data.should_save,
          detections_length: data.detections?.length,
          sms_enabled: smsNotification.value.enabled
        })
        
        if (data.has_garbage && data.should_save && (data.detections?.length ?? 0) > 0 && smsNotification.value.enabled) {
          const detectionDescription = (data.detections ?? [])
            .map((detection: any) => detection.class_zh || detection.class)
            .filter((type: string, index: number, arr: string[]) => arr.indexOf(type) === index)
            .join(', ')
          // 缓存检测描述，等 VideoPlayer 保存记录后带 recordId 一起发通知
          pendingNotification.value = {
            cameraId: cameraId,
            analysis: `检测到新的垃圾投放: ${detectionDescription}`,
          }
        }
      }
      break;

    case 'camera_status':
      // 更新摄像头状态
      const targetStatusCamera = cameras.value.find(c => c.id === data.cameraId)
      if (targetStatusCamera) {
        const oldStatus = targetStatusCamera.status
        targetStatusCamera.status = data.status || 0
        
        // 只在状态真正发生变化时才显示消息（批量检测状态下不逐个弹窗）
        if (oldStatus !== targetStatusCamera.status) {
          const statusText = formatDeviceStatus(targetStatusCamera.status)
          const messageType = targetStatusCamera.status === 1 ? 'success' : targetStatusCamera.status === 2 ? 'warning' : 'error'
          
          // 如果摄像头离线或故障，从显示列表中移除
          if (targetStatusCamera.status === 0 || targetStatusCamera.status === 2) {
            targetStatusCamera.streaming = false
            displayCameras.value = displayCameras.value.filter(c => c.id !== data.cameraId)
            // 停止该摄像头的流
            wsClient.send({
              type: 'stop_stream',
              data: {
                cameraId: data.cameraId
              }
            })
            
            // 如果摄像头从在线变为离线或故障，发送短信通知
            if (oldStatus === 1 && smsNotification.value.enabled) {
              sendOfflineAlert(targetStatusCamera)
            }
          }
          
          if (!isCheckingAllStatus.value) {
            ElMessage({
              type: messageType,
              message: '摄像头 ' + targetStatusCamera.name + ' ' + statusText
            })
          }
        }
      }
      break;

    case 'stream_stopped':
      // 找到对应的摄像头
      const stoppedCamera = cameras.value.find(c => c.id === data.cameraId)
      if (stoppedCamera) {
        stoppedCamera.streaming = false
      }
      break;
  }
}

// 显示消息弹窗（防重复）
const showMessageWithDebounce = (message: string, type: 'success' | 'warning' | 'info' | 'error') => {
  const now = Date.now()
  // 如果距离上次显示消息的时间小于防抖间隔，则不显示
  if (now - messageDebounce.value.lastMessageTime < messageDebounce.value.messageDebounceInterval) {
    return
  }
  
  // 更新最后一次显示消息的时间
  messageDebounce.value.lastMessageTime = now
  
  // 显示消息
  ElMessage({
    type,
    message,
    duration: 3000
  })
}

// 缓存待发送的通知，等待 recordId
const pendingNotification = ref<{ cameraId: number; analysis: string } | null>(null)

// VideoPlayer 保存检测记录后回调，携带 recordId
const onRecordSaved = (payload: { cameraId: number; recordId: number }) => {
  // 按上传间隔节流：距离上次显示"已保存记录"不足上传间隔则跳过显示
  const now = Date.now()
  const lastTime = lastRecordSaveTimeMap.value[payload.cameraId] ?? 0
  const intervalMs = uploadInterval.value * 1000
  if (now - lastTime < intervalMs) return
  lastRecordSaveTimeMap.value[payload.cameraId] = now

  // 更新保存状态到右侧面板显示（最多保留3条）
  const date = new Date()
  const timeStr = `${date.getFullYear()}/${String(date.getMonth() + 1).padStart(2, '0')}/${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}:${String(date.getSeconds()).padStart(2, '0')}`
  recordSaveStatusList.value.unshift({
    cameraId: payload.cameraId,
    saved: true,
    recordId: payload.recordId,
    time: timeStr
  })
  if (recordSaveStatusList.value.length > RECORD_SAVE_STATUS_MAX) {
    recordSaveStatusList.value = recordSaveStatusList.value.slice(0, RECORD_SAVE_STATUS_MAX)
  }

  const pending = pendingNotification.value
  if (!pending || pending.cameraId !== payload.cameraId) return
  pendingNotification.value = null

  const targetCamera = cameras.value.find(c => c.id === payload.cameraId)
  if (!targetCamera) return

  sendViolationAlert(targetCamera, pending.analysis, payload.recordId)
}

// 发送通用短信通知（持久化到后端）
const sendSmsAlert = async (camera: Camera, detections: any[]) => {
  if (smsNotification.value.recipients.length === 0) return

  const now = Date.now()
  smsNotification.value.lastSentTime = now

  const objectClasses = [...new Set(detections.map(obj => obj.class_zh || obj.class))].join(', ')
  const timeStr = new Date().toLocaleString('zh-CN')
  const smsContent = `【垃圾分类监控系统】警告：${timeStr}，摄像头"${camera.name}"（位置：${camera.location}）检测到${objectClasses}，请及时查看处理。`

  smsNotification.value.history.unshift({
    id: `local-${now}-${Math.random().toString(36).slice(2, 11)}`,
    time: now,
    camera: camera.name,
    cameraLocation: camera.location,
    content: smsContent,
    recipients: [...smsNotification.value.recipients],
  })
  if (smsNotification.value.history.length > 10) {
    smsNotification.value.history = smsNotification.value.history.slice(0, 10)
  }

  try {
    await sendNotification({
      recipientIds: smsNotification.value.recipients.map(r => r.id),
      type: 'detection',
      summary: `检测到${objectClasses}`,
      cameraName: camera.name,
      cameraLocation: camera.location,
    })
    showMessageWithDebounce(
      `已发送短信通知给${smsNotification.value.recipients.length}位相关人员`,
      'success'
    )
  } catch (e) {
    console.error('发送通知失败:', e)
  }
}

// 发送垃圾检测通知（持久化到后端，recordId 关联检测记录供小程序查看任务）
const sendViolationAlert = async (camera: Camera, analysis: string, recordId?: number) => {
  if (smsNotification.value.recipients.length === 0) return

  const now = Date.now()
  smsNotification.value.lastSentTime = now

  const timeStr = new Date().toLocaleString('zh-CN')
  const smsContent = `【智能垃圾分类监控系统】📋检测通知：${timeStr}，监控摄像头"${camera.name}"（位置：${camera.location}）检测到垃圾投放，检测内容：${analysis}，请及时查看处理。`

  smsNotification.value.history.unshift({
    id:
      recordId != null && recordId > 0
        ? `local-rid-${recordId}-${now}`
        : `local-${now}-${Math.random().toString(36).slice(2, 11)}`,
    time: now,
    camera: camera.name,
    cameraLocation: camera.location,
    content: smsContent,
    recipients: [...smsNotification.value.recipients],
    ...(recordId != null && recordId > 0 ? { detectionRecordId: recordId } : {}),
  })
  if (smsNotification.value.history.length > 10) {
    smsNotification.value.history = smsNotification.value.history.slice(0, 10)
  }

  try {
    await sendNotification({
      recipientIds: smsNotification.value.recipients.map(r => r.id),
      type: 'detection',
      summary: analysis,
      cameraName: camera.name,
      cameraLocation: camera.location,
      recordId,
    })
    showMessageWithDebounce(
      `已发送垃圾检测通知给${smsNotification.value.recipients.length}位相关人员`,
      'success'
    )
  } catch (e) {
    console.error('发送通知失败:', e)
  }
}

// 获取状态标签类型
const getStatusTagType = (status: number): 'success' | 'warning' | 'danger' => {
  const types = ['danger', 'success', 'warning']
  return types[status] as 'success' | 'warning' | 'danger'
}

// 处理摄像头选择
const handleCameraSelect = (camera: Camera) => {
  // 在线或模拟摄像头可选择
  const canSelect = camera.status === 1 || !!camera.isSimulated
  if (!canSelect) {
    ElMessage.warning(`摄像头 ${camera.name} 当前不在线`)
    return
  }

  // 检查摄像头是否已经在显示列表中
  const isAlreadyDisplayed = displayCameras.value.some(c => c.id === camera.id)

  // 更新选中的摄像头
  activeCamera.value = camera
  liveDetectionList.value = []
  lastLiveDetectionTimeMap.value = {}
  lastRecordSaveTimeMap.value = {}

  // 查询该摄像头的近期检测记录
  fetchRecentDetections(camera.id)

  // 如果摄像头已经在显示列表中，仅对模拟摄像头重启流以使用最新视频路径，否则只刷新检测记录
  if (isAlreadyDisplayed) {
    if (camera.isSimulated) {
      wsClient.send({ type: 'stop_stream', data: { cameraId: camera.id } })
      setTimeout(() => startStream(camera), 400)
    }
    return
  }

  // 单画面模式：只显示当前选中的这一个，先停掉其它流
  if (!isMultiMode.value) {
    displayCameras.value.forEach(cam => {
      wsClient.send({
        type: 'stop_stream',
        data: {
          cameraId: cam.id
        }
      })
    })
    displayCameras.value = [camera]
    startStream(camera)
    return
  }

  // 多画面模式：添加到显示列表（最多4个）
  if (displayCameras.value.length >= MAX_DISPLAY_CAMERAS.value) {
    // 移除最早的摄像头
    const removed = displayCameras.value.shift()
    if (removed) {
      wsClient.send({ type: 'stop_stream', data: { cameraId: removed.id } })
    }
  }
  displayCameras.value.push(camera)
  startStream(camera)
}

// 切换单/多画面模式
const toggleDisplayMode = () => {
  // 停止所有当前流
  displayCameras.value.forEach(cam => {
    wsClient.send({ type: 'stop_stream', data: { cameraId: cam.id } })
  })

  // 清空显示列表和相关状态
  displayCameras.value = []
  recentDetections.value = []
  liveDetectionList.value = []
  lastLiveDetectionTimeMap.value = {}
  lastRecordSaveTimeMap.value = {}
  activeCamera.value = undefined
  cameraSelectId.value = null

  // 切换模式
  isMultiMode.value = !isMultiMode.value

  ElMessage.success(`已切换为${isMultiMode.value ? '多画面' : '单画面'}模式`)
}

// 计算当前网格类名
const gridClass = computed(() => {
  const count = displayCameras.value.length
  if (!isMultiMode.value || count <= 1) return 'grid-1'
  if (count === 2) return 'grid-2'
  if (count === 3) return 'grid-3'
  return 'grid-4'
})

// 头部下拉选择摄像头后加入画面（保留选中项以显示设备名称）
const onCameraSelectChange = (id: number | null) => {
  if (id == null) return
  const camera = cameras.value.find(c => c.id === id)
  if (camera) handleCameraSelect(camera)
}

// 播放参数变化时，重启当前模拟摄像头流以应用新参数
const onStreamParamChange = () => {
  const simulatedCamera = displayCameras.value.find(c => c.isSimulated)
  if (simulatedCamera) {
    wsClient.send({ type: 'stop_stream', data: { cameraId: simulatedCamera.id } })
    setTimeout(() => startStream(simulatedCamera), 400)
  }
}

// 启动摄像头流
const startStream = (camera: Camera) => {
  const payload = {
    type: 'start_stream' as const,
    data: {
      cameraId: camera.id,
      rtspUrl: camera.rtspUrl,
      isSimulated: !!camera.isSimulated,
      simulatedVideoPath: camera.simulatedVideoPath || undefined,
      detectionInterval: detectionInterval.value,
      uploadInterval: uploadInterval.value
    }
  }
  if (!wsClient.isConnected()) {
    checkWebSocketConnection().then(() => {
      if (wsClient.isConnected()) {
        wsClient.send(payload)
      } else {
        ElMessage.error(`无法连接到服务器，摄像头流启动失败`)
      }
    })
  } else {
    wsClient.send(payload)
  }
}

// 检查WebSocket连接并尝试建立连接
const checkWebSocketConnection = async () => {
  if (networkState.value.checkingConnection) return
  
  if (!wsClient.isConnected()) {
    networkState.value.checkingConnection = true
    
    try {
      // 尝试连接WebSocket服务器
      await wsClient.connect()
      
      // 添加消息处理器
      wsClient.addMessageHandler(handleWebSocketMessage)
      
      return true
    } catch (error) {
      console.error('WebSocket连接失败:', error)
      ElMessage.error('服务器连接失败，请稍后重试')
      return false
    } finally {
      networkState.value.checkingConnection = false
    }
  }
  
  return true
}

// 获取摄像头近期检测记录
const fetchRecentDetections = async (cameraId: number) => {
  if (!cameraId) return
  loadingRecentDetections.value = true
  try {
    const queryParams: DetectionRecordQueryParams = {
      current: 1,
      size: 9,
      cameraId
    }
    const res = await pageDetectionRecords(queryParams)
    recentDetections.value = res.records
  } catch (error) {
    console.error('获取近期检测记录失败:', error)
    ElMessage.error('获取近期检测记录失败')
  } finally {
    loadingRecentDetections.value = false
  }
}

// 添加获取类别颜色的函数
const getClassColor = (className: string): string => {
  if (activeDetection.value && activeDetection.value.classColors && activeDetection.value.classColors[className]) {
    return activeDetection.value.classColors[className]
  }
  return '#FF0000' // 默认红色
}

// 获取类别标签样式
const getClassTagStyle = (className: string) => {
  const color = getClassColor(className)
  return {
    backgroundColor: color,
    color: '#fff',
    border: 'none'
  }
}

// 获取类别显示名称（优先显示中文名称）
const getClassDisplayName = (className: string): string => {
  // 垃圾分类类别中文映射
  const classChineseMap: { [key: string]: string } = {
    'recyclable waste': '可回收垃圾',
    'hazardous waste': '有害垃圾',
    'kitchen waste': '厨余垃圾',
    'other waste': '其他垃圾'
  }
  
  return classChineseMap[className] || className
}

// 监控画面滚动条控制 - 当显示摄像头时才允许滚动
const showScrollbar = computed(() => {
  return displayCameras.value.length > 0
})

// 初始化
onMounted(async () => {
  // 检查并建立WebSocket连接
  await checkWebSocketConnection()
  
  // 获取摄像头列表
  await fetchCameras()
  
  // 添加WebSocket消息处理器
  wsClient.addMessageHandler(handleWebSocketMessage)
  
  // 添加页面离开时的清理逻辑
  window.addEventListener('beforeunload', handleBeforeUnload)
})

// 页面卸载前的清理
onBeforeUnmount(() => {
  console.log('监控页面卸载')
  
  // 停止所有视频流
  displayCameras.value.forEach(camera => {
    wsClient.send({
      type: 'stop_stream',
      data: {
        cameraId: camera.id
      }
    })
  })
  
  // 移除WebSocket消息处理器
  wsClient.removeMessageHandler(handleWebSocketMessage)
  
  // 移除页面离开时的清理逻辑
  window.removeEventListener('beforeunload', handleBeforeUnload)
})

// 页面离开前的处理
const handleBeforeUnload = () => {
  // 停止所有视频流
  displayCameras.value.forEach(camera => {
    wsClient.send({
      type: 'stop_stream',
      data: {
        cameraId: camera.id
      }
    })
  })
}

// 刷新摄像头列表
const refreshCameras = async () => {
  // 停止所有视频流
  displayCameras.value.forEach(camera => {
    wsClient.send({
      type: 'stop_stream',
      data: {
        cameraId: camera.id
      }
    })
  })
  
  // 清空显示列表
  displayCameras.value = []
  
  // 重新获取摄像头列表
  await fetchCameras()
}

// 格式化时间
const formatTime = (dateStr: string) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false
  })
}

// 从检测记录解析出文字描述（用于检测信息面板）
const getDetectionText = (record: DetectionRecord): string => {
  if (!record?.detectionResult) return '无检测信息'
  try {
    const result = JSON.parse(record.detectionResult)
    const count = result.detections?.length ?? 0
    if (count > 0) return `发现${count}个垃圾`
    return result.has_garbage ? '发现垃圾' : '无垃圾'
  } catch {
    return '无检测信息'
  }
}

// 从实时检测结果生成一行描述（与 getDetectionText 格式一致）
const getLiveDetectionText = (result: { has_garbage?: boolean; detections?: any[] }): string => {
  if (!result) return '无检测信息'
  const count = result.detections?.length ?? 0
  if (count > 0) return `发现${count}个垃圾`
  return result.has_garbage ? '发现垃圾' : '无垃圾'
}

// 接收 VideoPlayer 的实时检测结果，按检测间隔节流后向列表顶部追加一条
const onLiveDetectionResult = (payload: { cameraId: number; result: { has_garbage?: boolean; detections?: any[]; timestamp?: string } }) => {
  if (activeCamera.value?.id !== payload.cameraId) return

  // 按检测间隔节流：距离上次添加记录不足检测间隔则跳过
  const now = Date.now()
  const lastTime = lastLiveDetectionTimeMap.value[payload.cameraId] ?? 0
  const intervalMs = detectionInterval.value * 1000
  if (now - lastTime < intervalMs) return
  lastLiveDetectionTimeMap.value[payload.cameraId] = now

  const date = new Date()
  const time = `${date.getFullYear()}/${String(date.getMonth() + 1).padStart(2, '0')}/${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}:${String(date.getSeconds()).padStart(2, '0')}`
  liveDetectionList.value.unshift({
    id: `live-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`,
    cameraId: payload.cameraId,
    result: payload.result,
    time
  })
  if (liveDetectionList.value.length > LIVE_DETECTION_LIST_MAX) {
    liveDetectionList.value = liveDetectionList.value.slice(0, LIVE_DETECTION_LIST_MAX)
  }
}

// 从显示列表中移除摄像头
const removeCamera = (camera: Camera) => {
  // 停止摄像头的视频流
  wsClient.send({
    type: 'stop_stream',
    data: {
      cameraId: camera.id
    }
  })

  // 从显示列表中移除该摄像头
  displayCameras.value = displayCameras.value.filter(c => c.id !== camera.id)

  // 如果移除的是当前选中的摄像头，则清空近期检测记录
  if (activeCamera.value && activeCamera.value.id === camera.id) {
    recentDetections.value = []
    liveDetectionList.value = []
    lastLiveDetectionTimeMap.value = {}
    lastRecordSaveTimeMap.value = {}
    // 多画面模式下不移除 activeCamera，除非列表为空
    if (!isMultiMode.value || displayCameras.value.length === 0) {
      activeCamera.value = undefined
    } else {
      // 切换到列表中的第一个摄像头
      activeCamera.value = displayCameras.value[0]
      fetchRecentDetections(activeCamera.value.id)
    }
  }

  ElMessage.success(`已停止显示 ${camera.name} 的视频流`)
}

// 清空所有显示的摄像头
const clearAllCameras = () => {
  if (displayCameras.value.length === 0) return
  
  // 停止所有摄像头的视频流
  displayCameras.value.forEach(camera => {
    wsClient.send({
      type: 'stop_stream',
      data: {
        cameraId: camera.id
      }
    })
  })
  
  // 清空显示列表
  displayCameras.value = []
  
  // 清空近期检测记录和当前选中的摄像头
  recentDetections.value = []
  liveDetectionList.value = []
  lastLiveDetectionTimeMap.value = {}
  lastRecordSaveTimeMap.value = {}
  activeCamera.value = undefined
  
  ElMessage.success('已清空所有摄像头显示')
}

// 发送摄像头离线通知（持久化到后端）
const sendOfflineAlert = async (camera: Camera) => {
  if (smsNotification.value.recipients.length === 0) return

  const now = Date.now()
  smsNotification.value.lastSentTime = now

  const timeStr = new Date().toLocaleString('zh-CN')
  const statusText = camera.status === 0 ? '离线' : '故障'
  const smsContent = `【智能垃圾分类监控系统】⚠️设备状态警告：${timeStr}，监控摄像头"${camera.name}"（位置：${camera.location}）状态变为${statusText}，请立即检查设备状态！`

  smsNotification.value.history.unshift({
    id: `local-${now}-${Math.random().toString(36).slice(2, 11)}`,
    time: now,
    camera: camera.name,
    cameraLocation: camera.location,
    content: smsContent,
    recipients: [...smsNotification.value.recipients],
  })
  if (smsNotification.value.history.length > 10) {
    smsNotification.value.history = smsNotification.value.history.slice(0, 10)
  }

  try {
    await sendNotification({
      recipientIds: smsNotification.value.recipients.map(r => r.id),
      type: 'offline',
      summary: `设备${statusText}`,
      cameraName: camera.name,
      cameraLocation: camera.location,
    })
    showMessageWithDebounce(
      `已发送摄像头${statusText}通知给${smsNotification.value.recipients.length}位相关人员`,
      'success'
    )
  } catch (e) {
    console.error('发送通知失败:', e)
  }
}
</script>

<style lang="scss" scoped>
.monitor {
  height: calc(100vh - 120px);
  display: flex;
  flex-direction: column;

  /* 上方面板（与检测记录页 search-content 一致的独立卡片） */
  .search-content.search-content-standalone.monitor-toolbar-panel {
    border-radius: 8px;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
    background-color: #fff;
    margin-bottom: 16px;
    overflow: hidden;
    border: 1px solid #e4e7ed;
    padding: 16px 20px;
    .panel-inner {
      width: 100%;
    }
    .monitor-search-form {
      :deep(.el-form-item) {
        margin-bottom: 0;
      }
      :deep(.el-row) {
        row-gap: 12px;
      }
      :deep(.search-select) {
        width: 100%;
      }
      .search-buttons :deep(.el-form-item__content) {
        display: flex;
        gap: 8px;
        flex-wrap: nowrap;
        align-items: center;
        justify-content: flex-start;
        padding-left: 15px;
        padding-right: 15px;
      }
      .search-buttons :deep(.el-form-item__content > *) {
        flex-shrink: 0;
      }
      .search-button { display: inline-flex; align-items: center; gap: 4px; }
      .search-button .el-icon { font-size: 14px; flex-shrink: 0; }
      .search-button-reset {
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.12);
        transition: transform 0.2s ease, box-shadow 0.2s ease, background-color 0.2s ease, border-color 0.2s ease, color 0.2s ease;
      }
      .search-button-reset:hover {
        transform: translateY(-2px);
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
        background-color: #fff !important;
        border-color: #dcdfe6 !important;
        color: #606266 !important;
      }
      .search-button-reset:active {
        transform: translateY(0);
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.12);
      }
    }
  }

  .monitor-container {
    flex: 1;
    display: flex;
    gap: 20px;
    overflow: hidden;

    .video-panel {
      flex: 6;
      min-width: 0;
      background-color: var(--el-bg-color-overlay);
      border-radius: 8px;
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }

    .right-panel {
      flex: 2;
      min-width: 280px;
      display: flex;
      flex-direction: column;
      gap: 20px;
      max-width: 420px;
      
      .detection-panel {
        flex: 1;
        min-height: 180px;
        max-height: none;
        background-color: var(--el-bg-color-overlay);
        border-radius: 8px;
        display: flex;
        flex-direction: column;
      }
    }
  }
}

.video-grid {
  flex: 1;
  display: grid;
  gap: 20px;
  overflow: auto;
  padding: 15px;
  height: 100%; /* 确保网格占据全部高度 */
  position: relative;
  /* 与上方 monitor-toolbar-panel 一致的卡片阴影与边框 */
  border-radius: 8px;
  border: 1px solid #e4e7ed;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  background-color: #fff;

  &.grid-1 {
    grid-template-columns: 1fr;
  }

  &.grid-2 {
    grid-template-columns: repeat(2, 1fr);
    grid-template-rows: repeat(2, 1fr);
  }

  &.grid-3 {
    grid-template-columns: repeat(2, 1fr);
    grid-template-rows: repeat(2, 1fr);
  }

  &.grid-4 {
    grid-template-columns: repeat(2, 1fr);
    grid-template-rows: repeat(2, 1fr);
  }

  .video-item {
    width: 100%;
    height: 100%;
    min-height: 200px;
    border-radius: 8px;
    border: 2px solid transparent;
    transition: border-color 0.3s ease, box-shadow 0.3s ease;
    overflow: hidden;
    cursor: pointer;

    &.active {
      border-color: #409eff;
      box-shadow: 0 0 0 3px rgba(64, 158, 255, 0.15);
    }

    &:hover {
      border-color: #a0cfff;
    }

    .video-wrapper {
      position: relative;
      width: 100%;
      height: 100%;

      .video-controls {
        position: absolute;
        top: 10px;
        right: 10px;
        z-index: 10;
        display: flex;
        gap: 5px;
        opacity: 0;
        transition: opacity 0.3s ease;

        .remove-camera-btn {
          background-color: rgba(0, 0, 0, 0.6);
          border: none;

          &:hover {
            background-color: var(--el-color-danger);
          }
        }
      }

      &:hover .video-controls {
        opacity: 1;
      }
    }
  }

  .empty-state {
    grid-column: 1 / -1;
    grid-row: 1 / -1;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 400px;
    width: 100%;
    height: 100%; /* 确保占据整个格子高度 */

    :deep(.el-empty) {
      margin: 0;
    }
  }
}

.detection-panel {
  padding: 15px;
  display: flex;
  flex-direction: column;
  height: 100%; /* 确保占据父容器的全部高度 */
  overflow: hidden; /* 防止内容溢出 */
  /* 与上方 monitor-toolbar-panel 一致的卡片阴影与边框 */
  border-radius: 8px;
  border: 1px solid #e4e7ed;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  background-color: #fff;

  .panel-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 15px;
    flex-shrink: 0; /* 防止header被压缩 */

    h3 {
      margin: 0;
      font-size: 16px;
      color: var(--el-text-color-primary);
    }
    .camera-name-tip {
      font-size: 12px;
      color: var(--el-text-color-secondary);
    }
  }

  .detection-text-list {
    flex: 1;
    overflow: auto;
    min-height: 0;
    padding: 2px 0;

    .detection-text-item {
      display: flex;
      align-items: baseline;
      gap: 10px;
      padding: 6px 0;
      border-bottom: 1px solid var(--el-border-color-lighter);
      font-size: 13px;
      line-height: 1.4;

      &:last-child {
        border-bottom: none;
      }

      &.detection-text-item--live {
        background: linear-gradient(90deg, rgba(0, 212, 170, 0.06) 0%, transparent 100%);
        padding-left: 8px;
        margin-left: -8px;
        margin-right: -8px;
        padding-right: 8px;
        border-radius: 4px;
      }

      &.detection-text-item--saved {
        background: linear-gradient(90deg, rgba(103, 194, 58, 0.08) 0%, transparent 100%);
        padding-left: 8px;
        margin-left: -8px;
        margin-right: -8px;
        padding-right: 8px;
        border-radius: 4px;

        .record-id {
          margin-left: 6px;
          color: var(--el-text-color-secondary);
          font-size: 12px;
        }
      }

      .detection-time {
        flex-shrink: 0;
        color: var(--el-text-color-secondary);
        font-family: monospace;
      }
      .detection-desc {
        color: var(--el-text-color-primary);
        word-break: break-all;
      }
    }

    .empty-state {
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: 100px;
      padding: 10px;

      :deep(.el-empty) {
        margin: 0;
      }
    }
  }
}

.camera-info {
  margin-bottom: 30px;

  .info-item {
    margin-bottom: 15px;

    .label {
      color: var(--el-text-color-secondary);
      margin-right: 10px;
    }

    .value {
      color: var(--el-text-color-primary);
    }
  }
}

.detection-results {
  margin-top: 20px;
  
  h3 {
    font-size: 16px;
    margin-bottom: 15px;
    color: var(--el-text-color-primary);
  }
  
  h4 {
    font-size: 14px;
    margin: 15px 0 10px;
    color: var(--el-text-color-primary);
  }
  
  .detected-objects, .tracked-objects {
    margin-bottom: 20px;
  }
  
  .no-detection {
    display: flex;
    justify-content: center;
    padding: 20px;
  }
}

.empty-state {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 10px;
  width: 100%;
  box-sizing: border-box; /* 确保padding计算在内 */
  
  :deep(.el-empty) {
    padding: 0; /* 移除额外的内边距 */
    margin: 0;
    
    .el-icon {
      color: var(--el-text-color-secondary);
    }
    
    .el-empty__description {
      margin-top: 8px;
      color: var(--el-text-color-secondary);
      font-size: 13px; /* 略微减小字体 */
    }
    
    .el-empty__image {
      max-width: 80px; /* 限制图片最大宽度 */
      max-height: 80px; /* 限制图片最大高度 */
    }
  }
}

.sms-settings {
  margin-top: 20px;
  padding: 20px;
  background-color: var(--el-bg-color-overlay);
  border-radius: 8px;

  .form-help-text {
    font-size: 12px;
    color: var(--el-text-color-secondary);
  }

  .last-sent-info {
    padding: 10px 15px;
    margin-top: 5px;
    margin-bottom: 10px;
    border-left: 3px solid var(--el-color-primary-light-5);
    background-color: var(--el-color-primary-light-9);
    border-radius: 0 4px 4px 0;
    font-size: 13px;
    color: var(--el-text-color-regular);
    display: flex;
    align-items: center;
    gap: 8px;
    
    .el-icon {
      color: var(--el-color-primary);
      font-size: 16px;
    }
    
    &.empty-record {
      border-left-color: var(--el-color-info-light-5);
      background-color: var(--el-color-info-light-9);
      
      .el-icon {
        color: var(--el-color-info);
      }
    }
  }
}

.sms-history {
  margin-top: 15px;
  
  .divider-text {
    margin-left: 8px;
    font-size: 14px;
    font-weight: 500;
  }
  
  .scroll-container {
    position: relative;
    margin-top: 15px;
    border: 1px solid rgba(var(--el-color-primary-rgb), 0.1);
    border-radius: 12px;
    background-color: rgba(var(--el-color-primary-rgb), 0.01);
    max-height: 500px;
    overflow: hidden;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.02);
    
    .scroll-indicator {
      position: absolute;
      left: 0;
      right: 0;
      height: 24px;
      display: flex;
      justify-content: center;
      align-items: center;
      color: var(--el-color-primary);
      font-size: 14px;
      z-index: 1;
      pointer-events: none;
      opacity: 0.7;
      transition: opacity 0.3s;
      
      &.top {
        top: 0;
        background: linear-gradient(to bottom, rgba(var(--el-color-primary-rgb), 0.05) 30%, transparent);
      }
      
      &.bottom {
        bottom: 0;
        background: linear-gradient(to top, rgba(var(--el-color-primary-rgb), 0.05) 30%, transparent);
      }
    }
    
    :deep(.el-scrollbar__wrap) {
      max-height: 500px;
    }
    
    :deep(.el-scrollbar__bar) {
      opacity: 0.2;
      
      &:hover {
        opacity: 0.8;
      }
    }
  }
  
  .history-list {
    display: flex;
    flex-direction: column;
    gap: 15px;
    padding: 15px;
  }
  
  .history-card {
    border-radius: 12px;
    border: none;
    overflow: hidden;
    background-color: #fff;
    box-shadow: 0 3px 10px rgba(var(--el-color-primary-rgb), 0.08);
    transition: all 0.3s;
    
    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 6px 16px rgba(var(--el-color-primary-rgb), 0.12);
    }
    
    .history-card-header {
      padding: 12px 16px;
      background: linear-gradient(120deg, var(--el-color-primary-light-8), var(--el-color-primary-light-9));
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid rgba(var(--el-color-primary-rgb), 0.08);
      
      .history-card-title {
        display: flex;
        align-items: center;
        gap: 8px;
        
        .camera-icon {
          color: var(--el-color-primary);
          font-size: 18px;
        }
        
        .camera-name {
          font-weight: 600;
          color: var(--el-color-primary-dark-2);
        }
      }
      
      .history-time {
        display: flex;
        align-items: center;
        gap: 5px;
        font-size: 12px;
        color: var(--el-color-primary-dark-2);
        opacity: 0.8;
      }
    }
    
    .history-card-content {
      padding: 16px;
      background-color: #fff;
      
      .message-section, .recipients-section {
        margin-bottom: 16px;
        
        &:last-child {
          margin-bottom: 0;
        }
      }
      
      .section-title {
        display: flex;
        align-items: center;
        gap: 5px;
        margin-bottom: 8px;
        font-size: 13px;
        font-weight: 500;
        color: var(--el-color-primary-dark-2);
        
        .el-icon {
          color: var(--el-color-primary);
          font-size: 16px;
        }
        
        .recipient-count {
          margin-left: 5px;
          font-size: 12px;
          color: var(--el-color-info);
          background-color: var(--el-color-info-light-9);
          padding: 0 6px;
          border-radius: 10px;
        }
      }
      
      .message-content {
        padding: 12px;
        background-color: var(--el-color-primary-light-9);
        border-radius: 8px;
        font-size: 13px;
        line-height: 1.6;
        color: var(--el-color-primary-dark-2);
        box-shadow: inset 0 0 0 1px rgba(var(--el-color-primary-rgb), 0.08);
      }
      
      .recipients-list {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        
        .recipient-tag {
          margin: 0;
          border-radius: 16px;
          background-color: var(--el-color-primary-light-9);
          border-color: transparent;
          color: var(--el-color-primary-dark-2);
          
          &:hover {
            background-color: var(--el-color-primary-light-8);
          }
        }
      }
    }
  }
}

.empty-history {
  padding: 30px 20px;
  margin-top: 15px;
  background: linear-gradient(120deg, var(--el-color-primary-light-9), var(--el-color-primary-light-8));
  border-radius: 12px;
  text-align: center;
  color: var(--el-color-primary-dark-2);
  display: flex;
  justify-content: center;
  align-items: center;
  box-shadow: 0 3px 10px rgba(var(--el-color-primary-rgb), 0.08);
  border: 1px solid rgba(var(--el-color-primary-rgb), 0.05);
  
  .empty-history-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
    
    .el-icon {
      color: var(--el-color-primary);
      margin-bottom: 5px;
    }
    
    .empty-text {
      font-size: 16px;
      font-weight: 500;
      color: var(--el-color-primary-dark-2);
    }
    
    .empty-subtext {
      font-size: 13px;
      color: var(--el-color-primary-dark-2);
      opacity: 0.7;
    }
  }
}

/* 监控页面对话框样式优化 */
:deep(.el-dialog) {
  .el-dialog__header {
    background: #ffffff !important;
    border-bottom: 1px solid var(--el-border-color-light) !important;
    padding: 20px 24px !important;
    margin: 0 !important;
  }
  
  .el-dialog__body {
    background: #ffffff !important;
    padding: 24px !important;
    margin: 0 !important;
  }
  
  .el-dialog__footer {
    background: #ffffff !important;
    border-top: 1px solid var(--el-border-color-light) !important;
    padding: 16px 24px !important;
    margin: 0 !important;
  }
}
</style> 