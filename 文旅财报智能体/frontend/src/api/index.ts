import axios, { type AxiosInstance, type AxiosError, type InternalAxiosRequestConfig } from 'axios'
import { ElMessage } from 'element-plus'

// API 基础配置
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

// 创建 Axios 实例
const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器 - 自动添加Token
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    // 从localStorage获取token
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
apiClient.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error: AxiosError) => {
    let message = '请求失败'

    if (error.response) {
      const status = error.response.status
      const data = error.response.data as any

      // 401未授权 - 清除token并跳转登录页
      if (status === 401) {
        localStorage.removeItem('auth_token')
        localStorage.removeItem('auth_user')
        // 如果不在登录页或首页，跳转到登录页
        if (!window.location.pathname.match(/^\/(login|\/)?$/)) {
          window.location.href = '/login'
        }
        message = '登录已过期，请重新登录'
      } else {
        switch (status) {
          case 400:
            message = data.message || '请求参数错误'
            break
          case 404:
            message = data.message || '请求的资源不存在'
            break
          case 422:
            message = data.detail || '数据验证失败'
            break
          case 500:
            message = data.message || '服务器内部错误'
            break
          default:
            message = data.message || `请求失败 (${status})`
        }
      }
    } else if (error.request) {
      message = '网络连接失败，请检查网络设置'
    } else {
      message = error.message || '未知错误'
    }

    ElMessage.error(message)
    return Promise.reject(error)
  }
)

export default apiClient
