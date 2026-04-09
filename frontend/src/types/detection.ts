// 检测结果相关类型定义

// 垃圾分类检测项
export interface GarbageDetectionItem {
  bbox: number[]
  class: string
  class_zh: string  // 中文类别名称
  confidence: number
  category?: string   // 四种垃圾大类：可回收物、有害垃圾、厨余垃圾、其他垃圾
  category_zh?: string
  track_id?: number  // 追踪ID
  is_new_track?: boolean  // 是否为新追踪对象
  crop_bucket_name: string
  crop_object_key: string
}

// 简化的检测结果
export interface DetectionResult {
  has_garbage: boolean
  detections: GarbageDetectionItem[]
  should_save?: boolean  // 是否需要保存记录
  imageWidth?: number
  imageHeight?: number
  frame?: string
} 