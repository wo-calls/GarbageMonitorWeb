// 摄像头设备信息
export interface Camera {
  id: number
  name: string
  location: string
  rtspUrl?: string
  isSimulated?: boolean
  simulatedVideoPath?: string
  userId: number
  userName?: string
  userRealName?: string
  status: number
  longitude?: number
  latitude?: number
  streaming?: boolean
  createTime: string
  updateTime: string
}

// 摄像头创建参数
export interface CameraCreateParams {
  name: string
  location: string
  rtspUrl?: string
  isSimulated?: boolean
  simulatedVideoPath?: string
  longitude?: number
  latitude?: number
}

// 摄像头更新参数
export interface CameraUpdateParams {
  id: number
  name: string
  location: string
  rtspUrl?: string
  isSimulated?: boolean
  simulatedVideoPath?: string
  status?: number
  longitude?: number
  latitude?: number
}

// 摄像头查询参数
export interface CameraQueryParams {
  current: number
  size: number
  name?: string
  location?: string
  status?: number
}

// 摄像头列表结果
export interface CameraListResult {
  records: Camera[]
  total: number
  size: number
  current: number
  pages: number
}

// 摄像头地图数据
export interface CameraMapData {
  id: number
  name: string
  location: string
  longitude: number
  latitude: number
  status: number
  violationCount: number
  noHelmetCount: number
  illegalPassengerCount: number
}

// 地图坐标点
export interface MapPoint {
  longitude: number
  latitude: number
} 