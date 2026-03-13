import { defineStore } from 'pinia'
import { ref, computed, watch } from 'vue'
import { dataApi, type DataSummary, type TableInfo, type TableData, type Statistics } from '@/api/data'
import { ElMessage } from 'element-plus'

export const useDataStore = defineStore('data', () => {
  // ==================== 状态 ====================
  const loading = ref(false)
  const summary = ref<DataSummary | null>(null)
  const tables = ref<TableInfo[]>([])
  const statistics = ref<Statistics | null>(null)

  // 数据表浏览
  const selectedTable = ref<string>('financial_data')
  const tableData = ref<TableData | null>(null)
  const tableLoading = ref(false)
  const tablePage = ref(1)
  const tablePageSize = ref(20)
  const stockCodeFilter = ref('')

  // 搜索
  const searchKeyword = ref('')
  const searchResults = ref<any>(null)
  const searching = ref(false)

  // ==================== 列名中文映射 ====================
  const columnLabels: Record<string, string> = {
    'id': 'ID',
    'stock_code': '股票代码',
    'company_name': '公司名称',
    'company_type': '公司类型',
    'listing_date': '上市日期',
    'created_at': '创建时间',
    'updated_at': '更新时间',
    'report_date': '报告日期',
    'report_type': '报告类型',
    'total_assets': '总资产',
    'total_liabilities': '总负债',
    'equity': '股东权益',
    'revenue': '营业收入',
    'net_profit': '净利润',
    'gross_profit_margin': '毛利率(%)',
    'operating_cash_flow': '经营现金流',
    'roe': 'ROE(%)',
    'roa': 'ROA(%)',
    'debt_to_asset_ratio': '资产负债率(%)',
    'current_ratio': '流动比率',
    'trade_date': '交易日期',
    'open_price': '开盘价',
    'high_price': '最高价',
    'low_price': '最低价',
    'close_price': '收盘价',
    'volume': '成交量',
    'amount': '成交额',
    'change_pct': '涨跌幅(%)',
    'turnover': '换手率(%)'
  }

  // ==================== 图标映射 ====================
  const iconMap: Record<string, any> = {
    'document': 'Document',
    'trend-charts': 'TrendCharts',
    'data-analysis': 'DataAnalysis',
    'calendar': 'Calendar',
    'money': 'Money',
    'coin': 'Coin'
  }

  // ==================== 计算属性 ====================

  const getColumnLabel = (columnName: string): string => {
    return columnLabels[columnName] || columnName
  }

  const getIcon = (iconName: string) => {
    return iconMap[iconName] || 'Document'
  }

  // 公司图表配置
  const companyChartOptions = computed(() => {
    if (!statistics.value) return {}

    const data = statistics.value.company_stats
    const description = statistics.value.chart_descriptions?.company_stats?.description || '每个公司的财务数据记录数'

    return {
      title: {
        text: '各公司财务数据记录数',
        subtext: description,
        subtextStyle: {
          color: '#909399',
          fontSize: 12
        },
        left: 'center'
      },
      tooltip: {
        trigger: 'axis' as const,
        axisPointer: { type: 'shadow' as const },
        formatter: (params: any) => {
          const item = params[0]
          return `${item.name}<br/>财务数据记录: <b>${item.value}</b> 条`
        }
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
      },
      xAxis: {
        type: 'category' as const,
        data: data.map(item => item.company_name),
        axisLabel: {
          rotate: 30,
          fontSize: 11
        }
      },
      yAxis: {
        type: 'value' as const,
        name: '记录数(条)',
        nameTextStyle: {
          fontSize: 11
        }
      },
      series: [{
        name: '财务数据记录数',
        type: 'bar' as const,
        data: data.map(item => item.record_count),
        itemStyle: {
          color: {
            type: 'linear' as const,
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: '#f093fb' },
              { offset: 1, color: '#f5576c' }
            ]
          }
        }
      }]
    }
  })

  const yearChartOptions = computed(() => {
    if (!statistics.value) return {}

    const data = statistics.value.year_distribution
    const description = statistics.value.chart_descriptions?.year_distribution?.description || '按年份统计的财务报告数量'

    return {
      title: {
        text: '各年度财务报告数量',
        subtext: description,
        subtextStyle: {
          color: '#909399',
          fontSize: 12
        },
        left: 'center'
      },
      tooltip: {
        trigger: 'axis' as const,
        formatter: (params: any) => {
          const item = params[0]
          return `${item.name}年<br/>财务报告: <b>${item.value}</b> 条`
        }
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
      },
      xAxis: {
        type: 'category' as const,
        data: data.map(item => item.year),
        axisLabel: {
          rotate: 45,
          fontSize: 10
        }
      },
      yAxis: {
        type: 'value' as const,
        name: '报告数(条)',
        nameTextStyle: {
          fontSize: 11
        }
      },
      series: [{
        name: '财务报告数量',
        type: 'line' as const,
        data: data.map(item => item.count),
        smooth: true,
        areaStyle: {
          color: {
            type: 'linear' as const,
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(240, 147, 251, 0.3)' },
              { offset: 1, color: 'rgba(240, 147, 251, 0.05)' }
            ]
          }
        },
        lineStyle: {
          color: '#f093fb',
          width: 2
        },
        itemStyle: {
          color: '#f093fb'
        }
      }]
    }
  })

  const dataTypeChartOptions = computed(() => {
    if (!statistics.value) return {}

    const data = statistics.value.table_distribution
    const description = statistics.value.chart_descriptions?.table_distribution?.description || '展示各数据表的记录数量'

    return {
      title: {
        text: '数据表记录分布',
        subtext: description,
        subtextStyle: {
          color: '#909399',
          fontSize: 12
        },
        left: 'center'
      },
      tooltip: {
        trigger: 'axis' as const,
        axisPointer: { type: 'shadow' as const },
        formatter: '{b}: <b>{c}</b> 条'
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
      },
      xAxis: {
        type: 'category' as const,
        data: data.map(item => item.table_name),
        axisLabel: {
          rotate: 30,
          fontSize: 11
        }
      },
      yAxis: {
        type: 'value' as const,
        name: '记录数'
      },
      series: [{
        name: '记录数',
        type: 'bar' as const,
        data: data.map(item => item.count),
        itemStyle: {
          color: {
            type: 'linear' as const,
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: '#f093fb' },
              { offset: 1, color: '#f5576c' }
            ]
          }
        }
      }]
    }
  })

  // ==================== 方法 ====================

  const loadSummary = async () => {
    try {
      summary.value = await dataApi.getSummary()
    } catch (error) {
      console.error('加载数据概览失败:', error)
    }
  }

  const loadTables = async () => {
    try {
      tables.value = await dataApi.getTables()
    } catch (error) {
      console.error('加载数据表列表失败:', error)
    }
  }

  const loadTableData = async () => {
    tableLoading.value = true
    try {
      tableData.value = await dataApi.getTableData(selectedTable.value, {
        page: tablePage.value,
        page_size: tablePageSize.value,
        stock_code: stockCodeFilter.value || undefined
      })
    } catch (error) {
      console.error('加载表数据失败:', error)
      ElMessage.error('加载表数据失败')
    } finally {
      tableLoading.value = false
    }
  }

  const loadStatistics = async () => {
    try {
      statistics.value = await dataApi.getStatistics()
    } catch (error) {
      console.error('加载统计数据失败:', error)
    }
  }

  const handleSearch = async () => {
    if (!searchKeyword.value.trim()) {
      ElMessage.warning('请输入搜索关键词')
      return
    }

    searching.value = true
    try {
      searchResults.value = await dataApi.search(searchKeyword.value)
    } catch (error) {
      console.error('搜索失败:', error)
      ElMessage.error('搜索失败')
    } finally {
      searching.value = false
    }
  }

  const handlePageChange = (page: number) => {
    tablePage.value = page
    loadTableData()
  }

  const handleSizeChange = (size: number) => {
    tablePageSize.value = size
    tablePage.value = 1
    loadTableData()
  }

  const handleTableSelect = (tableName: string) => {
    selectedTable.value = tableName
    tablePage.value = 1
    stockCodeFilter.value = ''
    loadTableData()
  }

  const refreshData = () => {
    loadSummary()
    loadTables()
    loadStatistics()
    loadTableData()
  }

  // 格式化函数
  const formatNumber = (value: any) => {
    if (value === null || value === undefined) return '-'
    if (typeof value === 'number') {
      const absValue = Math.abs(value)
      const sign = value < 0 ? '-' : ''

      if (absValue >= 100000000) {
        return sign + (absValue / 100000000).toFixed(2) + '亿'
      }
      if (absValue >= 10000) {
        return sign + (absValue / 10000).toFixed(2) + '万'
      }
      if (Number.isInteger(value)) {
        return value.toLocaleString()
      }
      return sign + absValue.toFixed(2)
    }
    return value
  }

  const formatValue = (value: any, column: string) => {
    if (value === null || value === undefined || value === '') return '-'

    const amountFields = ['revenue', 'net_profit', 'total_assets', 'total_liabilities', 'equity',
      'operating_cash_flow', 'volume', 'amount']

    if (amountFields.includes(column) && typeof value === 'number') {
      return formatNumber(value)
    }

    const percentFields = ['roe', 'roa', 'gross_profit_margin', 'debt_to_asset_ratio', 'change_pct', 'turnover']

    if (percentFields.includes(column) && typeof value === 'number') {
      return value.toFixed(2) + '%'
    }

    return value
  }

  // 初始化
  const init = async () => {
    loading.value = true
    try {
      await Promise.all([
        loadSummary(),
        loadTables(),
        loadStatistics()
      ])
      await loadTableData()
    } finally {
      loading.value = false
    }
  }

  // 监听筛选变化
  watch(stockCodeFilter, () => {
    tablePage.value = 1
    loadTableData()
  })

  return {
    // 状态
    loading,
    summary,
    tables,
    statistics,
    selectedTable,
    tableData,
    tableLoading,
    tablePage,
    tablePageSize,
    stockCodeFilter,
    searchKeyword,
    searchResults,
    searching,

    // 计算属性
    companyChartOptions,
    yearChartOptions,
    dataTypeChartOptions,

    // 方法
    getColumnLabel,
    getIcon,
    loadSummary,
    loadTables,
    loadTableData,
    loadStatistics,
    handleSearch,
    handlePageChange,
    handleSizeChange,
    handleTableSelect,
    refreshData,
    formatValue,
    init
  }
})
