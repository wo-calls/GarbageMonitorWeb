import { request } from './request'
import type { AxiosRequestConfig } from 'axios'
import type { PageVO } from '@/types/common'
import type {
  DetectionRecord,
  DetectionRecordAddParams,
  DetectionRecordQueryParams,
  DetectionRecordProcessParams
} from '@/types/detection'

export type { DetectionRecord, DetectionRecordAddParams, DetectionRecordQueryParams, DetectionRecordProcessParams }

function addDetectionRecord(data: DetectionRecordAddParams) {
  return request.post<boolean>('/detection/record', data)
}

function pageDetectionRecords(params: DetectionRecordQueryParams, config?: AxiosRequestConfig) {
  return request.get<PageVO<DetectionRecord>>('/detection/record/page', { params, ...config })
}

function getDetectionRecordById(id: number) {
  return request.get<DetectionRecord>(`/detection/record/${id}`)
}

function updateProcessStatus(id: number, processed: number) {
  return request.put<boolean>(`/detection/record/${id}/process`, null, { params: { processed } })
}

function processDetectionRecord(data: DetectionRecordProcessParams) {
  return request.put<boolean>('/detection/record/process', data)
}

function deleteDetectionRecord(id: number) {
  return request.delete<boolean>(`/detection/record/${id}`)
}

function batchDeleteDetectionRecords(ids: number[]) {
  return request.delete<boolean>('/detection/record/batch', { data: ids })
}

function clearAllDetectionRecords() {
  return request.delete<boolean>('/detection/record/clear-all')
}

function getCameraDetections(cameraId: number) {
  return pageDetectionRecords({
    current: 1,
    size: 1000,
    cameraId: cameraId
  }).then(response => response?.records || [])
}

export const detectionApi = {
  page: pageDetectionRecords,
  getById: getDetectionRecordById,
  add: addDetectionRecord,
  process: processDetectionRecord,
  updateStatus: updateProcessStatus,
  delete: deleteDetectionRecord,
  batchDelete: batchDeleteDetectionRecords,
  clearAll: clearAllDetectionRecords,
  getCameraDetections
}

export {
  addDetectionRecord,
  pageDetectionRecords,
  getDetectionRecordById,
  updateProcessStatus,
  processDetectionRecord,
  deleteDetectionRecord,
  batchDeleteDetectionRecords,
  clearAllDetectionRecords,
  getCameraDetections
}
