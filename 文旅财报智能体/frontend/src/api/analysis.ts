import apiClient from './index'
import type {
  StockCodeRequest,
  StockCodesRequest,
  FullAnalysisResponse,
  FinancialData,
  RiskData,
  TourismData,
  ComparisonResponse,
  HistoryTrendData
} from './types'

/**
 * 财务分析API
 */
export const analysisApi = {
  /**
   * 获取财务分析
   */
  async getFinancialAnalysis(params: StockCodeRequest): Promise<FinancialData> {
    return apiClient.post('/analysis/financial', params)
  },

  /**
   * 获取风险评估
   */
  async getRiskAnalysis(params: StockCodeRequest): Promise<RiskData> {
    return apiClient.post('/analysis/risk', params)
  },

  /**
   * 获取文旅特色分析
   */
  async getTourismAnalysis(params: StockCodeRequest): Promise<TourismData> {
    return apiClient.post('/analysis/tourism', params)
  },

  /**
   * 获取完整分析（财务+风险+文旅）
   */
  async getFullAnalysis(params: StockCodeRequest): Promise<FullAnalysisResponse> {
    return apiClient.post('/analysis/full', params)
  },

  /**
   * 多公司对比分析
   */
  async compareCompanies(params: StockCodesRequest): Promise<ComparisonResponse> {
    return apiClient.post('/analysis/compare', params)
  },

  /**
   * 获取历史趋势数据（32年数据：1993-2025）
   */
  async getHistoryTrend(params: StockCodeRequest): Promise<HistoryTrendData> {
    return apiClient.post('/analysis/history', params)
  },

  /**
   * 获取对比数据（不含AI分析）
   */
  async getComparisonData(params: StockCodesRequest): Promise<any> {
    return apiClient.post('/comparison/data', params)
  },

  /**
   * 获取AI对比分析
   */
  async getAIAnalysis(params: {
    stock_codes: string[]
    template: string
    include_ai_analysis?: boolean
  }): Promise<any> {
    return apiClient.post('/comparison/ai-analysis', params)
  }
}

export default analysisApi
