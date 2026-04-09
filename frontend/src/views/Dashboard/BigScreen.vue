<template>
  <div class="big-screen" :class="{ fullscreen: isFullscreen }">
    <!-- 页面标题栏 -->
    <div class="screen-header">
      <div class="header-left">
        <div class="logo-section">
          <div class="logo-icon">🗑️</div>
          <div class="logo-text">
            <h1>校园垃圾检测监控大屏</h1>
            <p>Garbage Classification Intelligent Monitoring System</p>
          </div>
        </div>
      </div>
      <div class="header-center">
        <div class="system-time">
          <div class="date">{{ currentDate }}</div>
          <div class="time">{{ currentTime }}</div>
        </div>
      </div>
      <div class="header-right">
        <div class="weather-info">
          <div class="weather-icon">🌤️</div>
          <div class="weather-text">
            <div class="temperature">23°C</div>
            <div class="weather-desc">晴朗</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 主要内容区域 -->
    <div class="screen-content">
      <!-- 左侧卡片 -->
      <div class="left-panel">
        <div class="stat-card">
          <div class="card-header">
            <div class="card-icon">📊</div>
            <h3>系统概览</h3>
          </div>
          <div class="card-content">
            <div class="stat-grid compact">
              <div class="stat-item">
                <div class="stat-value">{{ totalCameras }}</div>
                <div class="stat-label">摄像头总数</div>
                <div class="stat-trend">在线</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ totalDetections }}</div>
                <div class="stat-label">总检测次数</div>
                <div class="stat-trend">累计</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ todayDetections }}</div>
                <div class="stat-label">今日检测</div>
                <div class="stat-trend">今日</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ userCount }}</div>
                <div class="stat-label">系统用户</div>
                <div class="stat-trend">{{ systemStatus }}</div>
              </div>
            </div>
          </div>
        </div>
        <div class="stat-card">
          <div class="card-header">
            <div class="card-icon">🔍</div>
            <h3>检测分类统计</h3>
          </div>
          <div class="card-content">
            <div class="classification-stats" v-if="classificationData.some(item => item.count > 0)">
              <div class="classification-item" v-for="item in classificationData" :key="item.type">
                <div class="classification-info">
                  <div class="classification-icon" :style="{ background: item.color }">{{ item.icon }}</div>
                  <div class="classification-details">
                    <div class="classification-name">{{ item.name }}</div>
                    <div class="classification-count">{{ item.count }}</div>
                  </div>
                </div>
                <div class="classification-progress">
                  <div class="progress-bar">
                    <div class="progress-fill" :style="{ width: item.percentage + '%', background: item.color }"></div>
                  </div>
                  <div class="progress-text">{{ item.percentage }}%</div>
                </div>
              </div>
            </div>
            <div class="empty-state" v-else>
              <div class="empty-icon">🔍</div>
              <div class="empty-text">暂无分类数据</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 中央地图区域 -->
      <div class="center-panel">
        <div class="map-container">
          <div class="map-header">
            <h3>🗺️ 实时监控地图</h3>
            <div class="map-controls">
              <button class="control-btn" @click="resetMapView">
                <span>🔄</span>
                重置视图
              </button>
              <button class="control-btn" @click="toggleFullscreen">
                <span>{{ isFullscreen ? '🔙' : '🔍' }}</span>
                {{ isFullscreen ? '退出全屏' : '全屏模式' }}
              </button>
            </div>
          </div>
          <div class="map-wrapper">
            <MapViewer 
              :cameras="cameraData" 
              :height="'100%'" 
              :dark-mode="true"
              ref="mapViewerRef"
            />
          </div>
          <div class="map-legend">
            <div class="legend-item">
              <div class="legend-dot" style="background: #52c41a;"></div>
              <span>无检测</span>
            </div>
            <div class="legend-item">
              <div class="legend-dot" style="background: #1890ff;"></div>
              <span>轻度检测</span>
            </div>
            <div class="legend-item">
              <div class="legend-dot" style="background: #fa8c16;"></div>
              <span>中度检测</span>
            </div>
            <div class="legend-item">
              <div class="legend-dot" style="background: #ff4d4f;"></div>
              <span>高频检测</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧卡片 -->
      <div class="right-panel">
        <div class="stat-card alert-card">
          <div class="card-header">
            <div class="card-icon warning">⚠️</div>
            <h3>最新检测提示</h3>
          </div>
          <div class="card-content">
            <div class="alert-list compact" v-if="recentAlerts.length > 0">
              <div class="alert-item" v-for="alert in recentAlerts" :key="alert.id" :class="alert.level">
                <div class="alert-time">{{ formatTime(alert.time) }}</div>
                <div class="alert-message">{{ alert.message }}</div>
                <div class="alert-location">{{ alert.location }}</div>
              </div>
            </div>
            <div class="empty-state" v-else>
              <div class="empty-icon">📋</div>
              <div class="empty-text">暂无检测记录</div>
            </div>
          </div>
        </div>
        <div class="stat-card">
          <div class="card-header">
            <div class="card-icon">📈</div>
            <h3>检测趋势</h3>
          </div>
          <div class="card-content">
            <div class="chart-container">
              <TrendChart 
                :data="trendData" 
                :labels="trendLabels"
                :height="'100%'"
                :dark-mode="true"
              />
            </div>
          </div>
        </div>
      </div>

      <!-- 底部卡片 -->
      <div class="bottom-panel">
        <div class="stat-card">
          <div class="card-header">
            <div class="card-icon">📊</div>
            <h3>精细分类统计</h3>
          </div>
          <div class="card-content scrollable">
            <div class="detailed-classification-stats" v-if="detailedClassificationData.length > 0">
              <div class="detailed-classification-item" v-for="item in detailedClassificationData" :key="item.name">
                <div class="detailed-classification-info">
                  <div class="detailed-classification-name">{{ item.name }}</div>
                  <div class="detailed-classification-count">{{ item.count }}</div>
                </div>
                <div class="detailed-classification-progress">
                  <div class="progress-bar small">
                    <div class="progress-fill" :style="{ width: item.percentage + '%', background: item.color }"></div>
                  </div>
                  <div class="progress-text small">{{ item.percentage }}%</div>
                </div>
              </div>
            </div>
            <div class="empty-state" v-else>
              <div class="empty-icon">📊</div>
              <div class="empty-text">暂无分类数据</div>
            </div>
          </div>
        </div>
        <div class="stat-card">
          <div class="card-header">
            <div class="card-icon">📹</div>
            <h3>设备状态</h3>
          </div>
          <div class="card-content scrollable">
            <div class="device-list" v-if="deviceStatus.length > 0">
              <div class="device-item" v-for="device in deviceStatus" :key="device.id" :class="device.status">
                <div class="device-info">
                  <div class="device-name">
                    {{ device.name }}
                    <el-icon 
                      class="location-icon" 
                      :size="14" 
                      title="点击地图定位"
                      @click.stop="locateCamera(device)"
                    >
                      <LocationInformation />
                    </el-icon>
                  </div>
                  <div class="device-location">{{ device.location }}</div>
                  <div class="device-meta">
                    <span class="detection-count" :style="{ color: getDetectionColor(device.detectionCount) }">
                      🔍 {{ device.detectionCount }}次检测
                    </span>
                    <div class="device-status">
                      <div class="status-dot" :class="device.status"></div>
                      <span class="status-text">{{ getStatusText(device.status) }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div class="empty-state" v-else>
              <div class="empty-icon">📹</div>
              <div class="empty-text">暂无设备数据</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 底部状态栏 -->
    <div class="screen-footer">
      <div class="footer-left">
        <div class="status-item">
          <div class="status-dot online"></div>
          <span>系统运行正常</span>
        </div>
        <div class="status-item">
          <span>在线设备: {{ onlineDevices }}/{{ totalCameras }}</span>
        </div>
      </div>
      <div class="footer-center">
        <div class="system-info">
          <span>垃圾分类智能监控系统 v2.1.0</span>
        </div>
      </div>
      <div class="footer-right">
        <div class="status-item">
          <span>最后更新: {{ lastUpdateTime }}</span>
        </div>
        <div class="status-item">
          <div class="refresh-btn" @click="refreshData">
            <span class="refresh-icon" :class="{ spinning: isRefreshing }">🔄</span>
            刷新数据
          </div>
        </div>
        <div class="status-item" v-if="isFullscreen">
          <span style="color: #8892b0; font-size: 11px;">按 ESC 键退出全屏</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { LocationInformation } from '@element-plus/icons-vue'
import MapViewer from '@/components/MapViewer/index.vue'
import TrendChart from '@/components/Charts/TrendChart.vue'
import { getCameraList, getCameraMapData } from '@/api/camera'
import { pageDetectionRecords } from '@/api/detection'
import { getUserList } from '@/api/user'
import type { CameraMapData } from '@/types/camera'
import type { DetectionRecord } from '@/api/detection'
import { getDetectionColor } from '@/config/map'
import { getCategoryByClassName } from '@/utils/garbageCategory'

// 路由相关
const route = useRoute()
const router = useRouter()

// 判断是否为全屏模式
const isFullscreen = computed(() => route.path === '/fullscreen')

// 响应式数据
const currentDate = ref('')
const currentTime = ref('')
const lastUpdateTime = ref('')
const isRefreshing = ref(false)

// 系统统计数据（与 /admin 管理首页一致）
const userCount = ref(0)
const totalCameras = ref(0)
const totalDetections = ref(0)
const onlineDevices = ref(0)
const todayDetections = ref(0)
const systemStatus = ref('正常')

// 检测记录状态统计
const processedRecords = ref(0)
const unprocessedRecords = ref(0)

// 摄像头状态统计
const onlineCameras = ref(0)
const offlineCameras = ref(0)

// 分类统计数据（基于真实检测记录）
const classificationData = ref([
  { type: 'recyclable', name: '可回收垃圾', count: 0, percentage: 0, icon: '♻️', color: '#409eff' },
  { type: 'kitchen', name: '厨余垃圾', count: 0, percentage: 0, icon: '🥬', color: '#67c23a' },
  { type: 'harmful', name: '有害垃圾', count: 0, percentage: 0, icon: '☠️', color: '#f56c6c' },
  { type: 'other', name: '其他垃圾', count: 0, percentage: 0, icon: '🗑️', color: '#909399' }
])

// 精细分类统计数据
const detailedClassificationData = ref<Array<{
  name: string
  count: number
  percentage: number
  color: string
}>>([])

// 根据classify_config.yaml定义的分类颜色映射
const getDetailedClassificationColor = (className: string): string => {
  if (className.includes('可回收物')) return '#409eff'
  if (className.includes('厨余垃圾')) return '#67c23a'
  if (className.includes('有害垃圾')) return '#f56c6c'
  if (className.includes('其他垃圾')) return '#909399'
  return '#909399' // 默认颜色
}

// 报警数据（基于真实检测记录）
const recentAlerts = ref<Array<{
  id: number
  time: Date
  message: string
  location: string
  level: 'warning' | 'info' | 'error'
}>>([])

// 设备状态（基于真实摄像头数据）
const deviceStatus = ref<Array<{
  id: number
  name: string
  location: string
  status: 'online' | 'offline' | 'warning'
  detectionCount: number
  longitude?: number
  latitude?: number
}>>([])

// 组件引用
const mapViewerRef = ref<InstanceType<typeof MapViewer>>()

// 摄像头数据（用于地图显示）
const cameraData = ref<(CameraMapData & { detectionCount: number })[]>([])

// 图表数据（基于真实检测趋势）
const trendData = ref<number[]>([])
const trendLabels = ref<string[]>([])

// 摄像头名称映射
const camerasMap = ref<Map<number, {name: string, location: string}>>(new Map())

// 时间更新
const updateTime = () => {
  const now = new Date()
  currentDate.value = now.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    weekday: 'long'
  })
  currentTime.value = now.toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
  lastUpdateTime.value = now.toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 格式化时间
const formatTime = (date: Date) => {
  return date.toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 获取状态文本
const getStatusText = (status: string) => {
  const statusMap = {
    online: '在线',
    offline: '离线',
    warning: '警告'
  }
  return statusMap[status as keyof typeof statusMap] || '未知'
}

// 定位摄像头到地图中心
const locateCamera = (device: any) => {
  if (device.longitude && device.latitude) {
    // 直接使用设备数据创建CameraMapData对象
    const cameraData: CameraMapData = {
      id: device.id,
      name: device.name,
      location: device.location,
      longitude: device.longitude,
      latitude: device.latitude,
      status: device.status === 'online' ? 1 : 0,
      violationCount: device.detectionCount,
      noHelmetCount: 0,
      illegalPassengerCount: 0
    }
    // 使用MapViewer组件的focusCamera方法
    mapViewerRef.value?.focusCamera(cameraData)
    console.log(`定位到摄像头: ${device.name}`)
  } else {
    console.warn('无法定位摄像头: 缺少位置信息', device)
  }
}

// 重置地图视图
const resetMapView = () => {
  mapViewerRef.value?.resetView()
}

// 切换全屏
const toggleFullscreen = () => {
  if (isFullscreen.value) {
    // 如果当前是全屏模式，退出到普通模式
    router.push('/bigscreen')
  } else {
    // 如果当前是普通模式，进入全屏模式
    router.push('/fullscreen')
  }
}

// 刷新数据
const refreshData = async () => {
  isRefreshing.value = true
  try {
    console.log('开始刷新数据...')
    
    // 重新加载所有数据
    await Promise.all([
      fetchUserData(),
      fetchCameraData(),
      fetchDetectionData()
    ])
    
    // 更新时间
    updateTime()
    
    console.log('数据刷新完成')
  } catch (error) {
    console.error('刷新数据失败:', error)
  } finally {
    isRefreshing.value = false
  }
}

// 定时器
let timeInterval: NodeJS.Timeout

// 获取用户数据（仅管理员可获取总数；普通用户静默失败，不显示“需要管理员权限”）
const fetchUserData = async () => {
  try {
    const response = await getUserList({
      current: 1,
      size: 1,
      username: '',
      status: undefined
    }, { silent: true })
    if (response?.total != null) userCount.value = response.total
  } catch (_) {
    userCount.value = 0
  }
}

// 获取摄像头数据
const fetchCameraData = async () => {
  try {
    const listResponse = await getCameraList({
      current: 1,
      size: 100,
      name: ''
    }, { silent: true })
    
    totalCameras.value = listResponse?.total ?? 0
    
    if (listResponse?.records?.length) {
      listResponse.records.forEach((camera: any) => {
        camerasMap.value.set(camera.id, {
          name: camera.name,
          location: camera.location
        })
      })
      const onlineCamerasCount = listResponse.records.filter((c: any) => c.status === 1).length
      onlineDevices.value = onlineCamerasCount
      onlineCameras.value = onlineCamerasCount
      offlineCameras.value = listResponse.records.length - onlineCamerasCount
      deviceStatus.value = listResponse.records.slice(0, 5).map((camera: any) => ({
        id: camera.id,
        name: camera.name,
        location: camera.location,
        status: camera.status === 1 ? 'online' : 'offline',
        detectionCount: 0,
        longitude: camera.longitude,
        latitude: camera.latitude
      }))
    }
    
    try {
      const mapResponse = await getCameraMapData({ silent: true })
      if (mapResponse?.length) {
        const camerasWithDetections = mapResponse.map((camera: CameraMapData) => ({
          ...camera,
          detectionCount: camera.violationCount || 0
        }))
        cameraData.value = camerasWithDetections
        const detectionMap = new Map(camerasWithDetections.map((c: any) => [c.id, c.detectionCount]))
        deviceStatus.value = deviceStatus.value.map((device: any) => ({
          ...device,
          detectionCount: detectionMap.get(device.id) || 0
        }))
      }
    } catch (_) {}
  } catch (_) {
    totalCameras.value = 0
    onlineDevices.value = 0
  }
}


// 获取检测记录数据
const fetchDetectionData = async () => {
  try {
    const response = await pageDetectionRecords({
      current: 1,
      size: 1
    }, { silent: true })
    totalDetections.value = response?.total ?? 0
    
    const fullResponse = await pageDetectionRecords({
      current: 1,
      size: 200
    }, { silent: true })
    
    if (fullResponse?.records?.length) {
      const records = fullResponse.records as DetectionRecord[]
      const processed = records.filter(record => record.processed === 1).length
      processedRecords.value = processed
      unprocessedRecords.value = records.length - processed
      const today = new Date()
      const todayStart = new Date(today.getFullYear(), today.getMonth(), today.getDate())
      const todayRecords = records.filter(record => 
        new Date(record.detectionTime || record.createTime) >= todayStart
      )
      todayDetections.value = todayRecords.length
      analyzeClassificationData(records)
      
      // 调试：输出前3条检测记录的格式（仅开发环境）
      if (import.meta.env.DEV) {
        debugDetectionResultFormat(records.slice(0, 3))
      }
      
      // 生成报警数据
      generateAlertsFromRecords(records.slice(0, 10))
      
      // 获取检测趋势
      await fetchDetectionTrend()
      
      console.log(`检测记录数据加载完成: 总计${totalDetections.value}条，今日${todayDetections.value}条`)
    }
    
  } catch (_) {
  }
}

// 分析分类数据（从检测结果中提取分类信息）
const analyzeClassificationData = (records: DetectionRecord[]) => {
  try {
    console.log(`开始分析 ${records.length} 条检测记录的分类数据`)
    
    const classificationCounts = {
      recyclable: 0,
      kitchen: 0,
      harmful: 0,
      other: 0
    }
    
    // 精细分类统计
    const detailedClassificationCounts = new Map<string, number>()
    
    let totalClassified = 0
    let parsedRecords = 0
    let recordsWithClassification = 0
    
    records.forEach((record) => {
      try {
        if (record.detectionResult) {
          const result = JSON.parse(record.detectionResult)
          parsedRecords++
          
          if (result.detections && Array.isArray(result.detections)) {
            let hasClassification = false
            
            result.detections.forEach((detection: any) => {
              // 四大类：优先使用 category/category_zh（中文），兼容旧格式 class（英文）
              const category = detection.category || detection.category_zh || ''
              const className = detection.class || ''
              const classZh = detection.class_zh || detection.class

              // 有 category 或 class 即视为有分类
              const hasCategory = !!category
              const hasClass = !!className || !!classZh
              if (hasCategory || hasClass) {
                hasClassification = true
                totalClassified++
              }

              // 四大类统计：优先 category/category_zh（中文），否则回退到 class 英文映射
              if (category === '可回收物') {
                classificationCounts.recyclable++
              } else if (category === '厨余垃圾') {
                classificationCounts.kitchen++
              } else if (category === '有害垃圾') {
                classificationCounts.harmful++
              } else if (category === '其他垃圾') {
                classificationCounts.other++
              } else if (className === 'recyclable waste') {
                classificationCounts.recyclable++
              } else if (className === 'kitchen waste') {
                classificationCounts.kitchen++
              } else if (className === 'hazardous waste') {
                classificationCounts.harmful++
              } else if (className === 'other waste') {
                classificationCounts.other++
              } else if (hasClass) {
                // 无 category 时，用 class_zh/class 查精细分类映射表得到四大类
                const mappedCategory = getCategoryByClassName(classZh || className)
                if (mappedCategory === '可回收物') classificationCounts.recyclable++
                else if (mappedCategory === '厨余垃圾') classificationCounts.kitchen++
                else if (mappedCategory === '有害垃圾') classificationCounts.harmful++
                else classificationCounts.other++
              }

              // 精细分类统计：优先 classification.class_name，兼容 class_zh/class（后端格式）
              const detailedName = detection.classification?.class_name || classZh || className
              if (detailedName) {
                const currentCount = detailedClassificationCounts.get(detailedName) || 0
                detailedClassificationCounts.set(detailedName, currentCount + 1)
              }
            })
            
            if (hasClassification) {
              recordsWithClassification++
            }
          }
        }
      } catch (e) {
        console.warn(`解析记录 ${record.id} 的检测结果失败:`, e)
      }
    })
    
    console.log(`数据分析结果: 总记录${records.length}条, 成功解析${parsedRecords}条, 有分类信息${recordsWithClassification}条, 总分类数${totalClassified}个`)
    
    // 如果没有分类数据，保持为0，不生成模拟数据
    if (totalClassified === 0) {
      console.log('没有找到分类数据，保持为0')
      
      // 如果有检测记录但没有分类信息，可能是分类字段名不同，尝试调试
      if (records.length > 0) {
        console.log('尝试查找其他可能的分类字段...')
        
        // 尝试其他可能的字段名
        records.slice(0, 3).forEach(record => {
          try {
            if (record.detectionResult) {
              const result = JSON.parse(record.detectionResult)
              console.log('完整的检测结果结构:', JSON.stringify(result, null, 2))
            }
          } catch (e) {
            // 忽略错误
          }
        })
      }
    }
    
    // 确保百分比总和为100%
    let totalPercentage = 0
    let percentages = [0, 0, 0, 0]
    
    if (totalClassified > 0) {
      percentages = [
        Math.round((classificationCounts.recyclable / totalClassified) * 100),
        Math.round((classificationCounts.kitchen / totalClassified) * 100),
        Math.round((classificationCounts.harmful / totalClassified) * 100),
        Math.round((classificationCounts.other / totalClassified) * 100)
      ]
      
      totalPercentage = percentages.reduce((sum, p) => sum + p, 0)
      
      // 如果总和不是100%，调整最大的那一项
      if (totalPercentage !== 100) {
        const maxIndex = percentages.indexOf(Math.max(...percentages))
        percentages[maxIndex] += (100 - totalPercentage)
      }
    }
    
    // 更新分类数据
    classificationData.value = [
      { 
        type: 'recyclable', 
        name: '可回收垃圾', 
        count: classificationCounts.recyclable, 
        percentage: percentages[0], 
        icon: '♻️', 
        color: '#409eff' 
      },
      { 
        type: 'kitchen', 
        name: '厨余垃圾', 
        count: classificationCounts.kitchen, 
        percentage: percentages[1], 
        icon: '🥬', 
        color: '#67c23a' 
      },
      { 
        type: 'harmful', 
        name: '有害垃圾', 
        count: classificationCounts.harmful, 
        percentage: percentages[2], 
        icon: '☠️', 
        color: '#f56c6c' 
      },
      { 
        type: 'other', 
        name: '其他垃圾', 
        count: classificationCounts.other, 
        percentage: percentages[3], 
        icon: '🗑️', 
        color: '#909399' 
      }
    ]
    
    // 处理精细分类数据
    const totalDetailedClassified = Array.from(detailedClassificationCounts.values()).reduce((sum, count) => sum + count, 0)
    if (totalDetailedClassified > 0) {
      const detailedItems = Array.from(detailedClassificationCounts.entries()).map(([name, count]) => ({
        name,
        count,
        percentage: Math.round((count / totalDetailedClassified) * 100),
        color: getDetailedClassificationColor(name)
      }))
      
      // 按数量排序
      detailedItems.sort((a, b) => b.count - a.count)
      
      // 只显示前10个最多的分类
      detailedClassificationData.value = detailedItems.slice(0, 10)
      
      console.log('精细分类数据分析完成:', {
        totalDetailedClassified,
        detailedItems: detailedItems.length,
        topItems: detailedClassificationData.value.length
      })
    } else {
      // 如果没有精细分类数据，显示空状态
      detailedClassificationData.value = []
    }
    
    console.log('分类数据分析完成:', {
      counts: classificationCounts,
      percentages: percentages,
      total: totalClassified
    })
  } catch (error) {
    console.error('分析分类数据失败:', error)
    // 出错时显示空状态
    classificationData.value = [
      { type: 'recyclable', name: '可回收垃圾', count: 0, percentage: 0, icon: '♻️', color: '#409eff' },
      { type: 'kitchen', name: '厨余垃圾', count: 0, percentage: 0, icon: '🥬', color: '#67c23a' },
      { type: 'harmful', name: '有害垃圾', count: 0, percentage: 0, icon: '☠️', color: '#f56c6c' },
      { type: 'other', name: '其他垃圾', count: 0, percentage: 0, icon: '🗑️', color: '#909399' }
    ]
  }
}

// 调试检测结果格式
const debugDetectionResultFormat = (records: DetectionRecord[]) => {
  console.log('=== 检测结果格式调试 ===')
  records.forEach((record, index) => {
    console.log(`记录 ${record.id} (${index + 1}/${records.length}):`)
    console.log('- detectionResult 原始数据:', record.detectionResult)
    
    try {
      if (record.detectionResult) {
        const result = JSON.parse(record.detectionResult)
        console.log('- 解析后的JSON结构:', result)
        
        if (result.detections && Array.isArray(result.detections)) {
          console.log(`- detections 数组长度: ${result.detections.length}`)
          result.detections.forEach((detection: any, detIndex: number) => {
            console.log(`  检测项 ${detIndex + 1}:`, {
              class: detection.class,
              class_zh: detection.class_zh,
              有分类: !!detection.class,
              置信度: detection.confidence,
              classification: detection.classification
            })
          })
        } else {
          console.log('- 没有找到 detections 数组或格式不正确')
        }
      } else {
        console.log('- detectionResult 为空')
      }
    } catch (e) {
      console.log('- JSON 解析失败:', e)
    }
    console.log('---')
  })
  console.log('=== 调试结束 ===')
}

// 生成报警数据（基于检测记录）
const generateAlertsFromRecords = (records: DetectionRecord[]) => {
  const alerts: typeof recentAlerts.value = []
  
  records.forEach((record, index) => {
    if (index < 5) { // 只生成最近5条
      const cameraInfo = camerasMap.value.get(record.cameraId)
      const time = new Date(record.detectionTime || record.createTime)
      
      let level: 'warning' | 'info' | 'error' = 'info'
      let message = ''
      
      if (record.processed === 0) {
        level = 'warning'
        message = `检测到未处理的垃圾分类记录`
      } else {
        level = 'info' 
        message = `完成垃圾分类检测(已处理)`
      }
      
      alerts.push({
        id: record.id,
        time,
        message,
        location: cameraInfo?.location || `摄像头 ${record.cameraId}`,
        level
      })
    }
  })
  
  recentAlerts.value = alerts
}

// 获取检测趋势数据
const fetchDetectionTrend = async () => {
  try {
    const days = 7
    
    const data: number[] = []
    const labels: string[] = []
    
    console.log('开始获取检测趋势数据...')
    
    for (let i = days - 1; i >= 0; i--) {
      const date = new Date()
      date.setDate(date.getDate() - i)
      
      // 设置每天的开始时间和结束时间
      const dayStart = new Date(date.getFullYear(), date.getMonth(), date.getDate(), 0, 0, 0, 0)
      const dayEnd = new Date(date.getFullYear(), date.getMonth(), date.getDate(), 23, 59, 59, 999)
      
      // 格式化日期为后端期望的格式 (yyyy-MM-dd HH:mm:ss)
      const formatDateTime = (date: Date) => {
        const year = date.getFullYear()
        const month = String(date.getMonth() + 1).padStart(2, '0')
        const day = String(date.getDate()).padStart(2, '0')
        const hours = String(date.getHours()).padStart(2, '0')
        const minutes = String(date.getMinutes()).padStart(2, '0')
        const seconds = String(date.getSeconds()).padStart(2, '0')
        return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`
      }
      
      const startTime = formatDateTime(dayStart)
      const endTime = formatDateTime(dayEnd)
      
      console.log(`查询 ${date.toDateString()} 的检测记录: ${startTime} - ${endTime}`)
      
      try {
        const response = await pageDetectionRecords({
          current: 1,
          size: 1000,
          startTime,
          endTime
        }, { silent: true })
        
        const count = response?.total ?? 0
        data.push(count)
        console.log(`${date.toDateString()} 检测记录数量: ${count}`)
      } catch (error) {
        console.error(`获取 ${date.toDateString()} 数据失败:`, error)
        data.push(0)
      }
      
      labels.push(`${date.getMonth() + 1}/${date.getDate()}`)
    }
    
    trendData.value = data
    trendLabels.value = labels
    
    console.log('检测趋势数据获取完成:', {
      labels: labels,
      data: data,
      total: data.reduce((sum, count) => sum + count, 0)
    })
  } catch (error) {
    console.error('获取检测趋势失败:', error)
    // 使用空数据
    const emptyData = Array.from({length: 7}, () => 0)
    const emptyLabels = Array.from({length: 7}, (_, i) => {
      const date = new Date()
      date.setDate(date.getDate() - (6 - i))
      return `${date.getMonth() + 1}/${date.getDate()}`
    })
    
    trendData.value = emptyData
    trendLabels.value = emptyLabels
    
    console.log('使用空趋势数据:', { labels: emptyLabels, data: emptyData })
  }
}

// ESC键退出全屏
const handleKeydown = (event: KeyboardEvent) => {
  if (event.key === 'Escape' && isFullscreen.value) {
    router.push('/bigscreen')
  }
}

onMounted(async () => {
  // 绑定全局函数供InfoWindow使用
  ;(window as any).showCameraDetail = (cameraId: number) => {
    console.log('点击查看摄像头详情:', cameraId)
    // 这里可以添加跳转到摄像头详情页面的逻辑
    // 或者打开一个模态框显示详细信息
  }
  
  updateTime()
  // 每秒更新时间
  timeInterval = setInterval(updateTime, 1000)
  
  // 加载所有数据
  await Promise.all([
    fetchUserData(),
    fetchCameraData(),
    fetchDetectionData()
  ])
  
  // 每1分钟刷新一次数据
  setInterval(() => {
    refreshData()
  }, 1 * 60 * 1000)
  
  // 添加键盘事件监听
  document.addEventListener('keydown', handleKeydown)
})

onUnmounted(() => {
  if (timeInterval) {
    clearInterval(timeInterval)
  }
  
  // 移除键盘事件监听
  document.removeEventListener('keydown', handleKeydown)
  
  // 清理全局函数
  delete (window as any).showCameraDetail
})
</script>

<style lang="scss" scoped>
.big-screen {
  width: 100%;
  min-height: 100vh;
  background: linear-gradient(135deg, #0c1426 0%, #1a2332 50%, #0f1a2a 100%);
  color: #e8eaed;
  font-family: 'Monaco', 'Consolas', 'Courier New', monospace;
  overflow-x: hidden;
  position: relative;
  
  .fullscreen & {
    padding-bottom: 20px;
  }
  
  // 检测是否为全屏模式（通过路由判断）
  &.fullscreen {
    position: fixed;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    z-index: 9999;
    overflow-y: auto;
    overflow-x: hidden;
  }
  
  // 背景装饰
  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-image: 
      radial-gradient(circle at 20% 50%, rgba(0, 212, 170, 0.1) 0%, transparent 50%),
      radial-gradient(circle at 80% 20%, rgba(64, 158, 255, 0.1) 0%, transparent 50%),
      radial-gradient(circle at 40% 80%, rgba(103, 194, 58, 0.1) 0%, transparent 50%);
    pointer-events: none;
    animation: backgroundShift 20s ease-in-out infinite;
  }
  
  // 动态粒子效果
  &::after {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-image: 
      radial-gradient(2px 2px at 20px 30px, rgba(0, 212, 170, 0.3), transparent),
      radial-gradient(2px 2px at 40px 70px, rgba(64, 158, 255, 0.3), transparent),
      radial-gradient(1px 1px at 90px 40px, rgba(103, 194, 58, 0.3), transparent),
      radial-gradient(1px 1px at 130px 80px, rgba(0, 212, 170, 0.3), transparent),
      radial-gradient(2px 2px at 160px 30px, rgba(64, 158, 255, 0.3), transparent);
    background-repeat: repeat;
    background-size: 200px 100px;
    animation: particleFloat 15s linear infinite;
    pointer-events: none;
    opacity: 0.6;
  }
}

// 页面标题栏
.screen-header {
  height: 80px;
  background: rgba(12, 20, 38, 0.95);
  border-bottom: 2px solid #00d4aa;
  display: flex;
  align-items: center;
  padding: 0 30px;
  position: relative;
  z-index: 10;
  
  &::after {
    content: '';
    position: absolute;
    bottom: -2px;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, #00d4aa, transparent);
    animation: glow 2s ease-in-out infinite alternate;
  }
  
  .header-left, .header-right {
    flex: 1;
  }
  
  .header-center {
    flex: 2;
    text-align: center;
  }
  
  .logo-section {
    display: flex;
    align-items: center;
    gap: 15px;
    
    .logo-icon {
      font-size: 36px;
      background: linear-gradient(135deg, #00d4aa, #409eff);
      background-clip: text;
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      filter: drop-shadow(0 0 10px rgba(0, 212, 170, 0.5));
    }
    
    .logo-text {
      h1 {
        margin: 0;
        font-size: 24px;
        font-weight: 700;
        background: linear-gradient(135deg, #ffffff, #00d4aa);
        background-clip: text;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 0 20px rgba(0, 212, 170, 0.3);
      }
      
      p {
        margin: 0;
        font-size: 12px;
        color: #8892b0;
        font-weight: 300;
        letter-spacing: 1px;
      }
    }
  }
  
  .system-time {
    .date {
      font-size: 18px;
      font-weight: 600;
      color: #00d4aa;
      margin-bottom: 4px;
    }
    
    .time {
      font-size: 32px;
      font-weight: 700;
      color: #ffffff;
      font-family: 'Courier New', monospace;
      text-shadow: 0 0 20px rgba(255, 255, 255, 0.3);
    }
  }
  
  .weather-info {
    display: flex;
    align-items: center;
    gap: 12px;
    justify-content: flex-end;
    
    .weather-icon {
      font-size: 28px;
    }
    
    .weather-text {
      .temperature {
        font-size: 20px;
        font-weight: 600;
        color: #409eff;
      }
      
      .weather-desc {
        font-size: 12px;
        color: #8892b0;
      }
    }
  }
}

// 主要内容区域
.screen-content {
  display: grid;
  grid-template-columns: 350px 1fr 350px;
  grid-template-rows: 2fr auto;
  gap: 20px;
  width: 100%;
  padding: 20px;
  min-height: calc(100vh - 120px);
  
  .fullscreen & {
    min-height: calc(100vh - 120px);
    height: auto;
    padding-bottom: 40px;
  }
}

.left-panel, .right-panel {
  display: flex;
  flex-direction: column;
  gap: 20px;
  height: 100%;
  
  .fullscreen & {
    min-height: 0;
  }
}

.left-panel .stat-card:nth-child(2),
.right-panel .stat-card:nth-child(2) {
  flex: 1 1 0;
  display: flex;
  flex-direction: column;
}

.left-panel .stat-card:nth-child(2) .card-content {
  flex: 1 1 0;
  height: 100%;
  overflow: hidden;
  min-height: 0;
  max-height: unset;
  
  .fullscreen & {
    overflow-y: auto;
    max-height: 400px;
    padding-right: 12px;
  }
}

.right-panel .stat-card:nth-child(2) .card-content {
  flex: 1 1 0;
  height: 100%;
  overflow-y: auto;
  min-height: 0;
  max-height: unset;
}

.left-panel .stat-card:first-child,
.right-panel .stat-card:first-child {
  flex: none;
}

.left-panel .stat-card:last-child .card-content,
.right-panel .stat-card:last-child .card-content {
  flex: 1 1 0;
  min-height: 0;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

.center-panel {
  display: flex;
  justify-content: center;
  align-items: center;
}

.map-container {
  width: 100%;
  height: 100%;
  min-height: 700px;
  max-height: 800px;
  background: rgba(26, 35, 50, 0.8);
  border: 1px solid rgba(0, 212, 170, 0.3);
  border-radius: 12px;
  backdrop-filter: blur(10px);
  overflow: hidden;
  position: relative;
  display: flex;
  flex-direction: column;
  
  .fullscreen & {
    min-height: 600px;
    max-height: 700px;
  }
}

.bottom-panel {
  grid-column: 1 / -1;
  display: flex;
  gap: 20px;
  justify-content: center;
  align-items: stretch;
}

.bottom-panel .stat-card {
  flex: 1;
  max-width: none;
  min-height: 180px;
  max-height: 200px;
  display: flex;
  flex-direction: column;
  
  .card-content {
    flex: 1;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
}

// 统计卡片
.stat-card {
  background: rgba(26, 35, 50, 0.8);
  border: 1px solid rgba(0, 212, 170, 0.3);
  border-radius: 12px;
  backdrop-filter: blur(10px);
  position: relative;
  overflow: hidden;
  transition: all 0.3s ease;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(0, 212, 170, 0.2);
  }
  
  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(0, 212, 170, 0.6), transparent);
    animation: borderGlow 3s ease-in-out infinite;
  }
  
  &.alert-card {
    border-color: rgba(245, 108, 108, 0.3);
    
    &::before {
      background: linear-gradient(90deg, transparent, rgba(245, 108, 108, 0.6), transparent);
    }
  }
  
  .card-header {
    padding: 16px 20px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    display: flex;
    align-items: center;
    gap: 10px;
    
    .card-icon {
      font-size: 20px;
      
      &.warning {
        animation: pulse 2s ease-in-out infinite;
      }
    }
    
    h3 {
      margin: 0;
      font-size: 16px;
      font-weight: 600;
      color: #ffffff;
    }
  }
  
  .card-content {
    padding: 20px;
    
    &.scrollable {
      overflow-y: auto;
      max-height: 200px;
    }
  }
}

// 统计网格
.stat-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  
  &.compact {
    gap: 12px;
    
    .stat-item {
      padding: 12px 8px;
      
      .stat-value {
        font-size: 20px;
        margin-bottom: 2px;
      }
      
      .stat-label {
        font-size: 11px;
        margin-bottom: 2px;
      }
      
      .stat-trend {
        font-size: 9px;
        padding: 1px 4px;
      }
    }
  }
  
  .stat-item {
    text-align: center;
    padding: 16px;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 8px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    
    .stat-value {
      font-size: 24px;
      font-weight: 700;
      color: #00d4aa;
      margin-bottom: 4px;
      animation: numberPulse 2s ease-in-out infinite;
    }
    
    .stat-label {
      font-size: 12px;
      color: #8892b0;
      margin-bottom: 4px;
    }
    
    .stat-trend {
      font-size: 10px;
      padding: 2px 6px;
      border-radius: 4px;
      
      &.up {
        background: rgba(103, 194, 58, 0.2);
        color: #67c23a;
      }
      
      &.down {
        background: rgba(245, 108, 108, 0.2);
        color: #f56c6c;
      }
    }
  }
}

// 分类统计
.classification-stats {
  flex: 1;
  overflow: hidden;
  
  .fullscreen & {
    overflow-y: auto;
    max-height: 350px;
    padding-right: 8px;
  }
  
  .classification-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 16px;
    
    .fullscreen & {
      margin-bottom: 12px;
      padding: 8px 0;
    }
    
    .classification-info {
      display: flex;
      align-items: center;
      gap: 12px;
      
      .classification-icon {
        width: 40px;
        height: 40px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 18px;
        
        .fullscreen & {
          width: 35px;
          height: 35px;
          font-size: 16px;
        }
      }
      
      .classification-details {
        .classification-name {
          font-size: 14px;
          color: #ffffff;
          margin-bottom: 2px;
          
          .fullscreen & {
            font-size: 13px;
          }
        }
        
        .classification-count {
          font-size: 18px;
          font-weight: 600;
          color: #00d4aa;
          
          .fullscreen & {
            font-size: 16px;
          }
        }
      }
    }
    
    .classification-progress {
      flex: 1;
      margin-left: 20px;
      
      .fullscreen & {
        margin-right: 15px;
      }
      
      .progress-bar {
        height: 6px;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 3px;
        overflow: hidden;
        margin-bottom: 4px;
        
        &.small {
          height: 4px;
        }
        
        .fullscreen & {
          height: 5px;
          margin-bottom: 3px;
        }
        
        .progress-fill {
          height: 100%;
          border-radius: 3px;
          transition: width 0.3s ease;
          position: relative;
          overflow: hidden;
          
          &::after {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
            animation: progressShine 2s ease-in-out infinite;
          }
        }
      }
      
      .progress-text {
        font-size: 12px;
        color: #8892b0;
        text-align: right;
        
        &.small {
          font-size: 10px;
        }
        
        .fullscreen & {
          font-size: 11px;
          padding-right: 8px;
        }
      }
    }
  }
}

// 精细分类统计
.detailed-classification-stats {
  flex: 1;
  overflow-y: auto;
  max-height: 150px;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
  
  .detailed-classification-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 12px;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 6px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    
    .detailed-classification-info {
      flex: 1;
      
      .detailed-classification-name {
        font-size: 11px;
        color: #ffffff;
        margin-bottom: 2px;
        line-height: 1.3;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      
      .detailed-classification-count {
        font-size: 13px;
        font-weight: 600;
        color: #00d4aa;
      }
    }
    
    .detailed-classification-progress {
      flex: 0 0 80px;
      margin-left: 10px;
      
      .progress-bar {
        height: 4px;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 2px;
        overflow: hidden;
        margin-bottom: 2px;
        
        .progress-fill {
          height: 100%;
          border-radius: 2px;
          transition: width 0.3s ease;
          position: relative;
          overflow: hidden;
          
          &::after {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
            animation: progressShine 2s ease-in-out infinite;
          }
        }
      }
      
      .progress-text {
        font-size: 9px;
        color: #8892b0;
        text-align: right;
      }
    }
  }
}

// 报警列表
.alert-list {
  flex: 1;
  overflow-y: auto;
  max-height: none;
  
  &.compact {
    max-height: 200px;
    
    .alert-item {
      padding: 8px 10px;
      margin-bottom: 6px;
      
      .alert-time {
        font-size: 9px;
        margin-bottom: 2px;
      }
      
      .alert-message {
        font-size: 11px;
        margin-bottom: 1px;
        line-height: 1.3;
      }
      
      .alert-location {
        font-size: 10px;
      }
    }
  }
  
  .alert-item {
    padding: 12px;
    margin-bottom: 8px;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 6px;
    border-left: 3px solid;
    
    &.warning {
      border-left-color: #e6a23c;
    }
    
    &.info {
      border-left-color: #409eff;
    }
    
    &.error {
      border-left-color: #f56c6c;
    }
    
    .alert-time {
      font-size: 10px;
      color: #8892b0;
      margin-bottom: 4px;
    }
    
    .alert-message {
      font-size: 12px;
      color: #ffffff;
      margin-bottom: 2px;
    }
    
    .alert-location {
      font-size: 11px;
      color: #00d4aa;
    }
  }
}

// 中央地图区域
.center-panel {
  .map-container {
    
    .map-header {
      padding: 16px 20px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.1);
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      h3 {
        margin: 0;
        font-size: 16px;
        color: #ffffff;
      }
      
      .map-controls {
        display: flex;
        gap: 8px;
        
        .control-btn {
          padding: 6px 12px;
          background: rgba(0, 212, 170, 0.2);
          border: 1px solid rgba(0, 212, 170, 0.4);
          border-radius: 6px;
          color: #00d4aa;
          font-size: 12px;
          cursor: pointer;
          transition: all 0.3s ease;
          
          &:hover {
            background: rgba(0, 212, 170, 0.3);
            transform: translateY(-1px);
          }
          
          span {
            margin-right: 4px;
          }
        }
      }
    }
    
    .map-wrapper {
      flex: 1;
      background: linear-gradient(135deg, #1a2332 0%, #0c1426 100%);
      position: relative;
      
      // 地图组件容器
      display: flex;
      align-items: center;
      justify-content: center;
    }
    
    .map-legend {
      position: absolute;
      bottom: 16px;
      right: 16px;
      background: rgba(12, 20, 38, 0.9);
      padding: 12px;
      border-radius: 6px;
      display: flex;
      gap: 16px;
      
      .legend-item {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 12px;
        color: #8892b0;
        
        .legend-dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
        }
      }
    }
  }
}

// 设备列表
.device-list {
  flex: 1;
  overflow-y: auto;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  
  .device-item {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: flex-start;
    padding: 8px;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 6px;
    border-left: 3px solid;
    
    &.online {
      border-left-color: #67c23a;
    }
    
    &.offline {
      border-left-color: #f56c6c;
    }
    
    &.warning {
      border-left-color: #e6a23c;
    }
    
    .device-info {
      width: 100%;
      
      .device-name {
        font-size: 12px;
        color: #ffffff;
        margin-bottom: 2px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        line-height: 1.3;
        
        .location-icon {
          color: #409eff;
          opacity: 0.7;
          transition: all 0.3s ease;
          cursor: pointer;
          
          &:hover {
            opacity: 1;
            transform: scale(1.1);
            color: #67c23a;
          }
        }
      }
      
      .device-location {
        font-size: 10px;
        color: #8892b0;
        margin-bottom: 4px;
        line-height: 1.2;
      }
      
      .device-meta {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-top: 4px;
        
        .detection-count {
          font-size: 9px;
          font-weight: 500;
        }
        
        .device-status {
          display: flex;
          align-items: center;
          gap: 4px;
          
          .status-dot {
            width: 6px;
            height: 6px;
            border-radius: 50%;
            
            &.online {
              background: #67c23a;
            }
            
            &.offline {
              background: #f56c6c;
            }
            
            &.warning {
              background: #e6a23c;
            }
          }
          
          .status-text {
            font-size: 10px;
            color: #8892b0;
          }
        }
      }
    }
  }
}

// 图表容器
.chart-container {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.fullscreen .chart-container {
  max-height: 150px;
}

// 性能指标
.performance-metrics {
  .metric-item {
    margin-bottom: 16px;
    
    .metric-label {
      font-size: 12px;
      color: #8892b0;
      margin-bottom: 6px;
    }
    
    .metric-progress {
      display: flex;
      align-items: center;
      gap: 12px;
      
      .progress-bar {
        flex: 1;
        height: 6px;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 3px;
        overflow: hidden;
        
        .progress-fill {
          height: 100%;
          border-radius: 3px;
          transition: width 0.3s ease;
        }
      }
      
      .metric-value {
        font-size: 12px;
        color: #ffffff;
        min-width: 40px;
        text-align: right;
      }
    }
  }
}

// 底部状态栏
.screen-footer {
  height: 40px;
  background: rgba(12, 20, 38, 0.95);
  border-top: 1px solid rgba(0, 212, 170, 0.3);
  display: flex;
  align-items: center;
  padding: 0 30px;
  font-size: 12px;
  
  .fullscreen & {
    position: relative;
    margin-top: 20px;
  }
  
  .footer-left, .footer-right {
    flex: 1;
    display: flex;
    align-items: center;
    gap: 20px;
  }
  
  .footer-center {
    flex: 1;
    text-align: center;
    color: #8892b0;
  }
  
  .footer-right {
    justify-content: flex-end;
  }
  
  .status-item {
    display: flex;
    align-items: center;
    gap: 6px;
    color: #8892b0;
    
    .status-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      
      &.online {
        background: #67c23a;
      }
    }
  }
  
  .refresh-btn {
    display: flex;
    align-items: center;
    gap: 4px;
    cursor: pointer;
    color: #00d4aa;
    transition: color 0.3s ease;
    
    &:hover {
      color: #ffffff;
    }
    
    .refresh-icon {
      &.spinning {
        animation: spin 1s linear infinite;
      }
    }
  }
}

// 空状态样式
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 20px;
  color: #8892b0;
  text-align: center;
  
  .empty-icon {
    font-size: 32px;
    margin-bottom: 8px;
    opacity: 0.6;
  }
  
  .empty-text {
    font-size: 14px;
    font-weight: 400;
    opacity: 0.8;
  }
}

// 动画效果
@keyframes glow {
  from {
    box-shadow: 0 0 5px rgba(0, 212, 170, 0.5);
  }
  to {
    box-shadow: 0 0 20px rgba(0, 212, 170, 0.8);
  }
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

@keyframes progressShine {
  0% {
    transform: translateX(-100%);
  }
  100% {
    transform: translateX(100%);
  }
}

@keyframes backgroundShift {
  0% {
    filter: hue-rotate(0deg);
  }
  100% {
    filter: hue-rotate(360deg);
  }
}

@keyframes particleFloat {
  0% {
    background-position: 0 0, 0 0, 0 0, 0 0, 0 0;
  }
  100% {
    background-position: 200px 100px, 200px 100px, 200px 100px, 200px 100px, 200px 100px;
  }
}

@keyframes borderGlow {
  0% {
    box-shadow: 0 0 8px 0 #00d4aa;
  }
  50% {
    box-shadow: 0 0 24px 4px #00d4aa;
  }
  100% {
    box-shadow: 0 0 8px 0 #00d4aa;
  }
}

@keyframes numberPulse {
  0%, 100% {
    text-shadow: 0 0 8px #00d4aa, 0 0 2px #fff;
    color: #00d4aa;
  }
  50% {
    text-shadow: 0 0 24px #00d4aa, 0 0 8px #fff;
    color: #fff;
  }
}

// 滚动条样式
::-webkit-scrollbar {
  width: 6px;
}

::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 3px;
}

::-webkit-scrollbar-thumb {
  background: rgba(0, 212, 170, 0.5);
  border-radius: 3px;
  
  &:hover {
    background: rgba(0, 212, 170, 0.7);
  }
}

// 响应式设计
@media (max-width: 1600px) {
  .screen-content {
    grid-template-columns: 300px 1fr 300px;
  }
}

@media (max-width: 1200px) {
  .screen-content {
    grid-template-columns: 280px 1fr 280px;
    gap: 15px;
    padding: 15px;
  }
  
  .stat-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }
  
  .screen-header {
    padding: 0 20px;
    
    .logo-text h1 {
      font-size: 20px;
    }
    
    .system-time .time {
      font-size: 28px;
    }
  }
}

@media (max-width: 1024px) {
  .screen-content {
    grid-template-columns: 1fr;
    grid-template-rows: auto auto auto;
    gap: 20px;
  }
  
  .left-panel, .right-panel {
    flex-direction: row;
    gap: 20px;
    overflow-x: auto;
    
    .stat-card {
      min-width: 300px;
      flex-shrink: 0;
    }
  }
  
  .center-panel {
    order: -1; // 让地图显示在最上面
  }
}

@media (max-width: 768px) {
  .screen-header {
    flex-direction: column;
    height: auto;
    padding: 15px;
    gap: 10px;
    
    .header-left, .header-center, .header-right {
      flex: none;
    }
    
    .logo-section {
      justify-content: center;
    }
    
    .weather-info {
      justify-content: center;
    }
  }
  
  .screen-content {
    padding: 10px;
    gap: 15px;
  }
  
  .left-panel, .right-panel {
    flex-direction: column;
    
    .stat-card {
      min-width: unset;
    }
  }
  
  .stat-grid {
    grid-template-columns: 1fr 1fr;
  }
  
  .map-controls {
    flex-direction: column;
    gap: 5px;
    
    .control-btn {
      font-size: 10px;
      padding: 4px 8px;
    }
  }
}
</style>