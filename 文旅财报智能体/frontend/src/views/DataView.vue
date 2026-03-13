<script setup lang="ts">
import { ref, onMounted, computed, watch } from 'vue'
import {
  ElRow, ElCol, ElCard, ElTabs, ElTabPane, ElTable, ElTableColumn,
  ElPagination, ElSelect, ElOption, ElInput, ElTag, ElEmpty, ElSkeleton,
  ElMessage, ElDescriptions, ElDescriptionsItem, ElProgress, ElStatistic,
  ElTooltip, ElButton, ElIcon
} from 'element-plus'
import {
  DataAnalysis, Document, TrendCharts, Calendar, Money, Coin,
  Present, Orange, Aim, Search, Refresh, Download, ChatDotRound
} from '@element-plus/icons-vue'
import EChartComponent from '@/components/EChartComponent.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import { dataApi, type DataSummary, type TableInfo, type TableData, type Statistics } from '@/api/data'

// ==================== 状态定义 ====================

const loading = ref(false)
const activeTab = ref('overview')

// 数据概览
const summary = ref<DataSummary | null>(null)

// 数据表列表
const tables = ref<TableInfo[]>([])

// 当前选中的表
const selectedTable = ref<string>('financial_data')
const tableData = ref<TableData | null>(null)
const tableLoading = ref(false)
const tablePage = ref(1)
const tablePageSize = ref(20)
const stockCodeFilter = ref('')

// 统计数据
const statistics = ref<Statistics | null>(null)

// 搜索
const searchKeyword = ref('')
const searchResults = ref<any>(null)
const searching = ref(false)

// ==================== 图标映射 ====================

const iconMap: Record<string, any> = {
  'office-building': Document,
  'trend-charts': TrendCharts,
  'data-line': TrendCharts,
  'calendar': Calendar,
  'document': Document,
  'money': Money,
  'coin': Coin,
  'data-analysis': DataAnalysis,
  'present': Present,
  'leaf': Orange,
  'aim': Aim,
  'chat-dot-round': ChatDotRound
}

const getIcon = (iconName: string) => {
  return iconMap[iconName] || Document
}

// ==================== 列名中文映射 ====================

const columnLabels: Record<string, string> = {
  // 通用字段
  'id': 'ID',
  'stock_code': '股票代码',
  'company_name': '公司名称',
  'company_type': '公司类型',
  'listing_date': '上市日期',
  'created_at': '创建时间',
  'updated_at': '更新时间',

  // 财务数据相关
  'report_date': '报告日期',
  'report_type': '报告类型',
  'total_assets': '总资产',
  'total_liabilities': '总负债',
  'equity': '股东权益',
  'owner_equities': '股东权益',
  'total_owner_equities': '股东权益合计',
  'revenue': '营业收入',
  'net_profit': '净利润',
  'gross_profit_margin': '毛利率(%)',
  'operating_cash_flow': '经营现金流',
  'roe': 'ROE(%)',
  'roa': 'ROA(%)',
  'debt_to_asset_ratio': '资产负债率(%)',
  'current_ratio': '流动比率',

  // 资产负债表
  'current_assets': '流动资产',
  'cash_equivalents': '货币资金',
  'accounts_receivable': '应收账款',
  'inventory': '存货',
  'other_current_assets': '其他流动资产',
  'non_current_assets': '非流动资产',
  'fixed_assets': '固定资产',
  'intangible_assets': '无形资产',
  'goodwill': '商誉',
  'long_term_investments': '长期投资',
  'current_liabilities': '流动负债',
  'accounts_payable': '应付账款',
  'short_term_borrowings': '短期借款',
  'non_current_liabilities': '非流动负债',
  'long_term_borrowings': '长期借款',
  'paid_in_capital': '实收资本',
  'retained_earnings': '未分配利润',

  // 利润表
  'total_operating_revenue': '营业总收入',
  'operating_revenue': '营业收入',
  'total_operating_cost': '营业总成本',
  'operating_cost': '营业成本',
  'sales_expense': '销售费用',
  'administrative_expense': '管理费用',
  'finance_expense': '财务费用',
  'operating_profit': '营业利润',
  'non_operating_income': '营业外收入',
  'non_operating_expense': '营业外支出',
  'total_profit': '利润总额',
  'income_tax_expense': '所得税费用',
  'basic_eps': '基本每股收益',
  'diluted_eps': '稀释每股收益',

  // 现金流量表
  'cash_recev_from_operating': '经营活动现金流入',
  'cash_paid_to_operating': '经营活动现金流出',
  'net_cash_from_operating': '经营活动净额',
  'cash_recev_from_investing': '投资活动现金流入',
  'cash_paid_to_investing': '投资活动现金流出',
  'net_cash_from_investing': '投资活动净额',
  'cash_recev_from_financing': '筹资活动现金流入',
  'cash_paid_to_financing': '筹资活动现金流出',
  'net_cash_from_financing': '筹资活动净额',
  'net_cash_increase': '现金净增加额',
  'cash_at_beginning': '期初现金',
  'cash_at_end': '期末现金',

  // 财务指标
  'net_profit_margin': '净利率(%)',
  'quick_ratio': '速动比率',
  'equity_multiplier': '权益乘数',
  'inventory_turnover': '存货周转率',
  'accounts_receivable_turnover': '应收账款周转率',
  'total_asset_turnover': '总资产周转率',
  'revenue_growth_rate': '营收增长率(%)',
  'profit_growth_rate': '利润增长率(%)',
  'total_asset_growth_rate': '资产增长率(%)',
  'operating_cash_flow_per_share': '每股经营现金流',
  'free_cash_flow': '自由现金流',

  // 股票行情
  'trade_date': '交易日期',
  'open_price': '开盘价',
  'high_price': '最高价',
  'low_price': '最低价',
  'close_price': '收盘价',
  'volume': '成交量',
  'amount': '成交额',
  'amplitude': '振幅(%)',
  'change_pct': '涨跌幅(%)',
  'change_amount': '涨跌额',
  'turnover': '换手率(%)',

  // 季度数据
  'year': '年份',
  'quarter': '季度',

  // 分红历史
  'dividend_year': '分红年度',
  'cash_dividend': '现金分红',
  'bonus_share_ratio': '送股比例',
  'capital_reserve_ratio': '公积金转增比例',
  'record_date': '股权登记日',
  'ex_dividend_date': '除权除息日',
  'payout_date': '派息日',
  'dividend_per_share': '每股股利',
  'announcement_date': '公告日期',

  // ESG数据
  'carbon_emissions': '碳排放量',
  'environmental_investment': '环保投资',
  'penalty_count': '环保处罚次数',
  'green_patents': '绿色专利数',
  'energy_consumption': '能源消耗',
  'renewable_energy_ratio': '可再生能源占比(%)',
  'employee_count': '员工人数',
  'social_security_ratio': '社保缴纳率(%)',
  'customer_satisfaction': '客户满意度',
  'community_investment': '社区投资',
  'employee_training_hours': '员工培训时长',
  'gender_diversity': '性别多样性(%)',
  'independent_directors': '独立董事数',
  'board_size': '董事会规模',
  'board_diversity': '董事会多样性(%)',
  'related_transactions': '关联交易额',
  'audit_opinion': '审计意见',
  'executive_turnover': '高管离职率(%)',
  'data_quality_score': '数据质量评分',
  'data_source_version': '数据来源版本',

  // ESG基准
  'industry': '行业',
  'e_avg': '环境平均分',
  's_avg': '社会平均分',
  'g_avg': '治理平均分',
  'sample_size': '样本数量',
  'data_source': '数据来源',

  // 对话记录
  'session_id': '会话ID',
  'role': '角色',
  'content': '内容',
  'timestamp': '时间戳',

  // 其他
  'type': '类型'
}

const getColumnLabel = (columnName: string): string => {
  return columnLabels[columnName] || columnName
}

// ==================== 数据加载 ====================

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

// ==================== 分页处理 ====================

const handlePageChange = (page: number) => {
  tablePage.value = page
  loadTableData()
}

const handleSizeChange = (size: number) => {
  tablePageSize.value = size
  tablePage.value = 1
  loadTableData()
}

// ==================== 表选择 ====================

const handleTableSelect = (tableName: string) => {
  selectedTable.value = tableName
  tablePage.value = 1
  stockCodeFilter.value = ''
  loadTableData()
}

// ==================== 刷新数据 ====================

const refreshData = () => {
  loadSummary()
  loadTables()
  loadStatistics()
  if (activeTab.value === 'tables') {
    loadTableData()
  }
}

// ==================== 图表配置 ====================

const companyChartOptions = computed(() => {
  if (!statistics.value) return {}

  const data = statistics.value.company_stats
  return {
    title: {
      text: '各公司数据记录数',
      left: 'center'
    },
    tooltip: {
      trigger: 'axis' as const,
      axisPointer: { type: 'shadow' as const }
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
        rotate: 30
      }
    },
    yAxis: {
      type: 'value' as const,
      name: '记录数'
    },
    series: [{
      name: '记录数',
      type: 'bar' as const,
      data: data.map(item => item.record_count),
      itemStyle: {
        color: {
          type: 'linear' as const,
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: '#667eea' },
            { offset: 1, color: '#764ba2' }
          ]
        }
      }
    }]
  }
})

const yearChartOptions = computed(() => {
  if (!statistics.value) return {}

  const data = statistics.value.year_distribution
  return {
    title: {
      text: '年度数据分布',
      left: 'center'
    },
    tooltip: {
      trigger: 'axis' as const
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
        rotate: 45
      }
    },
    yAxis: {
      type: 'value' as const,
      name: '记录数'
    },
    series: [{
      name: '记录数',
      type: 'line' as const,
      data: data.map(item => item.count),
      smooth: true,
      areaStyle: {
        color: {
          type: 'linear' as const,
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(102, 126, 234, 0.3)' },
            { offset: 1, color: 'rgba(102, 126, 234, 0.05)' }
          ]
        }
      },
      lineStyle: {
        color: '#667eea',
        width: 2
      },
      itemStyle: {
        color: '#667eea'
      }
    }]
  }
})

const tableDistributionChartOptions = computed(() => {
  if (!statistics.value) return {}

  const data = statistics.value.table_distribution
  return {
    title: {
      text: '数据表记录分布',
      left: 'center'
    },
    tooltip: {
      trigger: 'axis' as const,
      axisPointer: { type: 'shadow' as const },
      formatter: '{b}: {c} 条'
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

// ==================== 格式化函数 ====================

const formatNumber = (value: any) => {
  if (value === null || value === undefined) return '-'
  if (typeof value === 'number') {
    const absValue = Math.abs(value)
    const sign = value < 0 ? '-' : ''

    // 大于等于1亿
    if (absValue >= 100000000) {
      return sign + (absValue / 100000000).toFixed(2) + '亿'
    }
    // 大于等于1万
    if (absValue >= 10000) {
      return sign + (absValue / 10000).toFixed(2) + '万'
    }
    // 小于1万的数字，保留2位小数
    if (Number.isInteger(value)) {
      return value.toLocaleString()
    }
    return sign + absValue.toFixed(2)
  }
  return value
}

const formatValue = (value: any, column: string) => {
  if (value === null || value === undefined || value === '') return '-'

  // 金额相关字段
  const amountFields = ['revenue', 'net_profit', 'total_assets', 'total_liabilities', 'equity',
    'operating_cash_flow', 'current_assets', 'non_current_assets', 'current_liabilities',
    'operating_revenue', 'operating_cost', 'volume', 'amount']

  if (amountFields.includes(column) && typeof value === 'number') {
    return formatNumber(value)
  }

  // 百分比字段
  const percentFields = ['roe', 'roa', 'gross_profit_margin', 'net_profit_margin',
    'debt_to_asset_ratio', 'revenue_growth_rate', 'profit_growth_rate', 'change_pct', 'turnover']

  if (percentFields.includes(column) && typeof value === 'number') {
    return value.toFixed(2) + '%'
  }

  return value
}

// ==================== 生命周期 ====================

onMounted(async () => {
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
})

// 监听筛选变化
watch(stockCodeFilter, () => {
  tablePage.value = 1
  loadTableData()
})
</script>

<template>
  <div class="data-view">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2 class="page-title">数据资产中心</h2>
      <p class="page-subtitle">查看和管理项目中的所有数据资产，包括财务数据、行情数据、ESG数据等</p>
      <el-button type="primary" :icon="Refresh" @click="refreshData" style="margin-top: 12px;">
        刷新数据
      </el-button>
    </div>

    <LoadingSpinner v-if="loading" text="正在加载数据资产..." />

    <template v-else>
      <!-- 数据概览卡片 -->
      <el-row :gutter="20" class="summary-cards">
        <el-col :xs="24" :sm="12" :md="6">
          <el-card class="summary-card" shadow="hover">
            <div class="summary-icon total">
              <el-icon :size="32"><DataAnalysis /></el-icon>
            </div>
            <div class="summary-content">
              <div class="summary-value">{{ summary?.total_records?.toLocaleString() || 0 }}</div>
              <div class="summary-label">总记录数</div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6">
          <el-card class="summary-card" shadow="hover">
            <div class="summary-icon tables">
              <el-icon :size="32"><Document /></el-icon>
            </div>
            <div class="summary-content">
              <div class="summary-value">{{ tables.length }}</div>
              <div class="summary-label">数据表</div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6">
          <el-card class="summary-card" shadow="hover">
            <div class="summary-icon companies">
              <el-icon :size="32"><TrendCharts /></el-icon>
            </div>
            <div class="summary-content">
              <div class="summary-value">{{ summary?.companies?.length || 8 }}</div>
              <div class="summary-label">覆盖公司</div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6">
          <el-card class="summary-card" shadow="hover">
            <div class="summary-icon years">
              <el-icon :size="32"><Calendar /></el-icon>
            </div>
            <div class="summary-content">
              <div class="summary-value">32</div>
              <div class="summary-label">年份数据</div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 主要内容 -->
      <el-tabs v-model="activeTab" class="content-tabs">
        <!-- 数据概览 -->
        <el-tab-pane label="数据概览" name="overview">
          <el-row :gutter="20">
            <!-- 数据来源 -->
            <el-col :xs="24" :lg="12">
              <el-card class="info-card">
                <template #header>
                  <span class="card-title">数据来源</span>
                </template>
                <div class="data-sources">
                  <div v-for="(source, index) in summary?.data_sources" :key="index" class="source-item">
                    <el-tag :type="index === 0 ? 'primary' : index === 1 ? 'success' : 'warning'">
                      {{ source.split(' ')[0] }}
                    </el-tag>
                    <span class="source-desc">{{ source.split(' ').slice(1).join(' ') }}</span>
                  </div>
                </div>
              </el-card>
            </el-col>

            <!-- 数据时间范围 -->
            <el-col :xs="24" :lg="12">
              <el-card class="info-card">
                <template #header>
                  <span class="card-title">数据时间范围</span>
                </template>
                <el-descriptions :column="1" border>
                  <el-descriptions-item label="起始年份">{{ summary?.data_range?.start }}</el-descriptions-item>
                  <el-descriptions-item label="截止年份">{{ summary?.data_range?.end }}</el-descriptions-item>
                  <el-descriptions-item label="数据跨度">{{ summary?.data_range?.description }}</el-descriptions-item>
                </el-descriptions>
              </el-card>
            </el-col>
          </el-row>

          <!-- 统计图表 -->
          <el-row :gutter="20" style="margin-top: 20px;">
            <el-col :xs="24" :lg="8">
              <el-card>
                <EChartComponent
                  v-if="statistics"
                  :option="companyChartOptions"
                  style="height: 300px;"
                />
              </el-card>
            </el-col>
            <el-col :xs="24" :lg="8">
              <el-card>
                <EChartComponent
                  v-if="statistics"
                  :option="yearChartOptions"
                  style="height: 300px;"
                />
              </el-card>
            </el-col>
            <el-col :xs="24" :lg="8">
              <el-card>
                <EChartComponent
                  v-if="statistics"
                  :option="tableDistributionChartOptions"
                  style="height: 300px;"
                />
              </el-card>
            </el-col>
          </el-row>

          <!-- 公司列表 -->
          <el-card style="margin-top: 20px;">
            <template #header>
              <span class="card-title">覆盖公司列表</span>
            </template>
            <el-table :data="summary?.companies || []" stripe>
              <el-table-column prop="stock_code" label="股票代码" width="120" />
              <el-table-column prop="company_name" label="公司名称" />
              <el-table-column prop="company_type" label="公司类型" width="120">
                <template #default="{ row }">
                  <el-tag size="small">{{ row.company_type }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="listing_date" label="上市日期" width="120" />
            </el-table>
          </el-card>
        </el-tab-pane>

        <!-- 数据表浏览 -->
        <el-tab-pane label="数据表浏览" name="tables">
          <el-row :gutter="20">
            <!-- 表列表 -->
            <el-col :xs="24" :md="6">
              <el-card class="table-list-card">
                <template #header>
                  <span class="card-title">数据表 ({{ tables.length }})</span>
                </template>
                <div class="table-list">
                  <div
                    v-for="table in tables"
                    :key="table.name"
                    :class="['table-item', { active: selectedTable === table.name }]"
                    @click="handleTableSelect(table.name)"
                  >
                    <div class="table-icon">
                      <el-icon :size="20">
                        <component :is="getIcon(table.icon)" />
                      </el-icon>
                    </div>
                    <div class="table-info">
                      <div class="table-name">{{ table.display_name }}</div>
                      <div class="table-count">{{ table.record_count.toLocaleString() }} 条</div>
                    </div>
                  </div>
                </div>
              </el-card>
            </el-col>

            <!-- 表数据 -->
            <el-col :xs="24" :md="18">
              <el-card>
                <template #header>
                  <div class="table-header">
                    <span class="card-title">{{ tables.find(t => t.name === selectedTable)?.display_name }}</span>
                    <div class="table-actions">
                      <el-select
                        v-model="stockCodeFilter"
                        placeholder="按公司筛选"
                        clearable
                        style="width: 150px;"
                      >
                        <el-option
                          v-for="company in summary?.companies || []"
                          :key="company.stock_code"
                          :label="company.company_name"
                          :value="company.stock_code"
                        />
                      </el-select>
                    </div>
                  </div>
                </template>

                <el-skeleton :loading="tableLoading" :rows="10" animated>
                  <el-table
                    v-if="tableData"
                    :data="tableData.data"
                    stripe
                    max-height="500"
                    style="width: 100%"
                  >
                    <!-- 动态序号列 -->
                    <el-table-column
                      type="index"
                      label="序号"
                      width="70"
                      :index="(index: number) => (tablePage - 1) * tablePageSize + index + 1"
                      fixed="left"
                    />
                    <el-table-column
                      v-for="column in tableData.columns.filter((c: string) => c !== 'id').slice(0, 8)"
                      :key="column"
                      :prop="column"
                      :label="getColumnLabel(column)"
                      min-width="120"
                    >
                      <template #header>
                        <div class="column-header">
                          <span class="column-label">{{ getColumnLabel(column) }}</span>
                          <span class="column-name">{{ column }}</span>
                        </div>
                      </template>
                      <template #default="{ row }">
                        <el-tooltip :content="String(row[column])" placement="top" :disabled="!String(row[column]).length">
                          <span class="cell-value">{{ formatValue(row[column], column) }}</span>
                        </el-tooltip>
                      </template>
                    </el-table-column>
                  </el-table>

                  <div class="pagination-container" v-if="tableData">
                    <el-pagination
                      v-model:current-page="tablePage"
                      v-model:page-size="tablePageSize"
                      :total="tableData.total"
                      :page-sizes="[10, 20, 50, 100]"
                      layout="total, sizes, prev, pager, next, jumper"
                      @current-change="handlePageChange"
                      @size-change="handleSizeChange"
                    />
                  </div>
                </el-skeleton>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>

        <!-- 数据搜索 -->
        <el-tab-pane label="数据搜索" name="search">
          <el-card>
            <template #header>
              <span class="card-title">搜索数据</span>
            </template>
            <div class="search-container">
              <el-input
                v-model="searchKeyword"
                placeholder="输入公司名称或股票代码搜索..."
                size="large"
                clearable
                @keyup.enter="handleSearch"
              >
                <template #append>
                  <el-button :icon="Search" :loading="searching" @click="handleSearch">
                    搜索
                  </el-button>
                </template>
              </el-input>
            </div>

            <div v-if="searchResults" class="search-results">
              <div class="results-header">
                <span>找到 {{ searchResults.total }} 条结果</span>
              </div>

              <div v-if="searchResults.results.length > 0" class="results-list">
                <el-card
                  v-for="(result, index) in searchResults.results"
                  :key="index"
                  class="result-item"
                  shadow="hover"
                >
                  <div class="result-table">
                    <el-tag>{{ result.table }}</el-tag>
                  </div>
                  <div class="result-content">
                    <div v-for="(value, key) in result.data" :key="key" class="result-field">
                      <span class="field-label">{{ key }}:</span>
                      <span class="field-value">{{ value }}</span>
                    </div>
                  </div>
                </el-card>
              </div>

              <el-empty v-else description="未找到匹配的结果" />
            </div>
          </el-card>
        </el-tab-pane>

        <!-- 表结构 -->
        <el-tab-pane label="表结构说明" name="schema">
          <el-row :gutter="20">
            <el-col v-for="table in tables" :key="table.name" :xs="24" :md="12" :lg="8">
              <el-card class="schema-card" shadow="hover">
                <template #header>
                  <div class="schema-header">
                    <el-icon :size="20">
                      <component :is="getIcon(table.icon)" />
                    </el-icon>
                    <span>{{ table.display_name }}</span>
                  </div>
                </template>
                <div class="schema-content">
                  <p class="schema-desc">{{ table.description }}</p>
                  <div class="schema-meta">
                    <el-tag size="small" type="info">{{ table.record_count.toLocaleString() }} 条记录</el-tag>
                    <el-tag size="small" type="success">{{ table.time_range }}</el-tag>
                  </div>
                  <div class="schema-columns">
                    <span class="columns-label">主要字段:</span>
                    <div class="columns-list">
                      <el-tag
                        v-for="column in table.columns.slice(0, 6)"
                        :key="column"
                        size="small"
                        style="margin: 2px;"
                      >
                        {{ column }}
                      </el-tag>
                      <el-tag v-if="table.columns.length > 6" size="small" type="info">
                        +{{ table.columns.length - 6 }} 更多
                      </el-tag>
                    </div>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>
      </el-tabs>
    </template>
  </div>
</template>

<style scoped lang="scss">
.data-view {
  padding: var(--spacing-xl);
  max-width: 1400px;
  margin: 0 auto;

  .page-header {
    text-align: center;
    margin-bottom: var(--spacing-xl);

    .page-title {
      font-size: 28px;
      font-weight: 700;
      color: var(--text-primary);
      margin: 0 0 var(--spacing-sm) 0;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }

    .page-subtitle {
      font-size: 16px;
      color: var(--text-secondary);
      margin: 0;
    }
  }

  .summary-cards {
    margin-bottom: var(--spacing-xl);

    .summary-card {
      display: flex;
      align-items: center;
      padding: var(--spacing-md);

      .summary-icon {
        width: 64px;
        height: 64px;
        border-radius: var(--border-radius-lg);
        display: flex;
        align-items: center;
        justify-content: center;
        margin-right: var(--spacing-md);

        &.total {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
        }

        &.tables {
          background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
          color: white;
        }

        &.companies {
          background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
          color: white;
        }

        &.years {
          background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
          color: white;
        }
      }

      .summary-content {
        .summary-value {
          font-size: 28px;
          font-weight: 700;
          color: var(--text-primary);
        }

        .summary-label {
          font-size: 14px;
          color: var(--text-secondary);
        }
      }
    }
  }

  .content-tabs {
    .card-title {
      font-size: 16px;
      font-weight: 600;
      color: var(--text-primary);
    }

    .info-card {
      height: 100%;
      margin-bottom: var(--spacing-md);
    }

    .data-sources {
      .source-item {
        display: flex;
        align-items: center;
        gap: var(--spacing-sm);
        margin-bottom: var(--spacing-md);

        .source-desc {
          font-size: 14px;
          color: var(--text-regular);
        }
      }
    }
  }

  .table-list-card {
    .table-list {
      max-height: 600px;
      overflow-y: auto;

      .table-item {
        display: flex;
        align-items: center;
        gap: var(--spacing-sm);
        padding: var(--spacing-sm) var(--spacing-md);
        border-radius: var(--border-radius-md);
        cursor: pointer;
        transition: all 0.3s;
        margin-bottom: var(--spacing-xs);

        &:hover {
          background-color: var(--bg-color);
        }

        &.active {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;

          .table-count {
            color: rgba(255, 255, 255, 0.8);
          }
        }

        .table-icon {
          width: 36px;
          height: 36px;
          border-radius: var(--border-radius-md);
          background-color: var(--bg-color);
          display: flex;
          align-items: center;
          justify-content: center;
        }

        .table-info {
          flex: 1;

          .table-name {
            font-size: 14px;
            font-weight: 500;
          }

          .table-count {
            font-size: 12px;
            color: var(--text-secondary);
          }
        }
      }
    }
  }

  .table-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .pagination-container {
    display: flex;
    justify-content: flex-end;
    margin-top: var(--spacing-md);
    padding-top: var(--spacing-md);
    border-top: 1px solid var(--border-lighter);
  }

  .column-header {
    display: flex;
    flex-direction: column;
    gap: 2px;

    .column-label {
      font-weight: 600;
      color: var(--text-primary);
      font-size: 13px;
    }

    .column-name {
      font-size: 11px;
      color: var(--text-placeholder);
      font-weight: 400;
    }
  }

  .cell-value {
    display: inline-block;
    max-width: 150px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .search-container {
    max-width: 600px;
    margin: 0 auto var(--spacing-lg);
  }

  .search-results {
    .results-header {
      margin-bottom: var(--spacing-md);
      color: var(--text-secondary);
    }

    .results-list {
      .result-item {
        margin-bottom: var(--spacing-md);

        .result-table {
          margin-bottom: var(--spacing-sm);
        }

        .result-content {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
          gap: var(--spacing-sm);

          .result-field {
            .field-label {
              font-weight: 500;
              color: var(--text-secondary);
              margin-right: var(--spacing-xs);
            }

            .field-value {
              color: var(--text-primary);
            }
          }
        }
      }
    }
  }

  .schema-card {
    margin-bottom: var(--spacing-md);

    .schema-header {
      display: flex;
      align-items: center;
      gap: var(--spacing-sm);
      font-weight: 600;
    }

    .schema-content {
      .schema-desc {
        font-size: 14px;
        color: var(--text-regular);
        margin: 0 0 var(--spacing-sm) 0;
      }

      .schema-meta {
        display: flex;
        gap: var(--spacing-xs);
        margin-bottom: var(--spacing-sm);
      }

      .schema-columns {
        .columns-label {
          font-size: 13px;
          color: var(--text-secondary);
          display: block;
          margin-bottom: var(--spacing-xs);
        }

        .columns-list {
          display: flex;
          flex-wrap: wrap;
          gap: 4px;
        }
      }
    }
  }
}
</style>
