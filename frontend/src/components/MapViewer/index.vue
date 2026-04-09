<template>
  <div class="map-viewer" ref="mapContainer"></div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import type { CameraMapData } from '@/types/camera'
import { mapConfig, getDetectionColor, getDetectionLevel } from '@/config/map'

interface Props {
  cameras?: (CameraMapData & { detectionCount: number })[]
  height?: string
  showControls?: boolean
  darkMode?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  cameras: () => [],
  height: '400px',
  showControls: false,
  darkMode: false
})

const mapContainer = ref<HTMLElement>()
const map = ref<any>(null)
const mapReady = ref(false)
const markers = ref<Map<number, any>>(new Map())
const infoWindows = ref<Map<number, any>>(new Map())

// 初始化地图
const initMap = async () => {
  if (!mapContainer.value) {
    console.error('地图容器不存在')
    return
  }

  try {
    console.log('开始初始化地图组件...')
    
    // 检查AMapLoader是否可用
    if (!(window as any).AMapLoader) {
      console.error('AMapLoader 未加载')
      return
    }

    // 加载高德地图API
    const AMap = await (window as any).AMapLoader.load({
      key: mapConfig.key,
      version: mapConfig.version,
      plugins: mapConfig.plugins
    })

    // 创建地图实例
    map.value = new AMap.Map(mapContainer.value, {
      zoom: mapConfig.defaultZoom,
      center: [mapConfig.defaultCenter.longitude, mapConfig.defaultCenter.latitude],
      mapStyle: props.darkMode ? 'amap://styles/darkblue' : mapConfig.mapStyle
    })

    // 添加地图事件监听
    map.value.on('complete', () => {
      console.log('地图组件加载完成')
      mapReady.value = true
      updateCameraMarkers()
    })

  } catch (error: any) {
    console.error('初始化地图失败:', error)
  }
}

// 添加摄像头标记
const addCameraMarker = (camera: CameraMapData & { detectionCount: number }) => {
  if (!map.value || !camera.longitude || !camera.latitude) {
    return
  }

  try {
    const color = getDetectionColor(camera.detectionCount)
    const markerSize = 32
    
    // 创建简化的摄像头图标
    const svgContent = `
      <svg width="${markerSize}" height="${markerSize}" viewBox="0 0 ${markerSize} ${markerSize}" xmlns="http://www.w3.org/2000/svg">
        <circle cx="16" cy="16" r="14" fill="${color}" opacity="0.8"/>
        <circle cx="16" cy="16" r="10" fill="${color}" stroke="white" stroke-width="2"/>
        <rect x="11" y="12" width="10" height="6" fill="white" rx="1"/>
        <rect x="12" y="13" width="8" height="4" fill="${color}" rx="1"/>
        <circle cx="16" cy="15" r="2" fill="white"/>
        <text x="16" y="27" text-anchor="middle" fill="white" font-size="8" font-weight="bold">${camera.detectionCount}</text>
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

    // 创建信息窗口
    const infoWindow = new (window as any).AMap.InfoWindow({
      isCustom: true,
      autoMove: true,
      closeWhenClickMap: true,
      content: `
        <div style="
          padding: 16px !important; 
          max-width: 320px !important; 
          background: ${props.darkMode ? 'linear-gradient(135deg, rgba(12, 20, 38, 0.95) 0%, rgba(26, 35, 50, 0.95) 100%) !important' : '#fff !important'};
          border: ${props.darkMode ? '1px solid rgba(0, 212, 170, 0.3) !important' : '1px solid #dcdfe6 !important'};
          border-radius: 12px !important;
          backdrop-filter: ${props.darkMode ? 'blur(10px) !important' : 'none !important'};
          box-shadow: ${props.darkMode ? '0 8px 32px rgba(0, 0, 0, 0.4), 0 0 0 1px rgba(0, 212, 170, 0.1) !important' : '0 4px 12px rgba(0, 0, 0, 0.15) !important'};
          font-family: ${props.darkMode ? "'Monaco', 'Consolas', 'Courier New', monospace !important" : 'inherit !important'};
          color: ${props.darkMode ? '#e8eaed !important' : '#333 !important'};
          margin: 0 !important;
          line-height: 1.5 !important;
        ">
          <div style="
            border-bottom: none;
            padding-bottom: 0px;
            margin-bottom: 0px;
          ">
            <h4 style="
              margin: 0 0 8px 0; 
              color: ${props.darkMode ? '#00d4aa' : '#333'};
              font-size: 16px;
              font-weight: 600;
              text-shadow: ${props.darkMode ? '0 0 10px rgba(0, 212, 170, 0.3)' : 'none'};
            ">📹 ${camera.name}</h4>
            <p style="
              margin: 4px 0; 
              font-size: 13px; 
              color: ${props.darkMode ? '#8892b0' : '#606266'};
              display: flex;
              align-items: center;
              gap: 6px;
            ">
              <span style="color: #00d4aa;">📍</span> 
              ${camera.location || '未知位置'}
            </p>
            <p style="
              margin: 4px 0; 
              font-size: 13px; 
              color: ${props.darkMode ? '#8892b0' : '#606266'};
              display: flex;
              align-items: center;
              gap: 6px;
            ">
              <span style="color: #409eff;">🔍</span> 
              检测次数：<span style="color: ${color}; font-weight: bold; text-shadow: ${props.darkMode ? `0 0 8px ${color}` : 'none'};">
                ${camera.detectionCount}
              </span>
            </p>
            <p style="
              margin: 4px 0; 
              font-size: 13px; 
              color: ${props.darkMode ? '#8892b0' : '#606266'};
              display: flex;
              align-items: center;
              gap: 6px;
            ">
              <span style="color: #e6a23c;">📊</span> 
              检测等级：<span style="color: ${color}; font-weight: bold; text-shadow: ${props.darkMode ? `0 0 8px ${color}` : 'none'};">
                ${getDetectionLevel(camera.detectionCount)}
              </span>
            </p>
          </div>
        </div>
      `,
      offset: new (window as any).AMap.Pixel(0, -30)
    })

    infoWindows.value.set(camera.id, infoWindow)

    // 绑定点击事件
    marker.on('click', () => {
      infoWindow.open(map.value, marker.getPosition())
    })

    // 添加到地图
    map.value.add(marker)
    markers.value.set(camera.id, marker)
    
  } catch (error) {
    console.error(`添加摄像头标记失败: ${camera.name}`, error)
  }
}

// 清除所有标记
const clearCameraMarkers = () => {
  markers.value.forEach(marker => {
    if (map.value) {
      map.value.remove(marker)
    }
  })
  markers.value.clear()
  infoWindows.value.clear()
}

// 更新摄像头标记
const updateCameraMarkers = () => {
  if (!map.value || !mapReady.value) {
    return
  }
  
  clearCameraMarkers()
  
  props.cameras.forEach(camera => {
    if (camera.longitude && camera.latitude) {
      addCameraMarker(camera)
    }
  })
}

// 监听摄像头数据变化
watch(() => props.cameras, () => {
  updateCameraMarkers()
}, { deep: true })

// 监听暗色模式变化
watch(() => props.darkMode, (newValue) => {
  if (map.value) {
    map.value.setMapStyle(newValue ? 'amap://styles/darkblue' : mapConfig.mapStyle)
  }
})

onMounted(() => {
  nextTick(() => {
    initMap()
  })
})

onUnmounted(() => {
  if (map.value) {
    map.value.destroy()
  }
})

// 暴露给父组件的方法
defineExpose({
  resetView: () => {
    if (map.value) {
      map.value.setCenter([mapConfig.defaultCenter.longitude, mapConfig.defaultCenter.latitude], true, 800)
      map.value.setZoom(mapConfig.defaultZoom, true, 800)
      map.value.clearInfoWindow()
    }
  },
  focusCamera: (camera: CameraMapData) => {
    if (map.value && camera.longitude && camera.latitude) {
      map.value.setCenter([camera.longitude, camera.latitude], true, 500)
      map.value.setZoom(17, true, 500)
    }
  }
})
</script>

<style scoped>
.map-viewer {
  width: 100%;
  height: v-bind(height);
  border-radius: 8px;
  overflow: hidden;
}

/* 暗黑科技感动画 */
@keyframes scan {
  0% {
    transform: translateX(-100%);
  }
  100% {
    transform: translateX(100%);
  }
}

@keyframes spin {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

@keyframes glow {
  0%, 100% {
    box-shadow: 0 0 5px rgba(0, 212, 170, 0.3);
  }
  50% {
    box-shadow: 0 0 20px rgba(0, 212, 170, 0.6), 0 0 30px rgba(0, 212, 170, 0.4);
  }
}

/* 覆盖高德地图InfoWindow默认样式 */
:global(.amap-info-content) {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
  margin: 0 !important;
}

:global(.amap-info-sharp) {
  display: none !important;
}

:global(.amap-info-close) {
  display: none !important;
}
</style>