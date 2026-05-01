// 检测结果相关类型定义

// 垃圾分类检测项
export interface GarbageDetectionItem {
  bbox: number[]
  class: string
  class_zh: string
  confidence: number
  category?: string
  category_zh?: string
  track_id?: number
  is_new_track?: boolean
  crop_bucket_name: string
  crop_object_key: string
}

// 简化的检测结果
export interface DetectionResult {
  has_garbage: boolean
  detections: GarbageDetectionItem[]
  should_save?: boolean
  imageWidth?: number
  imageHeight?: number
  frame?: string
}

// 检测记录
export interface DetectionRecord {
  id: number
  cameraId: number
  cameraName: string
  imageUrl: string
  detectionTime: string
  detectionResult: string
  processed: number
  processContent?: string
  processImageUrl?: string
  processTime?: string
  createTime: string
}

// 添加检测记录参数
export interface DetectionRecordAddParams {
  cameraId: number
  imageBase64: string
  detectionTime?: string
  detectionResult: string
}

// 查询检测记录参数
export interface DetectionRecordQueryParams {
  current: number
  size: number
  cameraId?: number
  startTime?: string
  endTime?: string
  processed?: number
}

// 处理检测记录参数
export interface DetectionRecordProcessParams {
  id: number
  processed: number
  processContent?: string
  processImageBase64?: string
}
