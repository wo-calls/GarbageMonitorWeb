// 高德地图配置
export const mapConfig = {
  // 高德地图Web端API Key
  // 请在高德开放平台申请：https://console.amap.com/dev/key/app
  key: '9bd22e26f2e1f382c32ae35844f32f0a',
  
  // 地图版本
  version: '2.0',
  
  // 地图插件
  plugins: [
    'AMap.Geocoder',    // 地理编码插件
    'AMap.InfoWindow',  // 信息窗口插件
    'AMap.ToolBar',     // 工具栏插件
    'AMap.Scale'        // 比例尺插件
  ],
  
  // 默认地图中心点（金陵科技学院江宁校区 · 南京市江宁区淳化街道弘景大道 99 号一带）
  defaultCenter: {
    longitude: 118.899764,
    latitude: 31.903989
  },
  
  // 默认缩放级别（校园尺度）
  defaultZoom: 15,
  
  // 地图样式
  mapStyle: 'amap://styles/normal',
  
  // 标记点配置
  marker: {
    size: 32,
    colors: {
      noDetection: '#52c41a',      // 无检测 - 绿色
      lowDetection: '#1890ff',     // 1-5次检测 - 蓝色
      mediumDetection: '#fa8c16',  // 6-10次检测 - 橙色
      highDetection: '#ff4d4f'     // 10次以上检测 - 红色
    }
  }
}

// 获取检测等级颜色
export const getDetectionColor = (count: number): string => {
  if (count === 0) return mapConfig.marker.colors.noDetection
  if (count <= 5) return mapConfig.marker.colors.lowDetection
  if (count <= 10) return mapConfig.marker.colors.mediumDetection
  return mapConfig.marker.colors.highDetection
}

// 获取检测等级描述
export const getDetectionLevel = (count: number): string => {
  if (count === 0) return '无检测'
  if (count <= 5) return '轻度检测'
  if (count <= 10) return '中度检测'
  return '高频检测'
} 