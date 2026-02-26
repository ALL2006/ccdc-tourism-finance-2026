import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { analysisApi } from '@/api/analysis'
import { chatApi, type ChatMessage } from '@/api/chat'
import apiClient from '@/api'
import { useCompanyStore } from './company'
import { ElMessage } from 'element-plus'

export const useInvestorStore = defineStore('investor', () => {
  const companyStore = useCompanyStore()

  // ==================== 筛选状态 ====================
  const filterForm = ref({
    minHealthScore: 0,
    revenueRange: '',
    growthRateRange: ''
  })

  // ==================== 公司数据状态 ====================
  const companiesData = ref<Array<{
    company: typeof companyStore.companies[number]
    healthScore?: number
    healthLevel?: string
    revenue?: number
    revenueGrowth?: number
    netProfit?: number
    roe?: number
  }>>([])
  const loading = ref(false)

  // 筛选后的公司列表
  const filteredCompanies = computed(() => {
    return companiesData.value.filter(item => {
      if (filterForm.value.minHealthScore > 0 && item.healthScore !== undefined) {
        if (item.healthScore < filterForm.value.minHealthScore) return false
      }
      if (filterForm.value.revenueRange) {
        const revenue = item.revenue || 0
        const revenueInYi = revenue / 100000000
        if (filterForm.value.revenueRange === '0-5' && (revenueInYi < 0 || revenueInYi > 5)) return false
        if (filterForm.value.revenueRange === '5-10' && (revenueInYi <= 5 || revenueInYi > 10)) return false
        if (filterForm.value.revenueRange === '10-20' && (revenueInYi <= 10 || revenueInYi > 20)) return false
        if (filterForm.value.revenueRange === '20-50' && (revenueInYi <= 20 || revenueInYi > 50)) return false
        if (filterForm.value.revenueRange === '50-100' && (revenueInYi <= 50 || revenueInYi > 100)) return false
        if (filterForm.value.revenueRange === '100+' && revenueInYi <= 100) return false
      }
      if (filterForm.value.growthRateRange) {
        const growth = item.revenueGrowth || 0
        if (filterForm.value.growthRateRange === 'positive' && growth <= 0) return false
        if (filterForm.value.growthRateRange === 'high' && growth <= 20) return false
      }
      return true
    })
  })

  // 加载公司数据
  const loadCompaniesData = async () => {
    loading.value = true
    try {
      const promises = companyStore.companies.map(async (company) => {
        try {
          const result = await analysisApi.getFullAnalysis({ stock_code: company.stock_code })
          let revenue = 0
          if (result.financial.revenue !== undefined && result.financial.revenue !== null) {
            revenue = result.financial.revenue
          } else if (result.financial.profitability?.revenue) {
            revenue = result.financial.profitability.revenue
          }
          let netProfit = 0
          if (result.financial.net_profit !== undefined && result.financial.net_profit !== null) {
            netProfit = result.financial.net_profit
          } else if (result.financial.profitability?.net_margin && result.financial.profitability?.revenue) {
            netProfit = result.financial.profitability.revenue * result.financial.profitability.net_margin / 100
          }
          return {
            company,
            healthScore: result.financial.health_score,
            healthLevel: result.financial.health_level,
            revenue: revenue,
            revenueGrowth: result.financial.growth?.revenue_growth || 0,
            netProfit: netProfit,
            roe: result.financial.profitability?.roe
          }
        } catch (error) {
          return { company }
        }
      })
      companiesData.value = await Promise.all(promises)
    } catch (error) {
      ElMessage.error('加载公司数据失败')
    } finally {
      loading.value = false
    }
  }

  // 应用筛选
  const applyFilter = () => {
    // 筛选逻辑通过 computed 自动完成
  }

  // 重置筛选
  const resetFilter = () => {
    filterForm.value = {
      minHealthScore: 0,
      revenueRange: '',
      growthRateRange: ''
    }
  }

  // ==================== 对比功能状态 ====================
  const comparisonState = ref({
    isActive: false,
    loading: false,
    data: null as any,
    aiAnalysis: null as string | null,
    insights: null as string[] | null,
    error: null as string | null
  })

  // 开始对比
  const startComparison = async (params: { stockCodes: string[]; template: string }) => {
    comparisonState.value.isActive = true
    comparisonState.value.loading = true
    comparisonState.value.error = null

    try {
      const dataResponse = await apiClient.post('/comparison/data', {
        stock_codes: params.stockCodes
      })
      comparisonState.value.data = dataResponse.comparison_table

      if (params.stockCodes.length >= 2) {
        apiClient.post('/comparison/ai-analysis', {
          stock_codes: params.stockCodes,
          template: params.template
        }).then((aiResponse: any) => {
          if (aiResponse.success === false && aiResponse.ai_analysis) {
            const isError = aiResponse.ai_analysis.includes('失败') ||
                           aiResponse.ai_analysis.includes('错误') ||
                           aiResponse.ai_analysis.includes('配置') ||
                           aiResponse.ai_analysis.includes('配额')
            comparisonState.value.aiAnalysis = aiResponse.ai_analysis
            comparisonState.value.error = isError ? aiResponse.ai_analysis : null
          } else {
            comparisonState.value.aiAnalysis = aiResponse.ai_analysis
            comparisonState.value.error = null
          }
          comparisonState.value.insights = aiResponse.insights
        }).catch((err: any) => {
          console.error('AI分析失败:', err)
          comparisonState.value.error = 'AI分析服务暂时不可用，请稍后重试。可以先查看上方对比表格。'
          comparisonState.value.aiAnalysis = null
        }).finally(() => {
          comparisonState.value.loading = false
        })
      } else {
        comparisonState.value.loading = false
      }
    } catch (error: any) {
      ElMessage.error('获取对比数据失败')
      comparisonState.value.loading = false
      comparisonState.value.error = '获取对比数据失败，请稍后重试'
    }
  }

  // 重置对比
  const resetComparison = () => {
    comparisonState.value = {
      isActive: false,
      loading: false,
      data: null,
      aiAnalysis: null,
      insights: null,
      error: null
    }
  }

  // ==================== 聊天功能状态 ====================
  const chatMessages = ref<ChatMessage[]>([])
  const chatSessionId = ref<string>('')
  const chatSending = ref(false)
  const currentAgent = ref<string>('')
  const showQuickQuestions = ref(true)

  // 快捷问题列表
  const quickQuestions = [
    { text: '黄山旅游的ROE是多少？', type: 'finance' },
    { text: '峨眉山最近的股价走势？', type: 'market' },
    { text: '哪家公司健康度最高？', type: 'finance' },
    { text: '对比黄山和峨眉山的净利润', type: 'finance' },
    { text: '中青旅的ESG表现如何？', type: 'finance' },
    { text: '疫情后哪些公司恢复最快？', type: 'finance' }
  ]

  // 发送消息
  const sendMessage = async (message: string) => {
    const msg = message.trim()
    if (!msg || chatSending.value) return

    showQuickQuestions.value = false
    addMessage('user', msg)
    chatSending.value = true
    currentAgent.value = 'router'

    try {
      const response = await chatApi.sendMessage({
        message: msg,
        session_id: chatSessionId.value || undefined
      })

      if (response.session_id) {
        chatSessionId.value = response.session_id
        localStorage.setItem('investor_chat_session_id', response.session_id)
      }

      let detectedAgent = 'finance'
      if (response.reply.includes('股价') || response.reply.includes('行情') ||
          response.reply.includes('收盘') || response.reply.includes('涨跌') ||
          response.reply.includes('成交量') || response.reply.includes('K线')) {
        detectedAgent = 'market'
      } else if (response.reply.includes('可以为您解答以下两类问题')) {
        detectedAgent = 'unknown'
      }

      currentAgent.value = detectedAgent
      addMessage('assistant', response.reply, detectedAgent)

    } catch (error) {
      console.error('[Chat] API请求失败:', error)
      ElMessage.error('发送消息失败，请稍后重试')
    } finally {
      chatSending.value = false
      setTimeout(() => {
        currentAgent.value = ''
      }, 2000)
    }
  }

  // 添加消息
  const addMessage = (role: 'user' | 'assistant', content: string, agent?: string) => {
    chatMessages.value.push({
      id: `${Date.now()}-${Math.random().toString(36).slice(2, 11)}`,
      role,
      content,
      timestamp: new Date().toISOString(),
      agent
    })
  }

  // 新建对话
  const newChat = () => {
    chatMessages.value = []
    chatSessionId.value = ''
    localStorage.removeItem('investor_chat_session_id')
    showQuickQuestions.value = true
    addMessage('assistant', `您好！我是文旅财报智能体，可以为您解答文旅企业的财务和行情问题。

**支持的查询类型：**
- 财务指标：营收、利润、ROE、ROA、负债率等
- 健康度评分：综合评估企业经营状况
- ESG分析：环境、社会、治理表现
- 行情数据：股价走势、成交量、涨跌幅

您可以直接用自然语言提问。`)
    ElMessage.success('已创建新对话')
  }

  // 初始化聊天
  const initChat = () => {
    const savedSessionId = localStorage.getItem('investor_chat_session_id')
    if (savedSessionId) {
      chatSessionId.value = savedSessionId
    }
    if (chatMessages.value.length === 0) {
      addMessage('assistant', `您好！我是文旅财报智能体，可以为您解答文旅企业的财务和行情问题。

**支持的查询类型：**
- 财务指标：营收、利润、ROE、ROA、负债率等
- 健康度评分：综合评估企业经营状况
- ESG分析：环境、社会、治理表现
- 行情数据：股价走势、成交量、涨跌幅

您可以直接用自然语言提问，例如："黄山旅游的财务表现如何？"`)
    }
  }

  return {
    // 筛选
    filterForm,
    applyFilter,
    resetFilter,

    // 公司数据
    companiesData,
    filteredCompanies,
    loading,
    loadCompaniesData,

    // 对比
    comparisonState,
    startComparison,
    resetComparison,

    // 聊天
    chatMessages,
    chatSessionId,
    chatSending,
    currentAgent,
    showQuickQuestions,
    quickQuestions,
    sendMessage,
    newChat,
    initChat
  }
})
