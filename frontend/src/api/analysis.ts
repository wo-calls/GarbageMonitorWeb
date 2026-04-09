import { algoRequest } from './algo_request'

// 分析相关接口

/**
 * 检测统计数据
 */
export interface DetectionSummary {
  total_objects: number
  recyclable_waste: number
  kitchen_waste: number
  other_waste: number
  hazardous_waste: number
}

/**
 * 分类详情项
 */
export interface ClassificationDetail {
  category: string
  count: number
  avg_confidence: number
}

/**
 * 分析数据响应
 */
export interface AnalysisData {
  detection_summary: DetectionSummary
  classification_detail: ClassificationDetail[]
  time_range: number
  total_records: number
  camera_id: number
}

/**
 * 销售预测项
 */
export interface SalesPrediction {
  name: string
  demand: string
  reason: string
}

/**
 * 销售预测响应
 */
export interface SalesPredictionResponse {
  analysis: string
  predictions: SalesPrediction[]
  data_summary: AnalysisData
}

/**
 * 获取摄像头分析数据
 */
export function getCameraAnalysisData(cameraId: number, days: number = 7) {
  return algoRequest.get<AnalysisData>(`/analysis/camera-data/${cameraId}`, {
    params: { days }
  })
}

/**
 * 预测销售情况
 */
export function predictSales(cameraId: number, days: number = 7) {
  return algoRequest.post<SalesPredictionResponse>(`/analysis/predict-sales/${cameraId}`, {
    days
  })
}

