import apiClient from './index'
import type {
  StockCodeRequest,
  StockCodesRequest,
  FullAnalysisResponse,
  FinancialData,
  RiskData,
  TourismData,
  ComparisonResponse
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
  }
}

export default analysisApi
