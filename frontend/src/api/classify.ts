import { algoRequest } from './algo_request'

// 垃圾分类相关接口

/**
 * 图片信息
 */
export interface ImageInfo {
  bucket: string
  key: string
}

/**
 * 垃圾分类请求参数
 */
export interface ClassifyGarbageParams {
  record_id: number
  images: ImageInfo[]
}

/**
 * 分类结果
 */
export interface ClassificationResult {
  image_info: ImageInfo
  success: boolean
  class_id?: number
  class_name?: string
  confidence?: number
  category?: string  // 四种垃圾大类：可回收物、有害垃圾、厨余垃圾、其他垃圾
  error?: string
}

/**
 * 垃圾分类响应数据 (algoRequest会直接返回data部分)
 */
export interface ClassifyGarbageResponse {
  classification_results: ClassificationResult[]
  success_count: number
  total_count: number
}


/**
 * 分类类别响应数据 (algoRequest会直接返回data部分)
 */
export interface ClassifyClassesResponse {
  classes: Record<string, string>
}

/**
 * 垃圾分类接口
 */
export function classifyGarbage(data: ClassifyGarbageParams) {
  return algoRequest.post<ClassifyGarbageResponse>('/classify/classify-garbage', data)
}


/**
 * 获取分类类别列表
 */
export function getClassifyClasses() {
  return algoRequest.get<ClassifyClassesResponse>('/classify/classify-classes')
}

/**
 * 批量精细分类请求参数
 */
export interface BatchClassifyParams {
  record_ids: number[]
}

/**
 * 批量精细分类响应数据
 */
export interface BatchClassifyResponse {
  total_records: number
  processed_records: number
  total_images: number
  success_count: number
  failed_count: number
  details: {
    record_id: number
    success: boolean
    processed_images: number
    class_id?: number
    class_name?: string
    confidence?: number
    category?: string
    error?: string
  }[]
}

/**
 * 批量精细分类接口
 */
export function batchClassifyGarbage(data: BatchClassifyParams) {
  return algoRequest.post<BatchClassifyResponse>('/classify/batch-classify-garbage', data)
}