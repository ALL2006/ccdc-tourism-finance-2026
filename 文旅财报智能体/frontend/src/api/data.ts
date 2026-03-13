/**
 * 数据查看API
 *
 * 提供数据资产概览、数据表浏览、数据查询等功能的前端API封装
 */

import apiClient from '.'

// ==================== 类型定义 ====================

export interface DataSummary {
  total_records: number
  tables: Record<string, number>
  companies: Array<{
    stock_code: string
    company_name: string
    company_type: string
    listing_date?: string
  }>
  data_range: {
    start: string
    end: string
    description: string
  }
  data_sources: string[]
}

export interface TableInfo {
  name: string
  display_name: string
  description: string
  record_count: number
  columns: string[]
  time_range: string
  icon: string
}

export interface TableData {
  table_name: string
  columns: string[]
  data: Record<string, any>[]
  total: number
  page: number
  page_size: number
}

export interface CompanyData {
  company_info: Record<string, any>
  financial_data: Record<string, any>[]
  stock_prices: Record<string, any>[]
  quarterly_data: Record<string, any>[]
}

export interface SearchResult {
  keyword: string
  results: Array<{
    table: string
    data: Record<string, any>
  }>
  total: number
}

export interface Statistics {
  company_stats: Array<{
    company_name: string
    record_count: number
  }>
  year_distribution: Array<{
    year: string
    count: number
  }>
  table_distribution: Array<{
    table_name: string
    count: number
  }>
  chart_descriptions?: {
    company_stats: {
      title: string
      description: string
    }
    year_distribution: {
      title: string
      description: string
    }
    table_distribution: {
      title: string
      description: string
    }
  }
}

// ==================== API方法 ====================

export const dataApi = {
  /**
   * 获取数据资产概览
   */
  async getSummary(): Promise<DataSummary> {
    return apiClient.get('/data/summary')
  },

  /**
   * 获取所有数据表信息
   */
  async getTables(): Promise<TableInfo[]> {
    return apiClient.get('/data/tables')
  },

  /**
   * 获取指定表的数据
   */
  async getTableData(
    tableName: string,
    params?: {
      page?: number
      page_size?: number
      stock_code?: string
    }
  ): Promise<TableData> {
    const queryParams = new URLSearchParams()
    if (params?.page) queryParams.append('page', params.page.toString())
    if (params?.page_size) queryParams.append('page_size', params.page_size.toString())
    if (params?.stock_code) queryParams.append('stock_code', params.stock_code)

    const query = queryParams.toString()
    return apiClient.get(`/data/table/${tableName}${query ? `?${query}` : ''}`)
  },

  /**
   * 获取指定公司的所有数据
   */
  async getCompanyData(stockCode: string): Promise<CompanyData> {
    return apiClient.get(`/data/company/${stockCode}`)
  },

  /**
   * 搜索数据
   */
  async search(keyword: string, tableName?: string): Promise<SearchResult> {
    const queryParams = new URLSearchParams()
    queryParams.append('keyword', keyword)
    if (tableName) queryParams.append('table_name', tableName)

    return apiClient.get(`/data/search?${queryParams.toString()}`)
  },

  /**
   * 获取数据统计信息
   */
  async getStatistics(): Promise<Statistics> {
    return apiClient.get('/data/statistics')
  }
}

export default dataApi
