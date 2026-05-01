import axios from 'axios'
import type { AxiosInstance, AxiosRequestConfig, InternalAxiosRequestConfig, AxiosResponse } from 'axios'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

declare module 'axios' {
  interface AxiosRequestConfig {
    silent?: boolean
  }
  interface InternalAxiosRequestConfig {
    silent?: boolean
  }
}

// 创建 axios 实例
const instance: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  timeout: 60000,
})

// 请求拦截器
instance.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const userStore = useUserStore()
    if (userStore.token && config.headers) {
      config.headers.Authorization = `Bearer ${userStore.token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
instance.interceptors.response.use(
  (response: AxiosResponse) => {

    // 如果是二进制数据，直接返回
    if (response.config.responseType === 'blob') {
      return response.data
    }

    const { code, msg, data } = response.data || {}

    // 请求成功
    if (code === 200 || code === 0) {
      return data
    }

    // 登录过期
    if (code === 401) {
      const userStore = useUserStore()
      userStore.logout(false)
      return Promise.reject(new Error('登录已过期，请重新登录'))
    }

    // 显示错误信息（使用后端返回的 msg，避免出现“请求失败”）
    const errorMsg = msg || '请求失败'
    const error = new Error(errorMsg) as Error & { response?: any }
    error.response = response
    if (!response.config?.silent) {
      ElMessage.error(errorMsg)
    }
    return Promise.reject(error)
  },
  (error) => {
    // 处理网络错误
    let message = '网络请求失败，请检查网络连接'
    if (error.response) {
      const { status, data } = error.response
      switch (status) {
        case 400:
          message = (data && data.msg) || '请求参数错误'
          break
        case 401:
          message = '登录已过期，请重新登录'
          const userStore = useUserStore()
          userStore.logout(false)
          break
        case 403:
          message = '没有权限访问该资源'
          break
        case 404:
          message = '接口不存在，请确认后端已启动且地址正确 (http://localhost:8080)'
          break
        case 405:
          message = '请求方法不允许，请确认后端已重启并支持 CORS 预检'
          break
        case 500:
          message = (data && data.msg) || '服务器内部错误'
          break
        default:
          message = (data && data.msg) || '请求失败'
      }
    } else {
      // 无 response 多为连接被拒绝或跨域
      message = '无法连接后端，请确认已启动 (http://localhost:8080)'
    }
    if (!error.config?.silent) {
      ElMessage.error(message)
    }
    return Promise.reject(error)
  }
)

// 封装请求方法
const request = {
  get<T = any>(url: string, config?: AxiosRequestConfig): Promise<T> {
    return instance.get(url, config)
  },

  post<T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    return instance.post(url, data, config)
  },

  put<T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    return instance.put(url, data, config)
  },

  delete<T = any>(url: string, config?: AxiosRequestConfig): Promise<T> {
    return instance.delete(url, config)
  },
}

export { request }
 