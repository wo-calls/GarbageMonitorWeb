import { request } from './request'
import type { AxiosRequestConfig } from 'axios'
import type {
  Camera,
  CameraQueryParams,
  CameraListResult,
  CameraCreateParams,
  CameraUpdateParams,
  CameraMapData,
} from '@/types/camera'

// 获取摄像头列表
export const getCameraList = (params: CameraQueryParams, config?: AxiosRequestConfig) => {
  return request.get<CameraListResult>('/camera/page', { params, ...config })
}

// 获取摄像头详情
export const getCameraById = (id: number) => {
  return request.get<Camera>(`/camera/${id}`)
}

// 创建摄像头
export const createCamera = (data: CameraCreateParams) => {
  return request.post<number>('/camera', data)
}

// 更新摄像头
export const updateCamera = (data: CameraUpdateParams) => {
  return request.put('/camera', data)
}

// 删除摄像头
export const deleteCamera = (id: number) => {
  return request.delete(`/camera/${id}`)
}

// 更新摄像头状态
export const updateCameraStatus = (id: number, status: number) => {
  return request.put<void>(`/camera/${id}/status`, { status })
}

// 获取摄像头地图数据
export const getCameraMapData = (config?: AxiosRequestConfig) => {
  return request.get<CameraMapData[]>('/camera/map', config)
}

// API 对象
export const cameraApi = {
  list: () => getCameraMapData(),
  getById: getCameraById,
  create: createCamera,
  update: updateCamera,
  delete: deleteCamera,
  updateStatus: updateCameraStatus,
  getMapData: getCameraMapData
} 