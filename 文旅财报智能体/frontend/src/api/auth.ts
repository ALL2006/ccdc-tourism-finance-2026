import apiClient from '.'

export interface LoginRequest {
  username: string
  password: string
}

export interface LoginResponse {
  success: boolean
  message: string
  user?: {
    id: string
    username: string
    role: string
    roleName: string
  }
  token?: string
}

export interface VerifyResponse {
  success: boolean
  user?: {
    id: string
    username: string
    role: string
    roleName: string
  }
}

export interface RoleConfig {
  name: string
  route: string
  icon: string
  description: string
}

export interface RolesResponse {
  success: boolean
  roles: Record<string, RoleConfig>
}

export const authApi = {
  /**
   * 登录
   */
  login: async (data: LoginRequest): Promise<LoginResponse> => {
    const response = await apiClient.post('/auth/login', data)
    return response as LoginResponse
  },

  /**
   * 验证Token
   */
  verify: async (token: string): Promise<VerifyResponse> => {
    const response = await apiClient.get('/auth/verify', {
      headers: {
        Authorization: `Bearer ${token}`
      }
    })
    return response as VerifyResponse
  },

  /**
   * 获取角色配置
   */
  getRoles: async (): Promise<RolesResponse> => {
    const response = await apiClient.get('/auth/roles')
    return response as RolesResponse
  }
}
