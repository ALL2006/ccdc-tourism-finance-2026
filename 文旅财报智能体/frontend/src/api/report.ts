import apiClient from './index'
import type { StockCodeRequest, ReportResponse } from './types'

/**
 * 报告生成API
 */
export const reportApi = {
  /**
   * 生成分析报告
   */
  async generateReport(params: StockCodeRequest): Promise<ReportResponse> {
    return apiClient.post('/report/generate', params)
  }
}

export default reportApi
