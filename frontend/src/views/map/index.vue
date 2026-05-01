<template>
  <div class="map-monitor">
    <div class="map-header">
      <div class="header-title-section">
        <div class="title-icon">
          <el-icon :size="28"><MapLocation /></el-icon>
        </div>
        <div class="title-text">
          <h2>地图监控</h2>
          <span class="title-sub">实时可视化监控平台</span>
        </div>
      </div>
      <div class="map-stats">
        <div class="stat-card stat-card--camera">
          <div class="stat-icon">
            <el-icon :size="20"><VideoCamera /></el-icon>
          </div>
          <div class="stat-content">
            <span class="stat-value">{{ cameraData.length }}</span>
            <span class="stat-label">摄像头总数</span>
          </div>
        </div>
        <div class="stat-card stat-card--detection">
          <div class="stat-icon">
            <el-icon :size="20"><View /></el-icon>
          </div>
          <div class="stat-content">
            <span class="stat-value">{{ totalDetections }}</span>
            <span class="stat-label">检测总数</span>
          </div>
        </div>
      </div>
    </div>
    
    <div class="map-content">
      <div class="map-container" ref="mapContainer"></div>
      
      <div class="map-sidebar">
        <div class="sidebar-header">
          <h3>摄像头列表</h3>
          <el-button 
            type="primary" 
            size="small" 
            @click="resetMapView"
            :icon="LocationInformation"
            round
          >
            全览视图
          </el-button>
        </div>
        <div class="camera-list">
          <div 
            v-for="camera in cameraData" 
            :key="camera.id"
            class="camera-item"
            :class="{ active: selectedCamera?.id === camera.id }"
          >
            <div class="camera-info">
              <div
                class="camera-name"
                title="点击地图定位"
                @click.stop="locateCamera(camera)"
              >
                <span class="camera-name-text">{{ camera.name }}</span>
                <span class="camera-location-text">
                  <el-icon class="location-icon" :size="14" title="位置">
                    <LocationInformation />
                  </el-icon>
                  {{ camera.longitude?.toFixed(4) || '未知' }}, {{ camera.latitude?.toFixed(4) || '未知' }}
                </span>
              </div>
            </div>
            <div
              class="camera-detections"
              title="点击查看详情"
              @click.stop="selectCameraFromList(camera)"
            >
              <el-tag :type="getDetectionTagType(camera.detectionCount)">
                {{ camera.detectionCount }} 次检测
              </el-tag>
              <div style="margin-top: 4px;">
                <el-tag :type="getDetectionTagType(camera.detectionCount)" size="small" effect="light">
                  {{ getDetectionLevel(camera.detectionCount) }}
                </el-tag>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 摄像头详情弹窗：header 为 section-header，body 仅保留 info-card -->
    <el-dialog
      v-model="detailVisible"
      width="500px"
      class="camera-detail-dialog"
      :show-close="false"
      :before-close="handleCloseDetail"
    >
      <template #header>
        <div class="section-header">
          <el-icon><InfoFilled /></el-icon>
          <h3>摄像头详情</h3>
          <el-icon class="section-header-close" @click="handleCloseDetail"><Close /></el-icon>
        </div>
      </template>
      <template v-if="selectedCamera">
        <div class="info-content">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="摄像头名称">{{ selectedCamera.name }}</el-descriptions-item>
            <el-descriptions-item label="安装位置">
              {{ selectedCamera.longitude?.toFixed(6) || '未知' }}, {{ selectedCamera.latitude?.toFixed(6) || '未知' }}
            </el-descriptions-item>
            <el-descriptions-item label="检测次数">
              <el-tag :type="getDetectionTagType(selectedCamera.detectionCount)">
                {{ selectedCamera.detectionCount }} 次
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="检测等级">
              <el-tag :type="getDetectionTagType(selectedCamera.detectionCount)">
                {{ getDetectionLevel(selectedCamera.detectionCount) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="创建时间">{{ formatDate(selectedCamera.createTime) }}</el-descriptions-item>
          </el-descriptions>
        </div>
        <div class="detail-actions">
          <el-button type="primary" @click="goToDetectionRecords(selectedCamera.id)">
            查看检测记录
          </el-button>
          <el-button @click="goToCameraDetail(selectedCamera.id)">
            摄像头详情
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Close, InfoFilled, LocationInformation, MapLocation, VideoCamera, View } from '@element-plus/icons-vue'
import { getCameraList } from '@/api/camera'
import { pageDetectionRecords } from '@/api/detection'
import type { Camera } from '@/types/camera'
import type { DetectionRecord } from '@/api/detection'
import { formatDate } from '@/utils/format'
import { mapConfig, getDetectionColor, getDetectionLevel } from '@/config/map'

// ========== 组件状态管理 ==========

const router = useRouter()

// 地图相关状态
const mapContainer = ref<HTMLElement>()
const map = ref<any>(null)
const mapReady = ref(false)
const markers = ref<Map<number, any>>(new Map())
const infoWindows = ref<Map<number, any>>(new Map())
const cameraData = ref<(Camera & { detectionCount: number })[]>([])
const selectedCamera = ref<Camera & { detectionCount: number }>()
const detailVisible = ref(false)

// ========== 计算属性和工具函数 ==========

// 计算总检测次数
const totalDetections = computed(() => {
  return cameraData.value.reduce((sum, camera) => sum + camera.detectionCount, 0)
})

// 获取检测标签类型
const getDetectionTagType = (count: number) => {
  if (count === 0) return 'success'
  if (count <= 5) return 'info'
  if (count <= 10) return 'warning'
  return 'danger'
}

// ========== 地图功能 ==========

// 创建信息窗口内容
const createInfoWindowContent = (camera: Camera & { detectionCount: number }) => {
  const color = getDetectionColor(camera.detectionCount)
  return `
    <div style="padding: 10px; max-width: 300px; background: rgba(255, 255, 255, 0.95); border-radius: 8px; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15); backdrop-filter: blur(10px); border: 1px solid rgba(255, 255, 255, 0.2);">
      <h4 style="margin: 0 0 8px 0; color: #303133;">${camera.name}</h4>
      <p style="margin: 4px 0; font-size: 13px; color: #606266;">📍 位置：${camera.location}</p>
      <p style="margin: 4px 0; font-size: 13px; color: #606266;">🔍 检测次数：<span style="color: ${color}; font-weight: bold;">${camera.detectionCount}</span></p>
      <p style="margin: 4px 0; font-size: 13px; color: #606266;">📊 检测等级：<span style="color: ${color}; font-weight: bold;">${getDetectionLevel(camera.detectionCount)}</span></p>
      <div style="margin-top: 12px; text-align: center;">
        <button onclick="window.showCameraDetail(${camera.id})" style="
          background: #409eff; 
          color: white; 
          border: none; 
          padding: 6px 12px; 
          border-radius: 4px; 
          cursor: pointer; 
          font-size: 12px;
          transition: background 0.3s;
        " onmouseover="this.style.background='#66b1ff'" onmouseout="this.style.background='#409eff'">
          📋 查看详情
        </button>
      </div>
    </div>
  `
}

// 验证地图配置
const validateMapConfig = () => {
  if (!mapConfig.key || mapConfig.key.length < 10) {
    console.error('高德地图API Key无效')
    ElMessage.error('地图API配置错误，请联系管理员')
    return false
  }
  return true
}

// 初始化高德地图
const initMap = async () => {
  if (!mapContainer.value) {
    console.error('地图容器不存在')
    return
  }

  // 验证配置
  if (!validateMapConfig()) {
    return
  }

  try {
    console.log('开始初始化高德地图...')
    console.log('地图配置:', mapConfig)
    
    // 检查AMapLoader是否可用
    if (!(window as any).AMapLoader) {
      console.error('AMapLoader 未加载，请检查高德地图API脚本')
      ElMessage.error('地图服务加载失败，请刷新页面重试')
      return
    }

    // 加载高德地图API
    const AMap = await (window as any).AMapLoader.load({
      key: mapConfig.key,
      version: mapConfig.version,
      plugins: mapConfig.plugins
    })

    console.log('高德地图API加载成功')

    // 创建地图实例
    map.value = new AMap.Map(mapContainer.value, {
      zoom: mapConfig.defaultZoom,
      center: [mapConfig.defaultCenter.longitude, mapConfig.defaultCenter.latitude],
      mapStyle: mapConfig.mapStyle
    })

    console.log('地图实例创建成功:', map.value)

    // 添加地图事件监听
    map.value.on('complete', () => {
      console.log('地图加载完成')
      mapReady.value = true
      // 如果数据已经加载，立即更新标记
      if (cameraData.value.length > 0) {
        console.log('地图加载完成，立即更新摄像头标记')
        setTimeout(() => {
          updateCameraMarkers()
        }, 100)
      }
    })

  } catch (error: any) {
    console.error('初始化高德地图失败:', error)
    ElMessage.error('地图初始化失败: ' + (error?.message || '未知错误'))
  }
}

// 添加摄像头标记
const addCameraMarker = (camera: Camera & { detectionCount: number }) => {
  if (!map.value) {
    console.error('地图实例不存在，无法添加摄像头标记')
    return
  }
  
  if (!camera.longitude || !camera.latitude) {
    console.warn(`摄像头 ${camera.name} 缺少经纬度信息:`, camera)
    return
  }

  console.log(`添加摄像头标记: ${camera.name} (${camera.longitude}, ${camera.latitude})`)

  try {
    const color = getDetectionColor(camera.detectionCount)
    
    // 检查AMap是否可用
    if (!(window as any).AMap) {
      console.error('AMap对象不可用')
      return
    }

    console.log('开始创建摄像头标记，颜色:', color)

    // 创建自定义摄像头图标
    const markerSize = 48
    const svgContent = `
      <svg width="${markerSize}" height="${markerSize}" viewBox="0 0 ${markerSize} ${markerSize}" xmlns="http://www.w3.org/2000/svg">
        <circle cx="24" cy="24" r="20" fill="${color}" opacity="0.8"/>
        <circle cx="24" cy="24" r="16" fill="${color}" stroke="white" stroke-width="3"/>
        <rect x="16" y="16" width="16" height="10" fill="white" rx="2"/>
        <rect x="17" y="17" width="14" height="8" fill="${color}" rx="1"/>
        <circle cx="24" cy="21" r="3" fill="white"/>
        <circle cx="24" cy="21" r="2" fill="#333"/>
        <circle cx="24" cy="38" r="7" fill="white" stroke="${color}" stroke-width="2"/>
        <text x="24" y="42" text-anchor="middle" fill="${color}" font-size="12" font-weight="bold">${camera.detectionCount}</text>
      </svg>
    `
    
    const icon = new (window as any).AMap.Icon({
      size: new (window as any).AMap.Size(markerSize, markerSize),
      image: `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svgContent)}`,
      imageSize: new (window as any).AMap.Size(markerSize, markerSize)
    })

    const marker = new (window as any).AMap.Marker({
      position: new (window as any).AMap.LngLat(camera.longitude, camera.latitude),
      title: camera.name,
      icon: icon,
      offset: new (window as any).AMap.Pixel(-markerSize/2, -markerSize),
      zIndex: camera.detectionCount > 10 ? 1000 : camera.detectionCount > 5 ? 500 : 100
    })
    
    console.log(`正在添加摄像头标记: ${camera.name} 位置: [${camera.longitude}, ${camera.latitude}]`)


  const infoWindow = new (window as any).AMap.InfoWindow({
    content: createInfoWindowContent(camera),
    offset: new (window as any).AMap.Pixel(0, -30),
    autoMove: true,
    closeWhenClickMap: true
  })

    // 存储InfoWindow以便后续更新
    infoWindows.value.set(camera.id, infoWindow)

    // 绑定点击事件 - 显示悬浮信息窗口
    marker.on('click', () => {
      // 显示信息窗口
      infoWindow.open(map.value, marker.getPosition())
    })

    // 添加到地图
    try {
      map.value.add(marker)
      markers.value.set(camera.id, marker)
      console.log(`摄像头标记添加成功: ${camera.name}，当前地图标记总数: ${markers.value.size}`)
      
      // 验证标记是否真的在地图上
      const allMarkers = map.value.getAllOverlays('marker')
      console.log(`地图上的标记总数: ${allMarkers ? allMarkers.length : 0}`)
    } catch (addError) {
      console.error(`添加标记到地图失败: ${camera.name}`, addError)
    }
    
  } catch (error) {
    console.error(`添加摄像头标记失败: ${camera.name}`, error)
  }
}


// 清除所有摄像头标记
const clearCameraMarkers = () => {
  markers.value.forEach(marker => {
    if (map.value) {
      map.value.remove(marker)
    }
  })
  markers.value.clear()
  infoWindows.value.clear()
}


// 清除所有标记
const clearMarkers = () => {
  clearCameraMarkers()
}

// 更新摄像头标记
const updateCameraMarkers = () => {
  console.log('开始更新摄像头标记...')
  console.log('摄像头数据:', cameraData.value.length, '个摄像头')
  console.log('地图实例状态:', map.value ? '存在' : '不存在')
  console.log('地图准备状态:', mapReady.value)
  
  clearCameraMarkers()
  
  if (!map.value || !mapReady.value) {
    console.error('地图实例不存在或未准备好，无法添加标记')
    return
  }
  
  if (cameraData.value.length === 0) {
    console.warn('没有摄像头数据')
    return
  }
  
  cameraData.value.forEach((camera, index) => {
    console.log(`处理第 ${index + 1} 个摄像头: ${camera.name}`)
    if (camera.longitude && camera.latitude) {
      addCameraMarker(camera)
    } else {
      console.warn(`摄像头 ${camera.name} 缺少位置信息`)
    }
  })
  
  console.log('摄像头标记更新完成')
}


// 更新地图标记
const updateMapMarkers = () => {
  updateCameraMarkers()
}

// ========== 事件处理 ==========

// 从列表选择摄像头（包含地图定位）
// 仅定位摄像头（不弹出对话框）
const locateCamera = (camera: Camera & { detectionCount: number }) => {
  // 只进行地图定位，不弹出对话框
  if (map.value && camera.longitude && camera.latitude) {
    try {
      // 使用动画方式移动地图中心到摄像头位置
      map.value.setCenter([camera.longitude, camera.latitude], true, 500)
      
      // 设置合适的缩放级别
      let zoomLevel = 17
      if (camera.detectionCount > 10) {
        zoomLevel = 18
      } else if (camera.detectionCount === 0) {
        zoomLevel = 16
      }
      
      // 平滑缩放到目标级别
      map.value.setZoom(zoomLevel, true, 500)
      
      console.log(`定位到摄像头: ${camera.name}`)
    } catch (error) {
      console.error('定位摄像头失败:', error)
    }
  }
}

const selectCameraFromList = (camera: Camera & { detectionCount: number }) => {
  selectedCamera.value = camera
  detailVisible.value = true
  
  // 地图自动定位到选中的摄像头
  if (map.value && camera.longitude && camera.latitude) {
    try {
      // 使用动画方式移动地图中心到摄像头位置
      map.value.setCenter([camera.longitude, camera.latitude], true, 500)
      
      // 设置合适的缩放级别（提高缩放级别以获得更近的视图）
      // 根据检测次数动态调整缩放级别
      let zoomLevel = 17 // 基础缩放级别从15提高到17
      if (camera.detectionCount > 10) {
        zoomLevel = 18 // 检测次数多的摄像头放大到18级
      } else if (camera.detectionCount === 0) {
        zoomLevel = 16 // 无检测的摄像头也提高到16级
      }
      
      map.value.setZoom(zoomLevel, true, 500)
      
      console.log(`地图已定位到摄像头: ${camera.name} (${camera.longitude}, ${camera.latitude})`)
    } catch (error) {
      console.error('地图定位失败:', error)
    }
  } else {
    console.warn('无法定位摄像头: 地图实例不存在或摄像头缺少位置信息', camera)
  }
}

// 选择摄像头（仅用于地图标记点击）
const selectCamera = (camera: Camera & { detectionCount: number }) => {
  selectedCamera.value = camera
  detailVisible.value = true
}

// 重置地图视图
const resetMapView = () => {
  if (map.value) {
    try {
      // 返回到默认的中心位置和缩放级别
      map.value.setCenter([mapConfig.defaultCenter.longitude, mapConfig.defaultCenter.latitude], true, 800)
      map.value.setZoom(mapConfig.defaultZoom, true, 800)
      
      // 清除当前选中的摄像头和关闭弹窗
      selectedCamera.value = undefined
      detailVisible.value = false
      
      // 关闭所有信息窗口
      map.value.clearInfoWindow()
      
      console.log('地图视图已重置为全览模式')
    } catch (error) {
      console.error('重置地图视图失败:', error)
    }
  }
}

// 关闭详情弹窗
const handleCloseDetail = () => {
  detailVisible.value = false
  selectedCamera.value = undefined
  
  // 关闭所有打开的信息窗口
  if (map.value) {
    try {
      map.value.clearInfoWindow()
    } catch (error) {
      console.warn('关闭信息窗口失败:', error)
    }
  }
}

// 跳转到违规记录页面
const goToDetectionRecords = (cameraId: number) => {
  router.push({
    path: '/detection/record',
    query: { cameraId: cameraId.toString() }
  })
  detailVisible.value = false
}

// 跳转到摄像头详情页面
const goToCameraDetail = (cameraId: number) => {
  router.push({
    path: '/camera',
    query: { cameraId: cameraId.toString() }
  })
  detailVisible.value = false
}

// 加载数据
const loadData = async () => {
  try {
    console.log('开始加载地图数据...')
    
    // 获取摄像头列表
    const cameraResponse = await getCameraList({ current: 1, size: 1000 })
    const cameras = cameraResponse.records || []
    console.log('获取到摄像头数据:', cameras.length, '个摄像头')
    
    // 获取违规记录统计
    const detectionResponse = await pageDetectionRecords({ current: 1, size: 10000 })
    const records = detectionResponse.records || []
    console.log('获取到检测记录:', records.length, '条记录')
    
    // 统计每个摄像头的检测次数
    const detectionCounts = new Map<number, number>()
    records.forEach((record: DetectionRecord) => {
      const count = detectionCounts.get(record.cameraId) || 0
      detectionCounts.set(record.cameraId, count + 1)
    })
    
    // 更新摄像头数据
    cameraData.value = cameras.map((camera: Camera) => ({
      ...camera,
      detectionCount: detectionCounts.get(camera.id) || 0
    }))
    
    console.log('摄像头数据处理完成，准备添加标记...')
    console.log('摄像头详情:', cameraData.value.map(c => ({ 
      id: c.id, 
      name: c.name, 
      lng: c.longitude, 
      lat: c.latitude, 
      detections: c.detectionCount 
    })))

    // 如果地图已经准备好，立即更新标记
    if (mapReady.value) {
      console.log('地图已准备好，立即更新摄像头标记')
      setTimeout(() => {
        updateCameraMarkers()
      }, 100)
    } else {
      console.log('地图尚未准备好，等待地图完成加载后再添加标记')
    }
    
  } catch (error) {
    console.error('加载地图数据失败:', error)
  }
}

onMounted(() => {
  console.log('地图组件挂载')
  
  // 绑定全局函数供InfoWindow使用
  ;(window as any).showCameraDetail = (cameraId: number) => {
    const camera = cameraData.value.find(c => c.id === cameraId)
    if (camera) {
      selectedCamera.value = camera
      detailVisible.value = true
    }
  }
  
  nextTick(async () => {
    console.log('开始初始化地图和数据')
    try {
      await initMap()
      if (map.value) {
        console.log('地图初始化成功，开始加载数据')
        await loadData()
      } else {
        console.error('地图初始化失败，无法加载数据')
        ElMessage.error('地图初始化失败，请刷新页面重试')
      }
    } catch (error: any) {
      console.error('地图初始化或数据加载失败:', error)
      ElMessage.error('系统初始化失败: ' + (error?.message || '未知错误'))
    }
  })
})

onUnmounted(() => {
  if (map.value) {
    map.value.destroy()
  }
  
  // 清理全局函数
  delete (window as any).showCameraDetail
})
</script>

<style scoped>
.map-monitor {
  height: 100%;
  display: flex;
  flex-direction: column;
}

/* 浅色清新风头部 */
.map-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 28px;
  background: linear-gradient(135deg, #f8fafc 0%, #ffffff 50%, #f1f5f9 100%);
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  box-shadow:
    0 1px 3px rgba(0, 0, 0, 0.05),
    0 4px 12px rgba(0, 0, 0, 0.03);
  margin-bottom: 16px;
  position: relative;
  overflow: hidden;
}

.map-header::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: linear-gradient(90deg, #60a5fa 0%, #34d399 50%, #fbbf24 100%);
  border-radius: 12px 12px 0 0;
}

.header-title-section {
  display: flex;
  align-items: center;
  gap: 14px;
}

.title-icon {
  width: 52px;
  height: 52px;
  border-radius: 12px;
  background: linear-gradient(135deg, #dbeafe 0%, #eff6ff 100%);
  border: 1px solid #bfdbfe;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #3b82f6;
  box-shadow: 0 2px 8px rgba(59, 130, 246, 0.12);
}

.title-text h2 {
  margin: 0;
  font-size: 22px;
  font-weight: 700;
  color: #1e293b;
  letter-spacing: 0.5px;
}

.title-sub {
  font-size: 12px;
  color: #94a3b8;
  letter-spacing: 1.5px;
  text-transform: uppercase;
}

.map-stats {
  display: flex;
  gap: 16px;
  align-items: center;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 20px;
  border-radius: 10px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  transition: all 0.3s ease;
  min-width: 140px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
}

.stat-card:hover {
  background: #ffffff;
  border-color: #cbd5e1;
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
}

.stat-card--camera .stat-icon {
  color: #3b82f6;
  background: linear-gradient(135deg, #dbeafe 0%, #eff6ff 100%);
  border: 1px solid #bfdbfe;
}

.stat-card--detection .stat-icon {
  color: #f59e0b;
  background: linear-gradient(135deg, #fef3c7 0%, #fffbeb 100%);
  border: 1px solid #fde68a;
}

.stat-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-content {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #1e293b;
  line-height: 1;
  letter-spacing: 0.5px;
}

.stat-label {
  font-size: 12px;
  color: #94a3b8;
  letter-spacing: 0.5px;
}


/* 与监控页 monitor-container 一致的布局：卡片间距 */
.map-content {
  flex: 1;
  display: flex;
  gap: 20px;
  padding: 0;
  min-height: 0;
  overflow: hidden;
}

/* 与监控页 video-grid 一致的卡片阴影与边框 */
.map-container {
  flex: 1;
  min-width: 0;
  min-height: 600px;
  border-radius: 8px;
  border: 1px solid #e4e7ed;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  overflow: hidden;
  background-color: #fff;
}

/* 与监控页 detection-panel 一致的卡片阴影与边框 */
.map-sidebar {
  width: 300px;
  flex-shrink: 0;
  background-color: #fff;
  border-radius: 8px;
  border: 1px solid #e4e7ed;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  padding: 20px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  
  h3 {
    margin: 0;
    color: #303133;
  }
}

.camera-list {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
}

.camera-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  border: 1px solid #e8e8e8;
  border-radius: 4px;
  margin-bottom: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.camera-item:hover {
  background-color: #f5f7fa;
  border-color: #409eff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.15);
}

.camera-item.active {
  background-color: #e6f7ff;
  border-color: #409eff;
  box-shadow: 0 2px 12px rgba(64, 158, 255, 0.3);

  .camera-name .camera-name-text {
    color: #409eff;
  }

  .camera-name .camera-location-text {
    color: #409eff;
    font-weight: 500;

    .location-icon {
      color: #67c23a;
      opacity: 1;
      animation: pulse 2s infinite;
    }
  }
}

.camera-info {
  flex: 1;
  min-width: 0;
}

.camera-name {
  display: flex;
  flex-direction: column;
  gap: 4px;
  cursor: pointer;
  transition: color 0.2s ease;

  .camera-name-text {
    font-weight: bold;
    color: #303133;
  }

  &:hover .camera-name-text {
    color: #409eff;
  }

  .camera-location-text {
    font-size: 12px;
    color: #909399;
    display: flex;
    align-items: center;
    gap: 6px;

    .location-icon {
      flex-shrink: 0;
      color: #909399;
    }
  }
}

.camera-detections {
  margin-left: 12px;
  cursor: pointer;
  transition: opacity 0.2s ease;

  &:hover {
    opacity: 0.85;
  }
}

.sales-preview {
  margin-top: 8px;
  padding: 6px 8px;
  background: #f0f9ff;
  border-radius: 4px;
  border: 1px solid #d1ecf1;
  
  .sales-title {
    font-size: 11px;
    font-weight: 600;
    color: #409eff;
    margin-bottom: 4px;
  }
  
  .sales-items {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  
  .sales-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 11px;
    
    .item-name {
      color: #606266;
      font-size: 10px;
      max-width: 80px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
  }
}

.sales-preview {
  margin-top: 8px;
  padding: 6px 8px;
  background: #f0f9ff;
  border-radius: 4px;
  border: 1px solid #d1ecf1;
  
  .sales-title {
    font-size: 11px;
    font-weight: 600;
    color: #409eff;
    margin-bottom: 4px;
  }
  
  .sales-items {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  
  .sales-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 11px;
    
    .item-name {
      color: #606266;
      font-size: 10px;
      max-width: 80px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
  }
}

.detail-actions {
  margin-top: 20px;
  display: flex;
  gap: 12px;
  justify-content: center;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.2);
  }
}

/* 全局旋转动画，确保在InfoWindow中也能正常工作 */
:global(.loading-spinner) {
  display: inline-block;
  width: 12px;
  height: 12px;
  border: 2px solid #ffffff40;
  border-top-color: white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-right: 6px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* 高德地图InfoWindow样式覆盖 */
:global(.amap-info-content) {
  background: rgba(255, 255, 255, 0.95) !important;
  border-radius: 8px !important;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15) !important;
  backdrop-filter: blur(10px) !important;
  border: 1px solid rgba(255, 255, 255, 0.2) !important;
  padding: 0 !important;
}

:global(.amap-info-sharp) {
  background: rgba(255, 255, 255, 0.95) !important;
  border: 1px solid rgba(255, 255, 255, 0.2) !important;
}

:global(.amap-info-close) {
  color: #666 !important;
  font-size: 16px !important;
  font-weight: bold !important;
}

:global(.amap-info-close:hover) {
  color: #409eff !important;
}

</style>

<style lang="scss">
/* 摄像头详情弹窗（teleport 到 body，需非 scoped 才能命中） */
.camera-detail-dialog .el-dialog__header {
  padding: 0;
  margin: 0;
}

.camera-detail-dialog .el-dialog__body {
  padding: 16px 0 0;
}

.camera-detail-dialog .section-header {
  display: flex;
  align-items: center;
  gap: 8px;
  height: 50px;
  padding: 8px 16px;
  background: #ffffff;
  border-radius: 8px;
  border-left: 4px solid #00d4aa;
  border-bottom: 1px solid #e4e7ed;
}
.camera-detail-dialog .section-header .el-icon:not(.section-header-close) {
  color: #00d4aa;
  font-size: 18px;
}
.camera-detail-dialog .section-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #00b894;
  flex: 1;
}
.camera-detail-dialog .section-header-close {
  margin-left: auto;
  font-size: 18px;
  color: #909399;
  cursor: pointer;
}
.camera-detail-dialog .section-header-close:hover {
  color: #409eff;
}

.camera-detail-dialog .info-content {
  width: 100%;
  box-sizing: border-box;
  border: 1px solid #ebeef5;
  border-radius: 6px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  padding: 0;
}

.camera-detail-dialog .info-content .el-descriptions {
  border-radius: 6px;
  overflow: hidden;
  box-shadow: none;
}
.camera-detail-dialog .info-content .el-descriptions__table {
  border: 1px solid #ebeef5;
  border-collapse: collapse;
  table-layout: auto;
  border-radius: 6px;
  overflow: hidden;
}
.camera-detail-dialog .info-content .el-descriptions__cell {
  border: 1px solid #ebeef5;
  height: 44px;
  padding: 10px 12px;
  font-size: 13px;
}
.camera-detail-dialog .info-content .el-descriptions__label {
  background: #fafbfc;
  color: #00b894;
  font-weight: 600;
}
.camera-detail-dialog .info-content .el-descriptions__content {
  color: var(--el-text-color-primary, #303133);
  font-weight: 500;
}

.camera-detail-dialog .detail-actions {
  margin-top: 12px;
  display: flex;
  gap: 12px;
  justify-content: center;
}
</style> 