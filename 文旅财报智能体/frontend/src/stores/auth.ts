import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import apiClient from '@/api'

// 用户角色类型
export type UserRole = 'investor' | 'enterprise' | 'regulator' | 'developer'

// 用户信息接口
export interface UserInfo {
  id: string
  username: string
  role: UserRole
  roleName: string
  avatar?: string
}

// 角色配置
export const ROLE_CONFIG: Record<UserRole, { name: string; route: string; icon: string; description: string }> = {
  investor: {
    name: '投资者',
    route: '/investor/overview',
    icon: 'TrendCharts',
    description: '投资决策支持，公司分析对比'
  },
  enterprise: {
    name: '企业管理者',
    route: '/enterprise/overview',
    icon: 'OfficeBuilding',
    description: '企业诊断优化，健康度评估'
  },
  regulator: {
    name: '监管机构',
    route: '/regulator/overview',
    icon: 'Management',
    description: '行业监控预警，合规分析'
  },
  developer: {
    name: '开发者',
    route: '/data/overview',
    icon: 'DataAnalysis',
    description: '全部权限，数据管理'
  }
}

export const useAuthStore = defineStore('auth', () => {
  // 状态
  const user = ref<UserInfo | null>(null)
  const token = ref<string | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  // 计算属性
  const isLoggedIn = computed(() => !!token.value && !!user.value)
  const userRole = computed(() => user.value?.role || null)
  const userName = computed(() => user.value?.username || '')
  const roleName = computed(() => user.value?.roleName || '')

  // 初始化：从localStorage恢复登录状态
  const init = () => {
    const savedToken = localStorage.getItem('auth_token')
    const savedUser = localStorage.getItem('auth_user')
    
    if (savedToken && savedUser) {
      try {
        token.value = savedToken
        user.value = JSON.parse(savedUser)
      } catch (e) {
        // 解析失败，清除存储
        logout()
      }
    }
  }

  // 登录
  const login = async (username: string, password: string): Promise<boolean> => {
    loading.value = true
    error.value = null

    try {
      const response = await apiClient.post('/auth/login', {
        username,
        password
      }) as any

      if (response.success && response.user && response.token) {
        // 保存用户信息和token
        user.value = response.user
        token.value = response.token

        // 持久化到localStorage
        localStorage.setItem('auth_token', response.token)
        localStorage.setItem('auth_user', JSON.stringify(response.user))

        return true
      } else {
        error.value = response.message || '登录失败'
        return false
      }
    } catch (e: any) {
      error.value = e.response?.data?.message || '网络错误，请稍后重试'
      return false
    } finally {
      loading.value = false
    }
  }

  // 游客登录
  const guestLogin = async (): Promise<boolean> => {
    loading.value = true
    error.value = null

    try {
      const response = await apiClient.post('/auth/guest') as any

      if (response.success && response.user && response.token) {
        // 保存用户信息和token
        user.value = response.user
        token.value = response.token

        // 持久化到localStorage
        localStorage.setItem('auth_token', response.token)
        localStorage.setItem('auth_user', JSON.stringify(response.user))

        return true
      } else {
        error.value = response.message || '游客登录失败'
        return false
      }
    } catch (e: any) {
      error.value = e.response?.data?.message || '网络错误，请稍后重试'
      return false
    } finally {
      loading.value = false
    }
  }

  // 登出
  const logout = () => {
    user.value = null
    token.value = null
    error.value = null
    localStorage.removeItem('auth_token')
    localStorage.removeItem('auth_user')
  }

  // 检查是否有权限访问某个路由
  const canAccess = (route: string): boolean => {
    if (!user.value) return false

    const role: UserRole = user.value.role

    // 开发者拥有所有权限
    if (role === 'developer') return true

    // 其他角色只能访问对应的模块
    if (route.startsWith('/investor') && role === 'investor') return true
    if (route.startsWith('/enterprise') && role === 'enterprise') return true
    if (route.startsWith('/regulator') && role === 'regulator') return true

    // 数据资产只有开发者可以访问
    if (route.startsWith('/data')) return role === 'developer'

    return false
  }

  // 获取默认跳转路由
  const getDefaultRoute = (): string => {
    if (!user.value) return '/login'
    return ROLE_CONFIG[user.value.role].route
  }

  return {
    // 状态
    user,
    token,
    loading,
    error,
    // 计算属性
    isLoggedIn,
    userRole,
    userName,
    roleName,
    // 方法
    init,
    login,
    guestLogin,
    logout,
    canAccess,
    getDefaultRoute
  }
})
