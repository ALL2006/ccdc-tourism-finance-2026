import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useCompanyStore } from './company'
import { analysisApi } from '@/api/analysis'
import { ElMessage } from 'element-plus'

export const useRegulatorStore = defineStore('regulator', () => {
  const companyStore = useCompanyStore()

  // ==================== 状态 ====================
  const loading = ref(false)
  const industryData = ref<any[]>([])
  const riskData = ref<any>(null)
  const searchKeyword = ref('')

  // ==================== 计算属性 ====================

  // 行业统计数据
  const industryStats = computed(() => {
    if (!industryData.value.length) return null

    const highRiskCount = industryData.value.filter(item => item.riskLevel === 'high').length
    const warningCount = industryData.value.filter(item => item.riskLevel === 'medium').length
    const healthyCount = industryData.value.filter(item => item.riskLevel === 'low').length

    return {
      totalCompanies: companyStore.companies.length,
      avgHealthScore: industryData.value.reduce((sum, item) => sum + (item.healthScore || 0), 0) / industryData.value.length || 0,
      highRiskCount,
      warningCount,
      healthyCount
    }
  })

  // 风险热力图数据
  const riskHeatmapData = computed(() => {
    return industryData.value.map(item => ({
      name: item.company?.company_name || '',
      value: item.healthScore || 0,
      riskLevel: item.riskLevel
    }))
  })

  // 搜索过滤后的行业数据
  const filteredIndustryData = computed(() => {
    if (!searchKeyword.value) return industryData.value

    const keyword = searchKeyword.value.toLowerCase()
    return industryData.value.filter(item => {
      return item.company?.company_name?.toLowerCase().includes(keyword) ||
             item.company?.stock_code?.toLowerCase().includes(keyword)
    })
  })

  // ==================== 方法 ====================

  // 加载行业数据
  const loadIndustryData = async () => {
    loading.value = true
    try {
      const promises = companyStore.companies.map(async (company) => {
        try {
          const result = await analysisApi.getFullAnalysis({ stock_code: company.stock_code })
          return {
            company,
            healthScore: result.financial.health_score,
            healthLevel: result.financial.health_level,
            riskLevel: result.risk.risk_level,
            riskCount: result.risk.risk_count,
            revenue: result.financial.profitability?.revenue || 0,
            netProfit: result.financial.profitability?.net_profit || 0,
            roe: result.financial.profitability?.roe || 0
          }
        } catch (error) {
          return null
        }
      })

      const results = await Promise.all(promises)
      industryData.value = results.filter(r => r !== null) as any[]

      // 计算风险数据
      riskData.value = {
        highRiskCompanies: results.filter(r => r && r.riskLevel === 'high').map(r => r!.company),
        warningCompanies: results.filter(r => r && r.riskLevel === 'medium').map(r => r!.company)
      }
    } catch (error) {
      ElMessage.error('加载行业数据失败')
    } finally {
      loading.value = false
    }
  }

  // 跳转到智能问答
  const goToChat = (question: string) => {
    const encodedQuestion = encodeURIComponent(question)
    window.open(`/chat?q=${encodedQuestion}`, '_blank')
  }

  // 导出报告
  const exportReport = () => {
    ElMessage.success('报告导出功能开发中...')
  }

  // 初始化
  const init = () => {
    loadIndustryData()
  }

  return {
    // 状态
    loading,
    industryData,
    riskData,
    searchKeyword,

    // 计算属性
    industryStats,
    riskHeatmapData,
    filteredIndustryData,

    // 方法
    loadIndustryData,
    goToChat,
    exportReport,
    init
  }
})
