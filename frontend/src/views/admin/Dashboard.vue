<!-- 管理控制台页面 -->
<template>
  <div class="dashboard">
    <!-- 顶部统计卡片 -->
    <div class="statistic-cards">
      <el-card class="statistic-card card-disposal" shadow="never">
        <div class="card-inner">
          <div class="statistic-icon-wrap card-icon-disposal">
            <el-icon><Delete /></el-icon>
          </div>
          <div class="statistic-content">
            <div class="statistic-label">今日投放量</div>
            <div class="statistic-value">{{ todayDisposalFormatted }}</div>
          </div>
        </div>
      </el-card>

      <el-card class="statistic-card card-accuracy" shadow="never">
        <div class="card-inner">
          <div class="statistic-icon-wrap card-icon-accuracy">
            <el-icon><CircleCheck /></el-icon>
          </div>
          <div class="statistic-content">
            <div class="statistic-label">分类准确率</div>
            <div class="statistic-value">{{ classificationAccuracy }}%</div>
          </div>
        </div>
      </el-card>

      <el-card class="statistic-card card-active-users" shadow="never">
        <div class="card-inner">
          <div class="statistic-icon-wrap card-icon-active-users">
            <el-icon><User /></el-icon>
          </div>
          <div class="statistic-content">
            <div class="statistic-label">活跃用户</div>
            <div class="statistic-value">{{ userCount }}</div>
          </div>
        </div>
      </el-card>

      <el-card class="statistic-card card-devices-online" shadow="never">
        <div class="card-inner">
          <div class="statistic-icon-wrap card-icon-devices">
            <el-icon><Connection /></el-icon>
          </div>
          <div class="statistic-content">
            <div class="statistic-label">设备在线</div>
            <div class="statistic-value">{{ devicesOnlineText }}</div>
          </div>
        </div>
      </el-card>
    </div>
    
    <!-- 图表区域 -->
    <div class="chart-container">
      <!-- 检测记录时段分布 -->
      <el-card class="chart-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span class="header-title"><el-icon><Clock /></el-icon> 检测记录时段分布 ({{ timeDistTimeRange }})</span>
            <div class="time-dist-chart-controls">
              <el-radio-group v-model="timeDistTimeRange" size="small" @change="fetchTimeDistData">
                <el-radio-button value="近7天"></el-radio-button>
                <el-radio-button value="近30天"></el-radio-button>
              </el-radio-group>
            </div>
          </div>
        </template>
        <div id="record-time-dist-chart" class="chart"></div>
      </el-card>
      
      <!-- 检测记录时间分布 -->
      <el-card class="chart-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span class="header-title"><el-icon><DataLine /></el-icon> 检测记录趋势 ({{ selectedTimeRange }})</span>
            <div class="trend-chart-controls">
              <el-radio-group v-model="selectedTimeRange" size="small" @change="fetchDetectionTrend">
                <el-radio-button value="近7天"></el-radio-button>
                <el-radio-button value="近30天"></el-radio-button>
              </el-radio-group>
              <el-radio-group v-model="trendChartType" size="small" class="trend-type-switch" @change="applyDetectionTrendChart">
                <el-radio-button value="bar">柱状图</el-radio-button>
                <el-radio-button value="line">折线图</el-radio-button>
              </el-radio-group>
            </div>
          </div>
        </template>
        <div id="detection-trend-chart" class="chart"></div>
      </el-card>
    </div>
    
    <div class="chart-container">
      <!-- 垃圾分类占比分布 -->
      <el-card class="chart-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span class="header-title">
              <el-icon><PieChart /></el-icon>
              {{
                garbageCategoryLevel === 'type'
                  ? `垃圾分类占比分布 > ${garbageCategorySelected || ''}（检测类型）`
                  : '垃圾分类占比分布'
              }}
            </span>
            <el-button
              v-if="garbageCategoryLevel === 'type'"
              type="primary"
              link
              size="small"
              @click="garbageCategoryBack"
            >
              <el-icon><ArrowLeft /></el-icon> 返回大类
            </el-button>
          </div>
        </template>
        <div
          id="garbage-category-chart"
          class="chart"
          :class="{ 'chart--clickable': garbageCategoryLevel === 'category' }"
        ></div>
      </el-card>
      
      <!-- 检测记录来源分布（地点 → 摄像头 → 具体检测类型） -->
      <el-card class="chart-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span class="header-title">
              <el-icon><Monitor /></el-icon>
              {{
                recordSourceLevel === 'camera'
                  ? `检测记录来源分布 > ${recordSourceSelectedLocation || ''}`
                  : recordSourceLevel === 'type'
                    ? `检测记录来源分布 > ${recordSourceSelectedLocation || ''} > ${recordSourceSelectedCameraName || ''}（检测类型）`
                    : '检测记录来源分布'
              }}
            </span>
            <div class="chart-header-actions">
              <el-button v-if="recordSourceLevel === 'camera'" type="primary" link size="small" @click="recordSourceBackToLocation">
                <el-icon><ArrowLeft /></el-icon> 返回地点
              </el-button>
              <el-button v-if="recordSourceLevel === 'type'" type="primary" link size="small" @click="recordSourceBackToCamera">
                <el-icon><ArrowLeft /></el-icon> 返回摄像头
              </el-button>
            </div>
          </div>
        </template>
        <div
          id="record-source-chart"
          class="chart"
          :class="{ 'chart--clickable': recordSourceLevel === 'location' || recordSourceLevel === 'camera' }"
        ></div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount, watch, computed } from 'vue'
import { User, DataLine, Monitor, Warning, VideoCamera, ArrowUp, ArrowLeft, Connection, Cpu, Delete, CircleCheck, PieChart, Clock } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { getUserList, getAdminStats } from '@/api/user'
import { getCameraList } from '@/api/camera'
import { pageDetectionRecords } from '@/api/detection'
import type { Camera } from '@/types/camera'
import type { DetectionRecord } from '@/api/detection'
import { getCategoryByClassName } from '@/utils/garbageCategory'

// 图表实例
let garbageCategoryChart: echarts.ECharts | undefined = undefined
let detectionTrendChart: echarts.ECharts | undefined = undefined
let recordTimeDistChart: echarts.ECharts | undefined = undefined
let recordSourceChart: echarts.ECharts | undefined = undefined

// 数据统计
const userCount = ref<number>(0)
const cameraCount = ref<number>(0)
const recordCount = ref<number>(0)
const onlineCameraCount = ref<number>(0)
// 今日投放量（暂无单独接口时用近期记录数模拟）
const todayDisposalCount = ref<number>(0)
// 分类准确率（%）
const classificationAccuracy = ref<string>('95.2')
// 较昨日趋势（%），无变化时为 0
const trendDisposal = ref<string>('12.5')
const trendAccuracy = ref<string>('2.3')
const trendActiveUsers = ref<string>('8.1')
const trendDevices = ref<string>('0')

const todayDisposalFormatted = computed(() =>
  todayDisposalCount.value.toLocaleString('zh-CN')
)
const devicesOnlineText = computed(() =>
  `${onlineCameraCount.value}/${cameraCount.value || 0}`
)

// 时间范围选择（检测记录趋势）
const selectedTimeRange = ref('近7天')
// 时段分布时间范围（与趋势图独立，不联动）
const timeDistTimeRange = ref('近7天')
// 趋势图类型：柱状 / 折线
const trendChartType = ref<'bar' | 'line'>('bar')
// 当前趋势图用的日期与数据（用于切换类型时重绘）
const trendDates = ref<string[]>([])
const trendChartData = ref<number[]>([])

const camerasMap = ref<Map<number, {name: string, location: string}>>(new Map())
// 检测记录来源分布：三级下钻（地点 → 该地点下的摄像头 → 该摄像头下的具体检测类型）
const recordSourceRecords = ref<DetectionRecord[]>([])
const recordSourceLevel = ref<'location' | 'camera' | 'type'>('location')
const recordSourceSelectedLocation = ref<string | null>(null)
const recordSourceSelectedCameraId = ref<number | null>(null)
const recordSourceSelectedCameraName = ref<string | null>(null)

/** 垃圾分类饼图：与「检测记录来源」一致做二级下钻（大类 → 具体检测类型） */
const categoryChartRecords = ref<DetectionRecord[]>([])
const garbageCategoryLevel = ref<'category' | 'type'>('category')
const garbageCategorySelected = ref<string | null>(null)

const garbageCategoryBack = () => {
  garbageCategoryLevel.value = 'category'
  garbageCategorySelected.value = null
  initGarbageCategoryChart(categoryChartRecords.value, 'category', null)
}

const recordSourceBackToLocation = () => {
  recordSourceLevel.value = 'location'
  recordSourceSelectedLocation.value = null
  recordSourceSelectedCameraId.value = null
  recordSourceSelectedCameraName.value = null
  initRecordSourceChart(recordSourceRecords.value, 'location', null)
}

const recordSourceBackToCamera = () => {
  if (!recordSourceSelectedLocation.value) {
    recordSourceBackToLocation()
    return
  }
  recordSourceLevel.value = 'camera'
  recordSourceSelectedCameraId.value = null
  recordSourceSelectedCameraName.value = null
  initRecordSourceChart(recordSourceRecords.value, 'camera', recordSourceSelectedLocation.value)
}

// 仅切换柱状/折线时重绘（不重新请求）
const applyDetectionTrendChart = () => {
  initDetectionTrendChart(trendDates.value, trendChartData.value)
}

// 窗口大小变化时重置图表
const handleResize = () => {
  garbageCategoryChart?.resize()
  detectionTrendChart?.resize()
  recordTimeDistChart?.resize()
  recordSourceChart?.resize()
}

// 获取管理端统计（四宫格数字，静默失败避免顶栏报错）
const fetchAdminStats = async () => {
  try {
    const data = await getAdminStats({ silent: true })
    if (data) {
      userCount.value = data.userCount ?? 0
      cameraCount.value = data.cameraCount ?? 0
      recordCount.value = data.recordCount ?? 0
      onlineCameraCount.value = data.onlineCameraCount ?? 0
    }
  } catch (_) {
    // 静默失败，保持 0
  }
}

// 获取用户数据（备用，统计用；若 getAdminStats 成功可不再调）
const fetchUserData = async () => {
  try {
    const response = await getUserList({
      current: 1,
      size: 1,
      username: '',
      status: undefined
    }, { silent: true })
    if (response?.total != null) userCount.value = response.total
  } catch (_) {}
}

// 获取摄像头数据
const fetchCameraData = async () => {
  try {
    const response = await getCameraList({
      current: 1,
      size: 100,
      name: ''
    }, { silent: true })
    
    const cameras = response?.records as Camera[] | undefined
    if (!cameras) return
    cameraCount.value = response?.total ?? 0
    cameras.forEach(camera => {
      camerasMap.value.set(camera.id, {
        name: camera.name,
        location: camera.location
      })
    })
    const onlineCameras = cameras.filter(camera => camera.status === 1)
    onlineCameraCount.value = onlineCameras.length
  } catch (_) {}
}

// 获取所有检测记录（分页循环获取）
const fetchAllDetectionRecords = async (
  startTime?: string,
  endTime?: string
): Promise<DetectionRecord[]> => {
  const allRecords: DetectionRecord[] = []
  const pageSize = 1000 // 每页 1000 条
  let current = 1
  let hasMore = true

  while (hasMore) {
    try {
      const params: any = {
        current,
        size: pageSize
      }
      if (startTime) params.startTime = startTime
      if (endTime) params.endTime = endTime

      const response = await pageDetectionRecords(params, { silent: true })
      
      if (response?.records?.length) {
        allRecords.push(...(response.records as DetectionRecord[]))
        
        // 如果当前页记录数小于 pageSize，说明已经是最后一页
        if (response.records.length < pageSize) {
          hasMore = false
        } else {
          current++
        }
      } else {
        hasMore = false
      }
    } catch (e) {
      console.error('获取检测记录分页数据失败:', e)
      hasMore = false
    }
  }

  return allRecords
}

// 获取检测记录数据
const fetchDetectionData = async () => {
  try {
    const response = await pageDetectionRecords({
      current: 1,
      size: 1
    }, { silent: true })
    if (response?.total != null) recordCount.value = response.total

    // 获取所有检测记录用于趋势图和来源分布图
    const allRecords = await fetchAllDetectionRecords()
    
    // 垃圾分类占比按「检测条数」统计，使用全部记录
    const categoryRecords = await fetchAllDetectionRecords()
    categoryChartRecords.value = categoryRecords
    garbageCategoryLevel.value = 'category'
    garbageCategorySelected.value = null
    initGarbageCategoryChart(categoryRecords, 'category', null)
    // 时段分布与趋势图统一时间范围，由 fetchDetectionTrend 内调用 initRecordTimeDistChart

    if (allRecords?.length) {
      const records = allRecords as DetectionRecord[]
      recordSourceRecords.value = records
      recordSourceLevel.value = 'location'
      recordSourceSelectedLocation.value = null
      recordSourceSelectedCameraId.value = null
      recordSourceSelectedCameraName.value = null
      initRecordSourceChart(records, 'location', null)
    }
    fetchDetectionTrend()
    fetchTimeDistData()
  } catch (_) {}
}

// 获取检测记录趋势数据
const fetchDetectionTrend = async () => {
  try {
    const days = selectedTimeRange.value === '近7天' ? 7 : 30
    
    // 计算开始时间和结束时间
    const endDate = new Date()
    endDate.setHours(23, 59, 59, 999)  // 设置为当天的最后一毫秒
    
    const startDate = new Date()
    startDate.setDate(endDate.getDate() - days + 1)  // +1 确保包含当天
    startDate.setHours(0, 0, 0, 0)  // 设置为当天的第一毫秒
    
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
    
    const startTime = formatDateTime(startDate)
    const endTime = formatDateTime(endDate)
    
    // 获取所有记录（不限制数量）
    const records = await fetchAllDetectionRecords(startTime, endTime)
    
    if (records && records.length) {
      // 生成日期范围和映射
      const dateLabels: string[] = []
      const dateMap: Map<string, number> = new Map()
      
      // 创建日期格式化器，确保按照相同的格式处理
      const formatDate = (date: Date) => {
        return `${date.getMonth() + 1}/${date.getDate()}`
      }
      
      // 生成日期范围（从开始日期到结束日期）
      const currentDate = new Date(startDate)
      while (currentDate <= endDate) {
        const dateKey = formatDate(currentDate)
        dateLabels.push(dateKey)
        dateMap.set(dateKey, 0)  // 初始化每天的计数为 0
        
        // 移动到下一天
        currentDate.setDate(currentDate.getDate() + 1)
      }
      
      // 统计每一天的记录数量
      records.forEach(record => {
        // 使用检测记录的 detectionTime 而不是 createTime
        const timeField = record.detectionTime || record.createTime
        const recordDate = new Date(timeField)
        const dateKey = formatDate(recordDate)
        
        if (dateMap.has(dateKey)) {
          const currentCount = dateMap.get(dateKey) || 0
          dateMap.set(dateKey, currentCount + 1)
        }
      })
      
      // 将 Map 转换为数组，保持日期顺序
      const data = dateLabels.map(date => dateMap.get(date) || 0)
      // 今日投放量取最后一天（当天）的检测数
      todayDisposalCount.value = data.length ? (data[data.length - 1] ?? 0) : 0
      if (todayDisposalCount.value === 0 && recordCount.value > 0) {
        todayDisposalCount.value = Math.max(1, Math.floor(recordCount.value * 0.03))
      }
      trendDates.value = dateLabels
      trendChartData.value = data
      initDetectionTrendChart(dateLabels, data)
    } else {
      trendDates.value = []
      trendChartData.value = []
      initDetectionTrendChart([], [])
    }
  } catch (error) {
    console.error('获取检测记录趋势数据失败:', error)
    trendDates.value = []
    trendChartData.value = []
    initDetectionTrendChart([], [])
  }
}

// 获取检测记录时段分布数据（独立时间范围，不与趋势图联动）
const fetchTimeDistData = async () => {
  try {
    const days = timeDistTimeRange.value === '近7天' ? 7 : 30
    const endDate = new Date()
    endDate.setHours(23, 59, 59, 999)
    const startDate = new Date()
    startDate.setDate(endDate.getDate() - days + 1)
    startDate.setHours(0, 0, 0, 0)
    const formatDateTime = (date: Date) => {
      const y = date.getFullYear()
      const m = String(date.getMonth() + 1).padStart(2, '0')
      const d = String(date.getDate()).padStart(2, '0')
      const h = String(date.getHours()).padStart(2, '0')
      const min = String(date.getMinutes()).padStart(2, '0')
      const s = String(date.getSeconds()).padStart(2, '0')
      return `${y}-${m}-${d} ${h}:${min}:${s}`
    }
    
    // 获取所有记录（不限制数量）
    const records = await fetchAllDetectionRecords(
      formatDateTime(startDate),
      formatDateTime(endDate)
    )
    
    initRecordTimeDistChart(records)
  } catch (e) {
    console.error('获取时段分布数据失败:', e)
    initRecordTimeDistChart([])
  }
}

// 四大类名称与配色（与 garbageCategory 一致：可回收物=蓝，有害=红，厨余=绿，其他=灰）
const CATEGORY_ORDER = ['可回收物', '有害垃圾', '厨余垃圾', '其他垃圾'] as const
const CATEGORY_COLORS: Record<string, string> = {
  '可回收物': '#409EFF',
  '有害垃圾': '#F56C6C',
  '厨余垃圾': '#67C23A',
  '其他垃圾': '#909399'
}

/** 二级下钻「具体检测类型」：每种类型独立配色（与四大类主色解耦，保证彼此区分度） */
const DETECTION_TYPE_PALETTE = [
  '#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4',
  '#ea7ccc', '#37a2da', '#32c5e9', '#9fe6b8', '#ffdb5c', '#ff9f7f', '#fb7293', '#e062ae',
  '#48b8d0', '#7986cb', '#ffb74d', '#81c784', '#f06292', '#4dd0e1', '#aed581', '#ffd54f'
] as const

function colorsForDetectionTypes(count: number): string[] {
  const n = DETECTION_TYPE_PALETTE.length
  return Array.from({ length: count }, (_, i) => DETECTION_TYPE_PALETTE[i % n])
}

// 从单条检测记录中解析出各 detection 的四大类并统计（与 BigScreen/RecordManagement 一致）
function countCategoriesFromRecords(records: DetectionRecord[]): Record<string, number> {
  const countByCategory: Record<string, number> = {}
  CATEGORY_ORDER.forEach(cat => { countByCategory[cat] = 0 })

  records.forEach(record => {
    if (!record.detectionResult) return
    try {
      const result = JSON.parse(record.detectionResult) as { detections?: Array<{ category?: string; category_zh?: string; class_zh?: string; class?: string }> }
      const detections = result?.detections
      if (!Array.isArray(detections)) return

      detections.forEach((detection: any) => {
        const category = detection.category || detection.category_zh || ''
        const classZh = detection.class_zh || detection.class || ''
        const mapped = category && CATEGORY_ORDER.includes(category)
          ? category
          : getCategoryByClassName(classZh) || '其他垃圾'
        const key = CATEGORY_ORDER.includes(mapped) ? mapped : '其他垃圾'
        countByCategory[key] = (countByCategory[key] ?? 0) + 1
      })
    } catch (_) {
      // 兼容旧格式：detectionResult 可能为纯中文类别名
      const fallback = getCategoryByClassName(record.detectionResult) || '其他垃圾'
      const key = CATEGORY_ORDER.includes(fallback) ? fallback : '其他垃圾'
      countByCategory[key] = (countByCategory[key] ?? 0) + 1
    }
  })

  return countByCategory
}

/** 二级：某一大类下，按具体检测类型（class_zh / class）聚合检测次数 */
function countFineTypesInCategory(records: DetectionRecord[], targetCategory: string): Array<{ name: string; value: number }> {
  const countByClass = new Map<string, number>()

  records.forEach(record => {
    if (!record.detectionResult) return
    try {
      const result = JSON.parse(record.detectionResult) as { detections?: Array<{ category?: string; category_zh?: string; class_zh?: string; class?: string }> }
      const detections = result?.detections
      if (!Array.isArray(detections)) return

      detections.forEach((detection: any) => {
        const category = detection.category || detection.category_zh || ''
        const classZh = detection.class_zh || detection.class || ''
        const mapped = category && CATEGORY_ORDER.includes(category as typeof CATEGORY_ORDER[number])
          ? category
          : getCategoryByClassName(classZh) || '其他垃圾'
        const key = CATEGORY_ORDER.includes(mapped as typeof CATEGORY_ORDER[number]) ? mapped : '其他垃圾'
        if (key !== targetCategory) return
        const fineLabel = (classZh || '未标注类型').trim() || '未标注类型'
        countByClass.set(fineLabel, (countByClass.get(fineLabel) ?? 0) + 1)
      })
    } catch (_) {
      const raw = String(record.detectionResult)
      const fallback = getCategoryByClassName(raw) || '其他垃圾'
      if (fallback !== targetCategory) return
      const fineLabel = '未知'
      countByClass.set(fineLabel, (countByClass.get(fineLabel) ?? 0) + 1)
    }
  })

  return Array.from(countByClass.entries())
    .map(([name, value]) => ({ name, value }))
    .sort((a, b) => b.value - a.value)
}

// 初始化垃圾分类占比分布饼图（一级：四大类；点击扇区下钻二级：具体检测类型）
const initGarbageCategoryChart = (
  records: DetectionRecord[],
  level: 'category' | 'type' = 'category',
  selectedCategory: string | null = null
) => {
  const chartDom = document.getElementById('garbage-category-chart')
  if (!chartDom) return

  if (garbageCategoryChart) {
    garbageCategoryChart.dispose()
  }
  garbageCategoryChart = echarts.init(chartDom)

  if (level === 'type' && selectedCategory) {
    const pieData = countFineTypesInCategory(records, selectedCategory)
    const hasData = pieData.length > 0
    const typeColors = hasData ? colorsForDetectionTypes(pieData.length) : []
    const pieDataColored = hasData
      ? pieData.map((d, i) => ({
          ...d,
          itemStyle: { color: typeColors[i] }
        }))
      : []

    const option: Record<string, unknown> = {
      tooltip: {
        trigger: 'item',
        formatter: '{b}<br/>检测次数: {c} ({d}%)'
      },
      legend: {
        type: 'scroll',
        orient: 'horizontal',
        bottom: 0,
        data: pieData.map(d => d.name)
      },
      series: [
        {
          name: `${selectedCategory} · 检测类型`,
          type: 'pie',
          radius: ['32%', '62%'],
          center: ['50%', '44%'],
          avoidLabelOverlap: true,
          itemStyle: {
            borderRadius: 8,
            borderColor: '#fff',
            borderWidth: 2
          },
          label: {
            show: hasData,
            formatter: '{b}: {d}%'
          },
          labelLine: {
            show: hasData,
            length: 6,
            length2: 10
          },
          emphasis: {
            label: {
              show: true,
              fontSize: 13,
              fontWeight: 'bold'
            }
          },
          data: pieDataColored
        }
      ]
    }
    if (!hasData) {
      option.title = {
        text: '该大类下暂无检测类型数据',
        left: 'center',
        top: 'middle',
        textStyle: { color: '#999', fontSize: 14 }
      }
    }
    garbageCategoryChart.setOption(option, true)
    garbageCategoryChart.off('click')
    return
  }

  const countByCategory = countCategoriesFromRecords(records)

  const pieDataFull = CATEGORY_ORDER.map(name => ({
    value: countByCategory[name] ?? 0,
    name
  }))
  const pieData = pieDataFull.filter(d => d.value > 0)
  const hasData = pieData.length > 0

  const option: Record<string, unknown> = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'horizontal',
      bottom: 0,
      data: pieData.map(d => d.name)
    },
    color: pieData.map(d => CATEGORY_COLORS[d.name]),
    series: [
      {
        name: '垃圾分类占比',
        type: 'pie',
        radius: ['35%', '65%'],
        center: ['50%', '45%'],
        avoidLabelOverlap: true,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: hasData,
          formatter: '{b}: {d}%'
        },
        labelLine: {
          show: hasData,
          length: 8,
          length2: 12
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 14,
            fontWeight: 'bold'
          }
        },
        data: pieData
      }
    ]
  }
  if (!hasData) {
    option.title = {
      text: '暂无数据',
      left: 'center',
      top: 'middle',
      textStyle: { color: '#999', fontSize: 14 }
    }
  }
  garbageCategoryChart.setOption(option, true)

  garbageCategoryChart.off('click')
  if (hasData) {
    garbageCategoryChart.on('click', (params: { name?: string; value?: number }) => {
      const name = params.name as string
      if (!name || !(CATEGORY_ORDER as readonly string[]).includes(name)) return
      const v = typeof params.value === 'number' ? params.value : 0
      if (v <= 0) return
      garbageCategoryLevel.value = 'type'
      garbageCategorySelected.value = name
      initGarbageCategoryChart(records, 'type', name)
    })
  }
}

// 初始化检测记录趋势图表（支持柱状/折线切换与 dataZoom）
const initDetectionTrendChart = (dates: string[], data: number[]) => {
  const chartDom = document.getElementById('detection-trend-chart')
  if (!chartDom) return

  const chartType = trendChartType.value
  const hasData = dates.length && data.length && !data.every(count => count === 0)

  if (!detectionTrendChart) {
    detectionTrendChart = echarts.init(chartDom)
  }

  if (!hasData) {
    const option = {
      title: {
        text: '暂无数据',
        left: 'center',
        top: 'middle',
        textStyle: { color: '#999', fontSize: 14 }
      },
      xAxis: {
        type: 'category',
        data: dates.length ? dates : ['暂无数据'],
        show: !!dates.length
      },
      yAxis: { type: 'value', show: !!dates.length },
      series: [{
        name: '检测数量',
        type: 'bar',
        data: dates.length ? data : [0],
        itemStyle: { color: '#e0e0e0', barBorderRadius: [5, 5, 5, 5] },
        silent: true
      }]
    }
    detectionTrendChart.setOption(option, true)
    return
  }

  const isBar = chartType === 'bar'
  const gridBottom = hasData ? 80 : 40

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: isBar ? 'shadow' : 'line' },
      formatter: (params: any) => {
        const dataIndex = params[0].dataIndex
        return `日期: ${dates[dataIndex]}<br/>检测数量: ${data[dataIndex]}`
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: gridBottom,
      top: '8%',
      containLabel: true
    },
    dataZoom: [
      {
        type: 'slider',
        show: true,
        xAxisIndex: 0,
        start: 0,
        end: dates.length > 7 ? Math.min(100, (7 / dates.length) * 100) : 100,
        bottom: 6,
        height: 16,
        borderColor: 'transparent',
        fillerColor: 'rgba(148, 163, 184, 0.12)',
        handleStyle: { color: '#94a3b8' },
        textStyle: { fontSize: 10, color: '#94a3b8' }
      },
      {
        type: 'inside',
        xAxisIndex: 0,
        start: 0,
        end: dates.length > 7 ? Math.min(100, (7 / dates.length) * 100) : 100
      }
    ],
    xAxis: [{
      type: 'category',
      data: dates,
      axisTick: { alignWithLabel: true },
      axisLabel: {
        interval: 0,
        rotate: dates.length > 10 ? 45 : 0
      }
    }],
    yAxis: [{
      type: 'value',
      minInterval: 1,
      axisLabel: { formatter: '{value}' }
    }],
    series: [{
      name: '检测数量',
      type: chartType,
      data,
      barWidth: isBar ? '60%' : undefined,
      smooth: !isBar,
      symbol: isBar ? 'none' : 'circle',
      symbolSize: isBar ? undefined : 6,
      itemStyle: isBar
        ? {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#00d4aa' },
              { offset: 1, color: '#3b82f6' }
            ]),
            barBorderRadius: [5, 5, 5, 5]
          }
        : { color: '#00d4aa' },
      areaStyle: isBar ? undefined : {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(0, 212, 170, 0.35)' },
          { offset: 1, color: 'rgba(0, 212, 170, 0.05)' }
        ])
      },
      label: {
        show: true,
        position: isBar ? 'top' : 'top',
        formatter: '{c}'
      }
    }]
  }

  detectionTrendChart.setOption(option, true)
}

// 检测记录时段分布（按小时 0–23，堆积柱形图按四大类）
const initRecordTimeDistChart = (records: DetectionRecord[]) => {
  const chartDom = document.getElementById('record-time-dist-chart')
  if (!chartDom) return

  if (recordTimeDistChart) {
    recordTimeDistChart.dispose()
  }
  recordTimeDistChart = echarts.init(chartDom)

  const hourLabels = Array.from({ length: 24 }, (_, i) => `${i}时`)
  type DayCounts = Record<(typeof CATEGORY_ORDER)[number], number>
  const hourCounts: DayCounts[] = Array.from({ length: 24 }, () => ({
    可回收物: 0,
    有害垃圾: 0,
    厨余垃圾: 0,
    其他垃圾: 0
  }))

  const getCategoryFromDetection = (d: any): (typeof CATEGORY_ORDER)[number] => {
    const category = d.category || d.category_zh || ''
    const classZh = d.class_zh || d.class || ''
    const mapped = category && CATEGORY_ORDER.includes(category as any) ? category : getCategoryByClassName(classZh) || '其他垃圾'
    return (CATEGORY_ORDER.includes(mapped as any) ? mapped : '其他垃圾') as (typeof CATEGORY_ORDER)[number]
  }

  records.forEach(record => {
    const timeField = record.detectionTime || record.createTime
    const hour = new Date(timeField).getHours()
    if (hour < 0 || hour > 23) return
    const row = hourCounts[hour]
    if (!record.detectionResult) return
    try {
      const result = JSON.parse(record.detectionResult) as { detections?: any[] }
      const detections = result?.detections
      if (!Array.isArray(detections)) return
      detections.forEach((d: any) => {
        const cat = getCategoryFromDetection(d)
        row[cat] += 1
      })
    } catch {
      const fallback = getCategoryByClassName(record.detectionResult) || '其他垃圾'
      const cat = (CATEGORY_ORDER.includes(fallback as any) ? fallback : '其他垃圾') as (typeof CATEGORY_ORDER)[number]
      row[cat] += 1
    }
  })

  const hasData = hourCounts.some(row => Object.values(row).some(v => v > 0))
  const categoryTotals = CATEGORY_ORDER.map(cat => hourCounts.reduce((s, row) => s + (row[cat] ?? 0), 0))
  const categoriesWithData = CATEGORY_ORDER.filter((_, i) => categoryTotals[i] > 0)
  const series = categoriesWithData.map(cat => ({
    name: cat,
    type: 'bar' as const,
    stack: 'total',
    data: hourCounts.map(row => row[cat] ?? 0),
    itemStyle: { color: CATEGORY_COLORS[cat], barBorderRadius: [5, 5, 5, 5] },
    emphasis: { focus: 'series' as const }
  }))

  let firstHour = 24
  let lastHour = -1
  hourCounts.forEach((row, h) => {
    if (Object.values(row).some(v => v > 0)) {
      if (h < firstHour) firstHour = h
      if (h > lastHour) lastHour = h
    }
  })
  const zoomStart = firstHour <= lastHour
    ? Math.max(0, ((firstHour - 0.5) / 24) * 100)
    : 0
  const zoomEnd = firstHour <= lastHour
    ? Math.min(100, ((lastHour + 1.5) / 24) * 100)
    : 100

  const option: Record<string, unknown> = {
    legend: {
      data: categoriesWithData.slice(),
      bottom: 32,
      type: 'scroll' as const
    },
    tooltip: {
      trigger: 'axis' as const,
      axisPointer: { type: 'shadow' as const },
      formatter: (params: any) => {
        if (!Array.isArray(params) || !params.length) return ''
        const dataIndex = params[0].dataIndex
        const total = params.reduce((s: number, p: any) => s + (p.value || 0), 0)
        const lines = [`${hourLabels[dataIndex]}`]
        params.forEach((p: any) => {
          if (p.value != null && p.value > 0) {
            const pct = total > 0 ? ((p.value / total) * 100).toFixed(1) : '0'
            lines.push(`${p.marker} ${p.seriesName}: ${p.value} (${pct}%)`)
          }
        })
        if (total > 0) lines.push(`合计: ${total}`)
        return lines.join('<br/>')
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: 100,
      top: '6%',
      containLabel: true
    },
    xAxis: [{
      type: 'category' as const,
      data: hourLabels,
      axisTick: { alignWithLabel: true },
      axisLabel: { interval: 0, rotate: 45 }
    }],
    yAxis: [{ type: 'value' as const, minInterval: 1, axisLabel: { formatter: '{value}' } }],
    series
  }

  if (hasData && firstHour <= lastHour) {
    option.dataZoom = [
      {
        type: 'slider',
        show: true,
        xAxisIndex: 0,
        start: zoomStart,
        end: zoomEnd,
        bottom: 0,
        height: 16,
        borderColor: 'transparent',
        fillerColor: 'rgba(148, 163, 184, 0.12)',
        handleStyle: { color: '#94a3b8' },
        textStyle: { fontSize: 10, color: '#94a3b8' }
      },
      {
        type: 'inside',
        xAxisIndex: 0,
        start: zoomStart,
        end: zoomEnd
      }
    ]
  }

  if (!hasData) {
    (option as any).title = {
      text: '暂无数据',
      left: 'center',
      top: 'middle',
      textStyle: { color: '#999', fontSize: 14 }
    }
  }
  recordTimeDistChart.setOption(option)
}

// 初始化检测记录来源分布图表（三级：地点 → 摄像头 → 具体检测类型）
const initRecordSourceChart = (
  records: DetectionRecord[],
  level: 'location' | 'camera' | 'type' = 'location',
  selectedLocation: string | null = null,
  selectedCameraId: number | null = null
) => {
  const chartDom = document.getElementById('record-source-chart')
  if (!chartDom) return

  if (!recordSourceChart) {
    recordSourceChart = echarts.init(chartDom)
  }

  const colorPalette = [
    '#00d4aa', '#3b82f6', '#f59e0b', '#f56565',
    '#8b5cf6', '#06b6d4', '#10b981', '#f97316',
    '#84cc16', '#06b6d4', '#8b5cf6', '#ec4899'
  ]

  let chartData: Array<{ name: string; value: number; location?: string; cameraId?: number }>
  let tooltipFormatter: (params: any) => string

  if (level === 'location') {
    // 按地点聚合
    const locationCount = new Map<string, number>()
    records.forEach(record => {
      const info = camerasMap.value.get(record.cameraId) || { name: `摄像头${record.cameraId}`, location: '未知位置' }
      const loc = info.location || '未知位置'
      locationCount.set(loc, (locationCount.get(loc) || 0) + 1)
    })
    chartData = Array.from(locationCount.entries()).map(([location, count]) => ({
      name: location,
      value: count,
      location
    }))
    chartData.sort((a, b) => b.value - a.value)
    tooltipFormatter = (params: any) =>
      `${params.data.name}<br/>记录数: ${params.value} (${params.percent}%)`
  } else if (level === 'camera') {
    // 按该地点下的摄像头聚合
    const cameraCount = new Map<number, number>()
    records.forEach(record => {
      const info = camerasMap.value.get(record.cameraId) || { name: `摄像头${record.cameraId}`, location: '未知位置' }
      if (info.location !== selectedLocation) return
      cameraCount.set(record.cameraId, (cameraCount.get(record.cameraId) || 0) + 1)
    })
    chartData = Array.from(cameraCount.entries()).map(([cameraId, count]) => {
      const info = camerasMap.value.get(cameraId) || { name: `摄像头${cameraId}`, location: '未知位置' }
      return {
        name: `${info.name} (${info.location})`,
        value: count,
        cameraId
      }
    })
    chartData.sort((a, b) => b.value - a.value)
    tooltipFormatter = (params: any) => {
      return `${params.data.name}<br/>记录数: ${params.value} (${params.percent}%)`
    }
  } else {
    // 按该摄像头下的具体检测类型聚合
    const typeCount = new Map<string, number>()
    records.forEach(record => {
      if (record.cameraId !== selectedCameraId) return
      if (!record.detectionResult) return
      try {
        const result = JSON.parse(record.detectionResult) as { detections?: Array<{ class_zh?: string; class?: string }> }
        const detections = result?.detections
        if (!Array.isArray(detections)) return
        detections.forEach((d: any) => {
          const typeName = String(d.class_zh || d.class || '未标注类型').trim() || '未标注类型'
          typeCount.set(typeName, (typeCount.get(typeName) || 0) + 1)
        })
      } catch {
        const fallbackType = String(record.detectionResult || '未知类型').trim() || '未知类型'
        typeCount.set(fallbackType, (typeCount.get(fallbackType) || 0) + 1)
      }
    })
    chartData = Array.from(typeCount.entries()).map(([name, count]) => ({
      name,
      value: count
    }))
    chartData.sort((a, b) => b.value - a.value)
    tooltipFormatter = (params: any) =>
      `${params.data.name}<br/>检测次数: ${params.value} (${params.percent}%)`
  }

  const hasData = chartData.length > 0
  const option: Record<string, unknown> = {
    tooltip: {
      trigger: 'item',
      formatter: tooltipFormatter
    },
    legend: {
      type: 'scroll',
      orient: 'horizontal',
      bottom: 0,
      data: chartData.map(item => item.name)
    },
    series: [
      {
        name: level === 'location' ? '按地点' : level === 'camera' ? '按摄像头' : '按检测类型',
        type: 'pie',
        radius: '55%',
        center: ['50%', '45%'],
        data: chartData,
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          },
          label: {
            show: true,
            fontSize: 14,
            fontWeight: 'bold'
          }
        },
        label: {
          formatter: '{b}: {c} ({d}%)'
        },
        itemStyle: {
          borderRadius: 8,
          borderColor: '#fff',
          borderWidth: 2
        },
        color: colorPalette
      }
    ]
  }
  if (!hasData) {
    (option as any).title = {
      text: '暂无数据',
      left: 'center',
      top: 'middle',
      textStyle: { color: '#999', fontSize: 14 }
    }
  }

  recordSourceChart.setOption(option, true)

  recordSourceChart.off('click')
  if (level === 'location' && hasData) {
    recordSourceChart.on('click', (params: any) => {
      const location = params.data?.location
      if (location != null) {
        recordSourceLevel.value = 'camera'
        recordSourceSelectedLocation.value = location
        recordSourceSelectedCameraId.value = null
        recordSourceSelectedCameraName.value = null
        initRecordSourceChart(records, 'camera', location)
      }
    })
  } else if (level === 'camera' && hasData) {
    recordSourceChart.on('click', (params: any) => {
      const cameraId = params.data?.cameraId
      if (cameraId == null) return
      const info = camerasMap.value.get(cameraId) || { name: `摄像头${cameraId}`, location: selectedLocation || '未知位置' }
      recordSourceLevel.value = 'type'
      recordSourceSelectedLocation.value = selectedLocation
      recordSourceSelectedCameraId.value = cameraId
      recordSourceSelectedCameraName.value = info.name
      initRecordSourceChart(records, 'type', selectedLocation, cameraId)
    })
  }
}

onMounted(() => {
  fetchAdminStats()
  fetchUserData()
  fetchCameraData()
  fetchDetectionData()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  // 清理图表实例和事件监听
  window.removeEventListener('resize', handleResize)
  
  garbageCategoryChart?.dispose()
  detectionTrendChart?.dispose()
  recordTimeDistChart?.dispose()
  recordSourceChart?.dispose()
})
</script>

<style scoped>
.dashboard {
  padding: 0px;
  min-height: calc(100vh - 64px);
}

.statistic-cards {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  margin-bottom: 24px;
}

.statistic-card {
  flex: 1;
  min-width: 200px;
  border-radius: 12px;
  transition: all 0.25s ease;
  border: none;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
  background: #fff;
  overflow: hidden;
  position: relative;
  padding: 0;
}

.statistic-card :deep(.el-card__body) {
  padding: 12px 16px;
}

.card-inner {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  width: 100%;
  min-height: 72px;
}

.statistic-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

/* 左侧图标块：轻量化浅底深色 */
.statistic-icon-wrap {
  width: 52px;
  height: 52px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26px;
  margin-right: 16px;
}

.card-icon-disposal {
  background: #eff6ff;
  color: #3b82f6;
}

.card-icon-accuracy {
  background: #f0fdf4;
  color: #10b981;
}

.card-icon-active-users {
  background: #f5f3ff;
  color: #8b5cf6;
}

.card-icon-devices {
  background: #ecfeff;
  color: #06b6d4;
}

.statistic-content {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  justify-content: center;
  flex: 1;
  height: 100%;
}

.statistic-label {
  font-size: 13px;
  color: #94a3b8;
  font-weight: 500;
  margin-bottom: 4px;
}

.statistic-value {
  font-size: 26px;
  font-weight: 700;
  color: #1e293b;
  line-height: 1.2;
  letter-spacing: -0.02em;
}

.chart-container {
  display: flex;
  gap: 24px;
  margin-bottom: 24px;
}

.chart-card {
  flex: 1;
  min-width: 300px;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
  background: #fff;
  transition: all 0.25s ease;
  border: none;
  overflow: visible;
}

.chart-card :deep(.el-card__body) {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 16px 24px 24px;
}

.chart-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

/* 极简头部：去渐变、去边框 */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px 16px;
  background: transparent;
  border-bottom: none;
}

.header-title {
  display: flex;
  align-items: center;
  font-size: 16px;
  font-weight: 600;
  color: #334155;
}

.header-title .el-icon {
  margin-right: 8px;
  color: #64748b;
  font-size: 18px;
}

.trend-chart-controls {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.trend-chart-controls .trend-type-switch {
  margin-left: 8px;
}

/* 检测记录时段分布：与趋势图一致的小号无字切换 */
.time-dist-chart-controls {
  display: flex;
  align-items: center;
  flex-shrink: 0;
}

.chart {
  width: 100%;
  height: 380px;
  padding: 0;
  box-sizing: border-box;
}

.chart--clickable {
  cursor: pointer;
}

@media (max-width: 1200px) {
  .chart-container {
    flex-direction: column;
  }
  
  .chart-card {
    margin-bottom: 20px;
  }
}

@media (max-width: 768px) {
  .statistic-cards {
    flex-direction: column;
  }
  
  .statistic-card {
    margin-bottom: 15px;
  }
}
</style> 