import { defineStore } from 'pinia'
import { ref, computed, reactive } from 'vue'
import { useCompanyStore } from './company'
import { analysisApi } from '@/api/analysis'
import { esgApi } from '@/api/esg'
import { reportApi } from '@/api/report'
import { ElMessage } from 'element-plus'

export const useEnterpriseStore = defineStore('enterprise', () => {
  const companyStore = useCompanyStore()

  // ==================== 选中的公司 ====================
  const selectedCompanyCode = ref<string>('')

  // ==================== 加载状态 ====================
  const loading = ref(false)
  const companyData = ref<any>(null)
  const esgData = ref<any>(null)

  // 导出状态
  const exporting = reactive({
    report: false,
    excel: false
  })

  // ==================== 计算属性 ====================
  const companyStats = computed(() => {
    if (!companyData.value) return null

    const financial = companyData.value.financial || {}
    const risk = companyData.value.risk || {}

    return {
      healthScore: financial.health_score || 0,
      healthLevel: financial.health_level || 'unknown',
      riskLevel: risk.risk_level || 'unknown',
      riskCount: risk.risk_count || 0,
      revenue: financial.revenue || 0,
      revenueGrowth: financial.growth?.revenue_growth || 0,
      netProfit: financial.net_profit || 0,
      debtRatio: financial.solvency?.debt_ratio || 0,
      currentRatio: financial.solvency?.current_ratio || 0,
      roe: financial.profitability?.roe || 0,
      roa: financial.profitability?.roa || 0
    }
  })

  // 改进建议
  const improvementSuggestions = computed(() => {
    if (!companyData.value) return []

    const suggestions = []
    const stats = companyStats.value

    if (!stats) return suggestions

    if (stats.healthScore < 50) {
      suggestions.push({
        type: 'warning' as const,
        icon: 'Warning',
        title: '健康度较低',
        description: '公司财务健康状况较差，建议重点关注现金流和负债率问题'
      })
    }

    if (stats.riskLevel === 'high') {
      suggestions.push({
        type: 'error' as const,
        icon: 'Warning',
        title: '高风险预警',
        description: '发现多项风险指标，建议加强风险管控'
      })
    }

    return suggestions
  })

  // ==================== 方法 ====================

  // 加载公司数据
  const loadCompanyData = async () => {
    if (!selectedCompanyCode.value) return

    loading.value = true
    try {
      const [fullResult, esgResult] = await Promise.all([
        analysisApi.getFullAnalysis({ stock_code: selectedCompanyCode.value }),
        esgApi.getESGAnalysis({ stock_code: selectedCompanyCode.value })
      ])

      companyData.value = fullResult
      esgData.value = esgResult
    } catch (error) {
      ElMessage.error('加载公司数据失败')
    } finally {
      loading.value = false
    }
  }

  // 选择公司
  const selectCompany = (code: string) => {
    selectedCompanyCode.value = code
    loadCompanyData()
  }

  // 跳转到智能问答
  const goToChat = (question: string) => {
    const encodedQuestion = encodeURIComponent(question)
    window.open(`/chat?q=${encodedQuestion}`, '_blank')
  }

  // 导出诊断报告（PDF）
  const exportDiagnosticReport = async () => {
    exporting.report = true
    try {
      const companyName = companyStore.getCompanyByCode(selectedCompanyCode.value)?.company_name || '公司'
      const date = new Date().toISOString().split('T')[0]

      await reportApi.exportFinancialPDF(
        selectedCompanyCode.value,
        `${companyName}_诊断报告_${date}.pdf`
      )

      ElMessage.success({
        message: `${companyName}诊断报告已生成`,
        duration: 2000,
        showClose: true
      })
    } catch (error: any) {
      console.error('导出报告失败:', error)
      ElMessage.error({
        message: error.response?.data?.detail || '报告生成失败，请稍后重试',
        duration: 3000,
        showClose: true
      })
    } finally {
      exporting.report = false
    }
  }

  // 导出财务数据（Excel）
  const exportFinancialData = async () => {
    exporting.excel = true
    try {
      const companyName = companyStore.getCompanyByCode(selectedCompanyCode.value)?.company_name || '公司'
      const date = new Date().toISOString().split('T')[0]

      await reportApi.exportFinancialExcel(
        selectedCompanyCode.value,
        `${companyName}_财务数据_${date}.xlsx`
      )

      ElMessage.success(`${companyName}财务数据已导出`)
    } catch (error: any) {
      console.error('导出失败:', error)
      ElMessage.error(error.response?.data?.detail || '导出失败，请稍后重试')
    } finally {
      exporting.excel = false
    }
  }

  // 初始化（选择第一家公司）
  const init = () => {
    if (companyStore.companies.length > 0) {
      selectedCompanyCode.value = companyStore.companies[0].stock_code
      loadCompanyData()
    }
  }

  return {
    // 状态
    selectedCompanyCode,
    loading,
    companyData,
    esgData,
    exporting,
    companyStats,
    improvementSuggestions,

    // 方法
    selectCompany,
    loadCompanyData,
    goToChat,
    exportDiagnosticReport,
    exportFinancialData,
    init
  }
})
