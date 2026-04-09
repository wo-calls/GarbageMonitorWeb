<template>
  <div class="map-selector" :class="{ 'has-selection': selectedPoint }">
    <div class="map-container" ref="mapContainer"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import type { MapPoint } from '@/types/camera'
import { mapConfig } from '@/config/map'

interface Props {
  modelValue?: MapPoint
  center?: MapPoint
}

interface Emits {
  (e: 'update:modelValue', value: MapPoint): void
}

const props = withDefaults(defineProps<Props>(), {
  center: () => mapConfig.defaultCenter
})

const emit = defineEmits<Emits>()

const mapContainer = ref<HTMLElement>()
const map = ref<any>(null)
const marker = ref<any>(null)
const selectedPoint = ref<MapPoint>()

// 初始化高德地图
const initMap = async () => {
  if (!mapContainer.value) return

  try {
    // 检查高德地图API是否已加载
    if (!(window as any).AMapLoader) {
      console.error('高德地图API未加载')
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
      zoom: 12,
      center: [props.center.longitude, props.center.latitude],
      mapStyle: mapConfig.mapStyle
    })

    // 绑定地图点击事件
    map.value.on('click', (e: any) => {
      try {
        const lnglat = e.lnglat
        const point: MapPoint = {
          longitude: lnglat.getLng(),
          latitude: lnglat.getLat()
        }
        
        selectedPoint.value = point
        emit('update:modelValue', point)
        
        // 更新标记点
        updateMarker(point)
      } catch (error) {
        console.error('处理地图点击事件失败:', error)
      }
    })

    // 如果有初始值，显示标记
    if (props.modelValue) {
      selectedPoint.value = props.modelValue
      updateMarker(props.modelValue)
    }

  } catch (error) {
    console.error('初始化高德地图失败:', error)
  }
}

// 更新标记点
const updateMarker = (point: MapPoint) => {
  if (!map.value || !(window as any).AMap) return

  try {
    // 清除之前的标记
    if (marker.value) {
      map.value.remove(marker.value)
    }

  // 创建新标记 - 使用简单的圆形标记
  const markerSize = 40 // 标记尺寸
  const markerIcon = new (window as any).AMap.Icon({
    size: new (window as any).AMap.Size(markerSize, markerSize),
    image: `data:image/svg+xml;base64,${btoa(`
      <svg width="${markerSize}" height="${markerSize}" viewBox="0 0 ${markerSize} ${markerSize}" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="${markerSize/2}" cy="${markerSize/2}" r="${markerSize/2-2}" fill="#409eff" stroke="#ffffff" stroke-width="2"/>
        <circle cx="${markerSize/2}" cy="${markerSize/2}" r="3" fill="#ffffff"/>
      </svg>
    `)}`,
    imageSize: new (window as any).AMap.Size(markerSize, markerSize)
  })

  marker.value = new (window as any).AMap.Marker({
    position: [point.longitude, point.latitude],
    icon: markerIcon,
    title: '选中位置',
    offset: new (window as any).AMap.Pixel(-markerSize/2, -markerSize) // 调整偏移，让标记底部对准点击位置
  })

    // 添加标记到地图
    map.value.add(marker.value)
    
    // 将地图中心移动到标记位置
    map.value.setCenter([point.longitude, point.latitude])
  } catch (error) {
    console.error('更新地图标记失败:', error)
  }
}

// 监听modelValue变化
watch(() => props.modelValue, (newValue) => {
  try {
    if (newValue) {
      selectedPoint.value = newValue
      updateMarker(newValue)
    } else {
      selectedPoint.value = undefined
      if (marker.value && map.value) {
        map.value.remove(marker.value)
        marker.value = null
      }
    }
  } catch (error) {
    console.error('处理modelValue变化失败:', error)
  }
}, { immediate: true })

onMounted(() => {
  nextTick(() => {
    try {
      initMap()
    } catch (error) {
      console.error('地图选择器初始化失败:', error)
    }
  })
})

onUnmounted(() => {
  if (map.value) {
    map.value.destroy()
  }
})
</script>

<style scoped>
.map-selector {
  width: 100%;
  height: 350px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  overflow: hidden;
  position: relative;
}

.map-container {
  width: 100%;
  height: 350px;
}

/* 添加选择提示样式 */
.map-selector::before {
  content: '点击地图选择位置';
  position: absolute;
  top: 10px;
  left: 10px;
  background: rgba(64, 158, 255, 0.9);
  color: white;
  padding: 6px 12px;
  border-radius: 4px;
  font-size: 12px;
  z-index: 1000;
  pointer-events: none;
  opacity: 0.8;
  transition: opacity 0.3s ease;
}

.map-selector:hover::before {
  opacity: 1;
}

/* 当有选中位置时隐藏提示 */
.map-selector.has-selection::before {
  display: none;
}
</style> 