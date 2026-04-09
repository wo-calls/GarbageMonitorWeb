import { algoRequest } from './algo_request'

export interface HealthResponse {
  status: string
  service: string
  version: string
}

// 检查算法服务健康状态（静默失败，避免顶栏弹出 Network Error）
export const checkAlgoHealth = () => {
  return algoRequest.get<HealthResponse>('/health/health_check', { silent: true })
} 