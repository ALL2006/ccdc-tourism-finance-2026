// ============================================
// API 类型定义
// 与后端 models.py 对应
// ============================================

// 支持的公司列表
export const SUPPORTED_COMPANIES = [
  { stockCode: 'sh600054', companyName: '黄山旅游', companyType: '景点旅游' },
  { stockCode: 'sz000888', companyName: '峨眉山A', companyType: '景点旅游' },
  { stockCode: 'sz002059', companyName: '云南旅游', companyType: '景点旅游' },
  { stockCode: 'sh600138', companyName: '中青旅', companyType: '旅行社' },
  { stockCode: 'sh601888', companyName: '中国中免', companyType: '旅行社' },
  { stockCode: 'sz300144', companyName: '宋城演艺', companyType: '文化娱乐' },
  { stockCode: 'sz000069', companyName: '华侨城A', companyType: '文化娱乐' },
  { stockCode: 'sh600754', companyName: '锦江酒店', companyType: '酒店餐饮' }
] as const

// 公司类型
export type CompanyType = '景点旅游' | '旅行社' | '文化娱乐' | '酒店餐饮'

// 公司信息
export interface CompanyInfo {
  stock_code: string
  company_name: string
  company_type: CompanyType
  company_name_full?: string   // 公司全称
  listing_date?: string        // 上市日期
  established_date?: string    // 成立日期
  cultural_features?: string[] // 文化特色标签
  business_scope?: string      // 主营业务
  industry_tag?: string        // 行业标签
  company_highlight?: string   // 公司亮点
  service_areas?: string[]     // 服务领域
}

// 盈利能力
export interface Profitability {
  roe: number          // 净资产收益率 (%)
  roa: number          // 总资产收益率 (%)
  gross_margin: number // 毛利率 (%)
  net_margin: number   // 净利率 (%)
}

// 成长性
export interface Growth {
  revenue_growth: number  // 营收增长率 (%)
  profit_growth: number   // 净利润增长率 (%)
}

// 偿债能力
export interface Solvency {
  debt_ratio: number    // 资产负债率 (%)
  equity_ratio: number  // 权益比率 (%)
  current_ratio: number // 流动比率
}

// 计算项详情
export interface CalculationItem {
  name: string          // 指标名称
  actual: number        // 实际值
  benchmark: number     // 基准值
  score: number         // 得分
  max_score: number     // 满分
  formula?: string      // 计算公式说明
}

// 维度计算详情
export interface DimensionBreakdown {
  total_score: number   // 该维度总分
  max_score: number     // 该维度满分
  items: CalculationItem[]
}

// 数据来源信息
export interface DataSourceInfo {
  current_period: string  // 当前期次 (如 "2024-Q4")
  previous_period: string // 对比期次
  report_date: string    // 报告日期
}

// 财务分析数据
export interface FinancialData {
  health_score: number  // 健康度评分 (0-100)
  health_level: string  // 健康等级 ("优秀"/"良好"/"中等"/"一般"/"较差"/"很差")
  profitability: Profitability
  growth: Growth
  solvency: Solvency
  calculation_breakdown?: {
    profitability: DimensionBreakdown
    solvency: DimensionBreakdown
    growth: DimensionBreakdown
    efficiency: DimensionBreakdown
  }
  data_source?: DataSourceInfo
}

// 风险项
export interface RiskItem {
  type: string        // 风险类型
  level: 'high' | 'medium' | 'low'  // 风险等级
  description: string // 风险描述
  suggestion: string  // 应对建议
  impact: number      // 影响程度 (0-100)
}

// 风险分析数据
export interface RiskData {
  risk_count: number    // 检测到的风险数量
  risk_level: 'high' | 'medium' | 'low'  // 整体风险等级
  risks: RiskItem[]     // 风险项列表
  risk_summary: string  // 风险摘要
}

// 疫情恢复度
export interface Recovery {
  recovery_rate: number   // 恢复率 (%)
  status: string          // 恢复状态
  base_revenue: number    // 2019年基准营收
  current_revenue: number // 2024年当前营收
  revenue_gap: number     // 营收差距
}

// 营收波动
export interface Volatility {
  volatility: number   // 波动系数 (%)
  status: string       // 波动状态
  max_revenue: number  // 最高营收
  min_revenue: number  // 最低营收
  avg_revenue: number  // 平均营收
  revenue_range: number // 营收范围
}

// 增长趋势
export interface Trend {
  trend: string          // 趋势描述
  cagr: number          // 复合年均增长率 (%)
  latest_growth: number  // 最新增长率 (%)
  years_analyzed: number // 分析年数
}

// 文旅特色分析数据
export interface TourismData {
  tourism_score: number  // 文旅特色评分 (0-100)
  recovery: Recovery
  volatility: Volatility
  trend: Trend
}

// 综合分析摘要
export interface Summary {
  health_score: number
  health_level: string
  risk_level: 'high' | 'medium' | 'low'
  risk_count: number
  recovery_rate: number
  evaluation: string  // 综合评价
}

// 完整分析响应
export interface FullAnalysisResponse {
  success: boolean
  timestamp: string
  company: CompanyInfo
  financial: FinancialData
  risk: RiskData
  tourism: TourismData
  summary: Summary
}

// 对比数据
export interface ComparisonData {
  health_scores: Record<string, number>
  risk_levels: Record<string, string>
  recovery_rates: Record<string, number>
}

// 排名项
export interface RankingItem {
  stock_code: string
  score: number
  rank: number
}

// 排名数据
export interface RankingData {
  by_health_score: RankingItem[]
  best_company: string
  worst_company: string
}

// 对比分析响应
export interface ComparisonResponse {
  success: boolean
  timestamp: string
  results: Record<string, FullAnalysisResponse>
  comparison: ComparisonData
  ranking: RankingData
}

// 聊天响应
export interface ChatResponse {
  success: boolean
  timestamp: string
  reply: string
  session_id?: string
}

// 报告响应
export interface ReportResponse {
  success: boolean
  timestamp: string
  report: string
  company?: CompanyInfo
}

// API 请求类型
export interface StockCodeRequest {
  stock_code: string
  year?: number  // 可选的年份参数，用于筛选特定年份数据
}

export interface StockCodesRequest {
  stock_codes: string[]
}

export interface ChatRequest {
  message: string
  session_id?: string
}

// API 响应基础结构
export interface ApiResponse<T = any> {
  success: boolean
  timestamp: string
  data?: T
  message?: string
}

// 错误响应
export interface ErrorResponse {
  success: false
  message: string
  detail?: string
}

// 健康等级类型
export type HealthLevel = '优秀' | '良好' | '一般' | '较差'

// 风险等级类型
export type RiskLevel = 'high' | 'medium' | 'low'

// 风险等级中文映射
export const RISK_LEVEL_MAP: Record<RiskLevel, string> = {
  high: '高',
  medium: '中',
  low: '低'
}

// 健康等级颜色映射
export const HEALTH_LEVEL_COLORS: Record<HealthLevel, string> = {
  '优秀': '#52c41a',
  '良好': '#1890ff',
  '一般': '#faad14',
  '较差': '#f5222d'
}

// 风险等级颜色映射
export const RISK_LEVEL_COLORS: Record<RiskLevel, string> = {
  high: '#f5222d',
  medium: '#faad14',
  low: '#52c41a'
}

// ============================================
// ESG相关类型
// ============================================

// ESG评级
export type ESGRating = 'AAA' | 'AA' | 'A' | 'BBB' | 'BB'

// ESG分析响应
export interface ESGAnalysisResponse {
  stock_code: string
  company_name: string
  analysis_date: string
  esg_score: number
  esg_rating: ESGRating
  esg_level: string
  environmental_score: number
  social_score: number
  governance_score: number
  industry_percentile: number
  environmental_metrics: Record<string, MetricValue>
  social_metrics: Record<string, MetricValue>
  governance_metrics: Record<string, MetricValue>
  risks: ESGRiskItem[]
  data_sources: string[]
}

// ESG对比响应
export interface ESGCompareResponse {
  comparison: ESGComparisonItem[]
  summary: {
    highest: ESGComparisonItem
    lowest: ESGComparisonItem
    average: number
    count: number
  }
}

// ESG趋势响应
export interface ESGTrendResponse {
  stock_code: string
  company_name: string
  trend: ESGTrendItem[]
  summary: {
    start_year: number
    end_year: number
    start_score: number
    end_score: number
    change: number
    trend: 'improving' | 'declining' | 'stable'
  }
}

// ESG行业基准响应
export interface BenchmarkResponse {
  industry: string
  benchmarks: ESGBenchmarkItem[]
}

// ESG对比项
export interface ESGComparisonItem {
  stock_code: string
  company_name: string
  esg_score: number
  esg_rating: ESGRating
  environmental_score: number
  social_score: number
  governance_score: number
  industry_percentile: number
}

// ESG趋势项
export interface ESGTrendItem {
  year: number
  esg_score: number
  esg_rating: ESGRating
  environmental_score: number
  social_score: number
  governance_score: number
}

// ESG基准项
export interface ESGBenchmarkItem {
  year: number
  e_avg: number
  s_avg: number
  g_avg: number
  esg_avg: number
  sample_size: number
  data_source: string
}

// 指标值
export interface MetricValue {
  name: string
  value: number
  unit: string
  score: number
}

// ESG风险项
export interface ESGRiskItem {
  type: string
  level: 'high' | 'medium' | 'low'
  description: string
  suggestion: string
}

// ESG分析请求
export interface ESGAnalysisRequest {
  stock_code: string
  year?: number
}

// ESG对比请求
export interface ESGCompareRequest {
  stock_codes: string[]
  year?: number
}

// ESG趋势请求
export interface ESGTrendRequest {
  stock_code: string
  years?: number
}

// ESG等级颜色映射
export const ESG_RATING_COLORS: Record<ESGRating, string> = {
  AAA: '#67C23A',
  AA: '#409EFF',
  A: '#E6A23C',
  BBB: '#F56C6C',
  BB: '#909399'
}

// ============================================
// 历史趋势相关类型
// ============================================

// 历史趋势数据
export interface HistoryTrendData {
  periods: string[]       // 时间期次（1993-2025）
  revenue: number[]       // 营收趋势
  net_profit: number[]    // 净利润趋势
  roe: number[]           // ROE趋势
  roa: number[]           // ROA趋势
  health_scores: number[] // 健康度评分历史
}