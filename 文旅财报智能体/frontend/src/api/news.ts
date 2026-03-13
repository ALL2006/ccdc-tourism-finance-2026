/**
 * 实时资讯API
 *
 * 提供市场行情、资讯列表、投资日历等功能的前端API封装
 */

import apiClient from '.'

// ==================== 类型定义 ====================

/** 股票行情数据 */
export interface StockQuote {
  stock_code: string
  company_name: string
  company_type: string
  current_price: number
  change_amount: number
  change_pct: number
  volume: number
  turnover_rate: number
  market_cap: number
}

/** 市场速览响应 */
export interface MarketOverview {
  stocks: StockQuote[]
  summary: {
    up_count: number
    down_count: number
    flat_count: number
    avg_change: number
    best_performer: string | null
    worst_performer: string | null
  }
  update_time: string
  data_date: string  // 股票数据日期
}

/** 资讯类别 */
export type NewsCategory = 'company' | 'industry' | 'policy'

/** 资讯重要性 */
export type NewsImportance = 'high' | 'medium' | 'low'

/** 资讯条目 */
export interface NewsItem {
  id: number
  title: string
  category: NewsCategory
  category_name: string
  company?: string
  importance: NewsImportance
  source: string
  publish_time: string
  time_ago: string
  summary: string
  url?: string
}

/** 资讯列表响应 */
export interface NewsListResponse {
  news: NewsItem[]
  total: number
  category?: string
}

/** 日历事件类型 */
export type CalendarEventType = '财报发布' | '股东大会' | '财报预约' | '财报周期' | '分红派息' | '行业数据' | '投资者关系'

/** 日历事件 */
export interface CalendarEvent {
  id: number
  date: string
  title: string
  company?: string
  type: CalendarEventType
  importance: NewsImportance
  description: string
}

/** 投资日历响应 */
export interface InvestmentCalendar {
  events: CalendarEvent[]
  grouped: {
    high: CalendarEvent[]
    medium: CalendarEvent[]
    low: CalendarEvent[]
  }
  total: number
  query_days: number
}

/** 资讯摘要响应 */
export interface NewsSummary {
  market_status: string
  up_count: number
  down_count: number
  hot_news: NewsItem[]
  news_count: number
  last_update: string
}

// ==================== API方法 ====================

export const newsApi = {
  /**
   * 获取市场速览
   */
  async getMarketOverview(): Promise<MarketOverview> {
    const response = await apiClient.get('/news/market')
    return response.data
  },

  /**
   * 获取资讯列表
   * @param category 资讯类别（可选）
   * @param limit 返回数量
   */
  async getNewsList(category?: NewsCategory, limit: number = 20): Promise<NewsListResponse> {
    const params = new URLSearchParams()
    if (category) params.append('category', category)
    params.append('limit', limit.toString())

    const response = await apiClient.get(`/news/list?${params.toString()}`)
    return response.data
  },

  /**
   * 获取投资日历
   * @param days 查询未来天数
   */
  async getInvestmentCalendar(days: number = 60): Promise<InvestmentCalendar> {
    const response = await apiClient.get(`/news/calendar?days=${days}`)
    return response.data
  },

  /**
   * 获取资讯摘要
   */
  async getNewsSummary(): Promise<NewsSummary> {
    const response = await apiClient.get('/news/summary')
    return response.data
  }
}

export default newsApi
