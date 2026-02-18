import apiClient from './index'
import type {
    StockCodeRequest,
    StockCodesRequest,
    ESGAnalysisResponse,
    ESGCompareResponse,
    ESGTrendResponse,
    BenchmarkResponse
} from './types'

/**
 * ESG分析API
 */
export const esgApi = {
  /**
   * 获取ESG分析
   */
  async getESGAnalysis(params: StockCodeRequest): Promise<ESGAnalysisResponse> {
    return apiClient.post('/esg/analyze', params)
  },

  /**
   * 多公司ESG对比
   */
  async compareESG(params: StockCodesRequest): Promise<ESGCompareResponse> {
    return apiClient.post('/esg/compare', params)
  },

  /**
   * 导出ESG对比报告
   */
  async exportESGComparison(params: {
      stock_codes: string[]
      year?: number
      format?: 'excel' | 'pdf'
  }): Promise<Blob> {
    return apiClient.post('/esg/export/comparation', params, {
      responseType: 'blob'
    })
  },

  /**
   * 获取ESG趋势分析
   */
  async getESGTrend(params: {
    stock_code: string
    years?: number
  }): Promise<ESGTrendResponse> {
    return apiClient.post('/esg/trend', params)
  },

  /**
   * 获取行业基准
   */
  async getBenchmark(): Promise<BenchmarkResponse> {
    return apiClient.get('/esg/benchmark')
  }
}

export default esgApi
