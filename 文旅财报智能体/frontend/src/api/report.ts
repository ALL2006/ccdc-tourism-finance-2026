/**
 * 报告相关API
 * 用于生成分析报告、导出PDF/Excel文件
 */

import apiClient from './index'
import type { StockCodeRequest, ReportResponse } from './types'

export interface ExportReportParams {
  stock_code: string
  report_type?: 'financial' | 'esg'
  format?: 'pdf' | 'excel'
}

export interface ComparisonExportParams {
  stock_codes: string[]
  report_type?: 'financial' | 'esg'
}

/**
 * 下载文件的辅助函数
 */
function downloadBlob(blob: Blob, filename: string) {
  const url = window.URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  window.URL.revokeObjectURL(url)
}

/**
 * 获取API基础URL
 */
function getBaseURL(): string {
  return import.meta.env.VITE_API_BASE_URL || '/api'
}

/**
 * 报告生成API
 */
export const reportApi = {
  /**
   * 生成文字版分析报告
   */
  async generateReport(params: StockCodeRequest): Promise<ReportResponse> {
    return apiClient.post('/report/generate', params)
  },

  /**
   * 导出PDF报告（财务分析）
   */
  async exportFinancialPDF(stock_code: string, filename?: string): Promise<void> {
    // 直接使用axios避免响应拦截器影响blob处理
    const axios = (await import('axios')).default
    const response = await axios.post(`${getBaseURL()}/report/export/pdf`, { stock_code }, {
      responseType: 'blob',
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json'
      }
    })

    // 从响应头获取文件名
    const contentDisposition = response.headers['content-disposition'] || ''
    const defaultFilename = `${stock_code}_财务分析报告.pdf`
    let fileFilename = defaultFilename

    const matches = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/.exec(contentDisposition)
    if (matches != null && matches[1]) {
      fileFilename = matches[1].replace(/['"]/g, '')
    }

    downloadBlob(response.data, filename || fileFilename)
  },

  /**
   * 导出Excel报告（财务分析）
   */
  async exportFinancialExcel(stock_code: string, filename?: string): Promise<void> {
    // 直接使用axios避免响应拦截器影响blob处理
    const axios = (await import('axios')).default
    const response = await axios.post(`${getBaseURL()}/report/export/excel`, { stock_code }, {
      responseType: 'blob',
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json'
      }
    })

    // 从响应头获取文件名
    const contentDisposition = response.headers['content-disposition'] || ''
    const defaultFilename = `${stock_code}_财务分析报告.xlsx`
    let fileFilename = defaultFilename

    const matches = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/.exec(contentDisposition)
    if (matches != null && matches[1]) {
      fileFilename = matches[1].replace(/['"]/g, '')
    }

    downloadBlob(response.data, filename || fileFilename)
  },

  /**
   * 导出PDF报告（ESG分析）
   */
  async exportESGPDF(stock_code: string, filename?: string): Promise<void> {
    // 直接使用axios避免响应拦截器影响blob处理
    const axios = (await import('axios')).default
    const response = await axios.post(`${getBaseURL()}/report/export/esg/pdf`, { stock_code }, {
      responseType: 'blob',
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json'
      }
    })

    // 从响应头获取文件名
    const contentDisposition = response.headers['content-disposition'] || ''
    const defaultFilename = `${stock_code}_ESG分析报告.pdf`
    let fileFilename = defaultFilename

    const matches = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/.exec(contentDisposition)
    if (matches != null && matches[1]) {
      fileFilename = matches[1].replace(/['"]/g, '')
    }

    downloadBlob(response.data, filename || fileFilename)
  },

  /**
   * 导出Excel报告（ESG分析）
   */
  async exportESGExcel(stock_code: string, filename?: string): Promise<void> {
    // 直接使用axios避免响应拦截器影响blob处理
    const axios = (await import('axios')).default
    const response = await axios.post(`${getBaseURL()}/report/export/esg/excel`, { stock_code }, {
      responseType: 'blob',
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json'
      }
    })

    // 从响应头获取文件名
    const contentDisposition = response.headers['content-disposition'] || ''
    const defaultFilename = `${stock_code}_ESG分析报告.xlsx`
    let fileFilename = defaultFilename

    const matches = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/.exec(contentDisposition)
    if (matches != null && matches[1]) {
      fileFilename = matches[1].replace(/['"]/g, '')
    }

    downloadBlob(response.data, filename || fileFilename)
  }
}

export default reportApi
