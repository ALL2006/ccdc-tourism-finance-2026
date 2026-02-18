import apiClient from './index'
import type { ChatRequest, ChatResponse } from './types'

/**
 * 聊天消息接口
 */
export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: string
}

/**
 * 智能对话API
 */
export const chatApi = {
  /**
   * 发送聊天消息
   */
  async sendMessage(params: ChatRequest): Promise<ChatResponse> {
    console.log('[API] 发送请求参数:', JSON.stringify(params))
    const response = await apiClient.post('/chat', params) // 修复：使用 params 而不是 data
    console.log('[API] 响应状态:', response.status)
    console.log('[API] 响应数据:', response.data ? JSON.stringify(response.data).substring(0, 100) : 'null')
    return response
  }
}

export default chatApi
