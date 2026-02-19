/**
 * 格式化工具函数
 */

/**
 * 格式化百分比
 */
export function formatPercent(value: number, decimals: number = 2): string {
  if (isNaN(value)) return '-'
  return `${value.toFixed(decimals)}%`
}

/**
 * 格式化金额（单位：亿元）
 */
export function formatAmount(amount: number): string {
  if (isNaN(amount)) return '-'
  if (Math.abs(amount) >= 100000000) {
    return `${(amount / 100000000).toFixed(2)}亿元`
  } else if (Math.abs(amount) >= 10000) {
    return `${(amount / 10000).toFixed(2)}万元`
  }
  return amount.toLocaleString('zh-CN')
}

/**
 * 格式化比率（保留两位小数）
 */
export function formatRatio(value: number, decimals: number = 2): string {
  if (isNaN(value)) return '-'
  return value.toFixed(decimals)
}

/**
 * 格式化日期
 */
export function formatDate(dateStr: string): string {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  })
}

/**
 * 格式化日期时间
 */
export function formatDateTime(dateStr: string): string {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

/**
 * 获取健康等级颜色
 *
 * 健康等级定义（与后端保持一致）：
 * - 优秀：≥90分
 * - 良好：75-90分
 * - 中等：60-75分
 * - 一般：45-60分
 * - 较差：30-45分
 * - 很差：<30分
 */
export function getHealthLevelColor(level: string): string {
  const colorMap: Record<string, string> = {
    '优秀': '#52c41a',  // 绿色
    '良好': '#1890ff',  // 蓝色
    '中等': '#13c2c2',  // 青色
    '一般': '#faad14',  // 橙色
    '较差': '#f5222d',  // 红色
    '很差': '#8b0000'   // 深红色
  }
  return colorMap[level] || '#909399'
}

/**
 * 获取风险等级颜色
 */
export function getRiskLevelColor(level: 'high' | 'medium' | 'low'): string {
  const colorMap = {
    'high': '#f5222d',
    'medium': '#faad14',
    'low': '#52c41a'
  }
  return colorMap[level]
}

/**
 * 获取风险等级中文
 */
export function getRiskLevelText(level: 'high' | 'medium' | 'low'): string {
  const textMap = {
    'high': '高',
    'medium': '中',
    'low': '低'
  }
  return textMap[level]
}

/**
 * 格式化股票代码显示
 */
export function formatStockCode(code: string): string {
  return code.toUpperCase()
}

/**
 * 截断文本
 */
export function truncateText(text: string, maxLength: number = 100): string {
  if (!text) return ''
  if (text.length <= maxLength) return text
  return text.slice(0, maxLength) + '...'
}

/**
 * 判断数值正负
 */
export function getValueClass(value: number): string {
  if (value > 0) return 'trend-up'
  if (value < 0) return 'trend-down'
  return 'trend-flat'
}

/**
 * 格式化正负号
 */
export function formatSign(value: number, decimals: number = 2): string {
  if (isNaN(value)) return '-'
  const formatted = value.toFixed(decimals)
  return value > 0 ? `+${formatted}` : formatted
}
