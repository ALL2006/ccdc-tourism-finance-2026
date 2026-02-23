<script setup lang="ts">
import { onMounted, ref, computed, watch, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElSelect, ElOption, ElButton, ElMessage, ElEmpty, ElTag } from 'element-plus'
import { Refresh, Calendar } from '@element-plus/icons-vue'
import TerminalHeader from '@/components/terminal/TerminalHeader.vue'
import TerminalMetricCard from '@/components/terminal/TerminalMetricCard.vue'
import TerminalDimensionBar from '@/components/terminal/TerminalDimensionBar.vue'
import TerminalDetailGrid from '@/components/terminal/TerminalDetailGrid.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import TrendCharts from '@/components/TrendCharts.vue'
import { useCompanyStore } from '@/stores/company'
import { useAnalysisStore } from '@/stores/analysis'
import { analysisApi } from '@/api/analysis'
import type { HistoryTrendData } from '@/api/types'
import type { MetricGroup } from '@/components/terminal/TerminalDetailGrid.vue'

const route = useRoute()
const router = useRouter()
const companyStore = useCompanyStore()
const analysisStore = useAnalysisStore()

const loading = ref(true)
const selectedStockCode = ref<string>('')
const historyTrend = ref<HistoryTrendData>({
  periods: [],
  revenue: [],
  net_profit: [],
  roe: [],
  roa: [],
  health_scores: []
})

// ==================== 年份选择 ====================
const availableYears = [2024, 2023, 2022, 2021, 2020]
const selectedYear = ref<number>(2024)
const reportPeriod = computed(() => `${selectedYear.value}年年报`)

// 趋势图展开状态
const showTrendChart = ref(false)

// ==================== 渐进式展示状态 ====================
const showHeader = ref(false)
const showMetrics = ref(false)
const visibleMetrics = ref(0)
const showDimensions = ref(false)
const showDetails = ref(false)
const showSummary = ref(false)
const showTrend = ref(false)

// 开始渐进式展示
const startProgressiveReveal = async () => {
  // 重置所有状态
  showHeader.value = false
  showMetrics.value = false
  visibleMetrics.value = 0
  showDimensions.value = false
  showDetails.value = false
  showSummary.value = false
  showTrend.value = false

  await nextTick()

  // Step 1: 头部
  setTimeout(() => {
    showHeader.value = true
  }, 100)

  // Step 2: 核心指标区域出现
  setTimeout(() => {
    showMetrics.value = true
  }, 300)

  // Step 3: 指标卡片逐个出现
  const metrics = coreMetrics.value
  metrics.forEach((_, index) => {
    setTimeout(() => {
      visibleMetrics.value = index + 1
    }, 400 + index * 120)
  })

  // Step 4: 维度面板
  setTimeout(() => {
    showDimensions.value = true
  }, 400 + metrics.length * 120 + 150)

  // Step 5: 详细指标
  setTimeout(() => {
    showDetails.value = true
  }, 400 + metrics.length * 120 + 300)

  // Step 6: 综合评价
  setTimeout(() => {
    showSummary.value = true
  }, 400 + metrics.length * 120 + 500)

  // Step 7: 历史趋势
  setTimeout(() => {
    showTrend.value = true
  }, 400 + metrics.length * 120 + 700)
}

// ==================== 计算属性 ====================

const companyInfo = computed(() => {
  return companyStore.companies.find(c => c.stock_code === selectedStockCode.value)
})

const listedYears = computed(() => {
  const code = selectedStockCode.value
  const listingDates: Record<string, number> = {
    'sh600054': 1997,
    'sz000888': 1997,
    'sz000430': 1996,
    'sh600138': 1997,
    'sz000978': 2000,
    'sh601888': 2009,
    'sz002033': 2004,
    'sh600593': 2002
  }
  const year = listingDates[code]
  return year ? new Date().getFullYear() - year : undefined
})

const dimensionDetails = computed(() => {
  const data = analysisStore.currentAnalysis
  if (!data) return []

  const financial = data.financial
  const tourism = data.tourism
  const risk = data.risk

  return [
    { name: '盈利能力', score: Math.min(100, financial.profitability.roe * 5), benchmark: 50 },
    { name: '成长性', score: Math.max(0, Math.min(100, financial.growth.revenue_growth + 50)), benchmark: 55 },
    { name: '偿债能力', score: Math.min(100, financial.solvency.current_ratio * 30), benchmark: 45 },
    { name: '文旅特色', score: tourism.tourism_score, benchmark: 65 },
    { name: '风险控制', score: risk.risk_level === 'low' ? 90 : risk.risk_level === 'medium' ? 60 : 30, benchmark: 60 }
  ]
})

const coreMetrics = computed(() => {
  const data = analysisStore.currentAnalysis
  if (!data) return []

  const financial = data.financial

  return [
    { label: '营业收入', value: financial.revenue ? (financial.revenue / 100000000).toFixed(1) : '--', unit: '亿', change: financial.growth?.revenue_growth },
    { label: '净利润', value: financial.net_profit ? (financial.net_profit / 100000000).toFixed(1) : '--', unit: '亿', change: financial.growth?.profit_growth },
    { label: 'ROE', value: financial.profitability?.roe?.toFixed(1) || '--', unit: '%', benchmark: 10 },
    { label: '营收增长', value: financial.growth?.revenue_growth?.toFixed(1) || '--', unit: '%' },
    { label: '资产负债率', value: financial.solvency?.debt_ratio?.toFixed(1) || '--', unit: '%', benchmark: 61, invertColors: true }
  ]
})

const detailGroups = computed<MetricGroup[]>(() => {
  const data = analysisStore.currentAnalysis
  if (!data) return []

  const financial = data.financial

  return [
    {
      title: '盈利能力',
      metrics: [
        { label: '净资产收益率(ROE)', value: financial.profitability?.roe?.toFixed(2) || '--', unit: '%' },
        { label: '总资产收益率(ROA)', value: financial.profitability?.roa?.toFixed(2) || '--', unit: '%' },
        { label: '销售毛利率', value: financial.profitability?.gross_margin?.toFixed(2) || '--', unit: '%' },
        { label: '销售净利率', value: financial.profitability?.net_margin?.toFixed(2) || '--', unit: '%' }
      ]
    },
    {
      title: '成长性指标',
      metrics: [
        { label: '营业收入增长率', value: financial.growth?.revenue_growth?.toFixed(1) || '--', unit: '%', trend: financial.growth?.revenue_growth },
        { label: '净利润增长率', value: financial.growth?.profit_growth?.toFixed(1) || '--', unit: '%', trend: financial.growth?.profit_growth }
      ]
    },
    {
      title: '偿债能力',
      metrics: [
        { label: '资产负债率', value: financial.solvency?.debt_ratio?.toFixed(1) || '--', unit: '%' },
        { label: '股东权益比率', value: financial.solvency?.equity_ratio?.toFixed(1) || '--', unit: '%' },
        { label: '流动比率', value: financial.solvency?.current_ratio?.toFixed(2) || '--' }
      ]
    }
  ]
})

const evaluation = computed(() => {
  return analysisStore.currentAnalysis?.summary?.evaluation || '暂无评价'
})

// ==================== 方法 ====================

const goBack = () => {
  router.push('/')
}

const refreshData = async () => {
  if (!selectedStockCode.value) {
    ElMessage.warning('请先选择公司')
    return
  }
  await loadAnalysisData(selectedStockCode.value)
}

const loadAnalysisData = async (stockCode: string) => {
  loading.value = true
  try {
    const result = await analysisApi.getFullAnalysis({ stock_code: stockCode })
    analysisStore.setCurrentAnalysis(result)
    companyStore.setSelectedCompany(stockCode)

    try {
      historyTrend.value = await analysisApi.getHistoryTrend({ stock_code: stockCode })
    } catch (trendError) {
      console.error('加载历史趋势失败:', trendError)
    }

    // 数据加载完成后，开始渐进式展示
    await nextTick()
    startProgressiveReveal()
  } catch (error) {
    ElMessage.error('加载分析数据失败')
    analysisStore.setError('加载分析数据失败')
  } finally {
    loading.value = false
  }
}

const toggleTrendChart = () => {
  showTrendChart.value = !showTrendChart.value
}

// ==================== 生命周期 ====================

onMounted(() => {
  const code = route.query.code as string
  if (code) {
    selectedStockCode.value = code
    loadAnalysisData(code)
  } else if (companyStore.companies.length > 0) {
    selectedStockCode.value = companyStore.companies[0].stock_code
    loadAnalysisData(selectedStockCode.value)
  }
})

watch(selectedStockCode, (newCode) => {
  if (newCode) {
    loadAnalysisData(newCode)
  }
})

// 监听年份变化
watch(selectedYear, () => {
  if (selectedStockCode.value) {
    loadAnalysisData(selectedStockCode.value)
  }
})
</script>

<template>
  <div class="analysis-page">
    <LoadingSpinner v-if="loading" text="正在加载分析数据..." />

    <template v-else-if="analysisStore.currentAnalysis">
      <!-- 顶部工具栏 -->
      <div class="toolbar">
        <div class="toolbar-left">
          <div class="toolbar-title">企业财务分析</div>
          <ElTag type="info" size="small" class="data-source-tag">
            <el-icon><Calendar /></el-icon>
            {{ reportPeriod }}
          </ElTag>
        </div>
        <div class="toolbar-actions">
          <ElSelect v-model="selectedYear" placeholder="选择年份" size="default" style="width: 110px">
            <ElOption
              v-for="year in availableYears"
              :key="year"
              :label="`${year}年`"
              :value="year"
            />
          </ElSelect>
          <ElSelect v-model="selectedStockCode" placeholder="切换公司" size="default" style="width: 160px">
            <ElOption
              v-for="company in companyStore.companies"
              :key="company.stock_code"
              :label="company.company_name"
              :value="company.stock_code"
            />
          </ElSelect>
          <ElButton :icon="Refresh" @click="refreshData">刷新</ElButton>
        </div>
      </div>

      <!-- 头部：公司信息 + 综合评分 -->
      <Transition name="fade-slide">
        <TerminalHeader
          v-if="showHeader"
          :company-name="companyInfo?.company_name || ''"
          :stock-code="selectedStockCode"
          :company-type="companyInfo?.company_type || ''"
          :listed-years="listedYears"
          :health-score="analysisStore.currentAnalysis.financial.health_score"
          :health-level="analysisStore.currentAnalysis.financial.health_level"
          :report-year="selectedYear"
          @back="goBack"
        />
      </Transition>

      <!-- 核心指标行 -->
      <div class="metrics-section" :class="{ visible: showMetrics }">
        <TransitionGroup name="metric-card">
          <TerminalMetricCard
            v-for="(metric, index) in coreMetrics.slice(0, visibleMetrics)"
            :key="index"
            :label="metric.label"
            :value="metric.value"
            :unit="metric.unit"
            :change="metric.change"
            :benchmark="metric.benchmark"
            :invert-colors="metric.invertColors"
          />
        </TransitionGroup>
      </div>

      <!-- 主内容区 -->
      <div class="main-section">
        <!-- 左侧：维度评估 -->
        <Transition name="fade-slide-left">
          <div v-if="showDimensions" class="dimensions-panel">
            <div class="panel-header">
              <span class="panel-title">维度评估</span>
              <span class="panel-subtitle">与行业基准对比</span>
            </div>
            <div class="panel-content">
              <TerminalDimensionBar
                v-for="(dim, index) in dimensionDetails"
                :key="index"
                :name="dim.name"
                :score="dim.score"
                :benchmark="dim.benchmark"
              />
            </div>
            <div class="panel-legend">
              <span class="legend-item"><span class="legend-line"></span>基准线</span>
              <span class="legend-item"><span class="legend-dot positive"></span>优于基准</span>
              <span class="legend-item"><span class="legend-dot negative"></span>低于基准</span>
            </div>
          </div>
        </Transition>

        <!-- 右侧：详细指标 -->
        <Transition name="fade-slide-right">
          <div v-if="showDetails" class="details-panel">
            <TerminalDetailGrid :groups="detailGroups" />
          </div>
        </Transition>
      </div>

      <!-- 综合评价 -->
      <Transition name="fade-slide-up">
        <div v-if="showSummary" class="summary-section">
          <div class="summary-header">综合评价</div>
          <div class="summary-content">{{ evaluation }}</div>
        </div>
      </Transition>

      <!-- 历史趋势 -->
      <Transition name="fade-slide-up">
        <div v-if="showTrend" class="trend-section">
          <div class="trend-header" @click="toggleTrendChart">
            <span class="trend-icon">{{ showTrendChart ? '▼' : '▶' }}</span>
            <span class="trend-title">历史趋势</span>
            <span class="trend-hint">{{ showTrendChart ? '收起' : '展开' }}</span>
          </div>
          <Transition name="expand">
            <div v-if="showTrendChart && historyTrend.periods.length > 0" class="trend-content">
              <TrendCharts :trend="historyTrend" />
            </div>
          </Transition>
          <div v-if="showTrendChart && historyTrend.periods.length === 0" class="trend-empty">
            暂无历史趋势数据
          </div>
        </div>
      </Transition>
    </template>

    <ElEmpty v-else description="暂无分析数据" />
  </div>
</template>

<style scoped lang="scss">
.analysis-page {
  min-height: 100vh;
  background: #f5f7fa;
  padding-bottom: 24px;

  // 动画定义
  .fade-slide-enter-active {
    transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
  }
  .fade-slide-enter-from {
    opacity: 0;
    transform: translateY(20px);
  }
  .fade-slide-enter-to {
    opacity: 1;
    transform: translateY(0);
  }

  .fade-slide-left-enter-active {
    transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
  }
  .fade-slide-left-enter-from {
    opacity: 0;
    transform: translateX(-30px);
  }

  .fade-slide-right-enter-active {
    transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
  }
  .fade-slide-right-enter-from {
    opacity: 0;
    transform: translateX(30px);
  }

  .fade-slide-up-enter-active {
    transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
  }
  .fade-slide-up-enter-from {
    opacity: 0;
    transform: translateY(20px);
  }

  .metric-card-enter-active {
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  }
  .metric-card-enter-from {
    opacity: 0;
    transform: translateY(15px) scale(0.95);
  }
  .metric-card-enter-to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }

  .expand-enter-active,
  .expand-leave-active {
    transition: all 0.3s ease;
    overflow: hidden;
  }
  .expand-enter-from,
  .expand-leave-to {
    opacity: 0;
    max-height: 0;
  }
  .expand-enter-to,
  .expand-leave-from {
    opacity: 1;
    max-height: 500px;
  }

  .toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 24px;
    background: #fff;
    border-bottom: 1px solid #f0f0f0;

    .toolbar-left {
      display: flex;
      align-items: center;
      gap: 16px;

      .toolbar-title {
        font-size: 16px;
        font-weight: 600;
        color: #1a1a1a;
      }

      .data-source-tag {
        display: flex;
        align-items: center;
        gap: 4px;
        background: #fff7e6;
        border-color: #ffd591;
        color: #d46b08;

        .el-icon {
          font-size: 12px;
        }
      }
    }

    .toolbar-actions {
      display: flex;
      gap: 12px;

      :deep(.el-button) {
        border-color: #d9d9d9;
        &:hover {
          border-color: #1890ff;
          color: #1890ff;
        }
      }
    }
  }

  .metrics-section {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 16px;
    padding: 16px 24px;
    opacity: 0;
    transition: opacity 0.3s ease;

    &.visible {
      opacity: 1;
    }

    @media (max-width: 1200px) { grid-template-columns: repeat(3, 1fr); }
    @media (max-width: 768px) { grid-template-columns: repeat(2, 1fr); }
    @media (max-width: 480px) { grid-template-columns: 1fr; }
  }

  .main-section {
    display: flex;
    gap: 16px;
    padding: 0 24px 16px;

    @media (max-width: 1024px) {
      flex-direction: column;
    }

    .dimensions-panel {
      width: 360px;
      flex-shrink: 0;
      background: #fff;
      border-radius: 8px;
      border: 1px solid #f0f0f0;
      display: flex;
      flex-direction: column;

      @media (max-width: 1024px) {
        width: 100%;
      }

      .panel-header {
        padding: 16px;
        border-bottom: 1px solid #f0f0f0;

        .panel-title {
          font-size: 15px;
          font-weight: 600;
          color: #1a1a1a;
        }
        .panel-subtitle {
          font-size: 12px;
          color: #8c8c8c;
          margin-left: 12px;
        }
      }

      .panel-content {
        padding: 0 16px;
        flex: 1;
      }

      .panel-legend {
        display: flex;
        gap: 16px;
        padding: 12px 16px;
        border-top: 1px solid #f0f0f0;
        background: #fafafa;
        border-radius: 0 0 8px 8px;

        .legend-item {
          display: flex;
          align-items: center;
          gap: 6px;
          font-size: 12px;
          color: #8c8c8c;

          .legend-line {
            width: 16px;
            height: 2px;
            background: #bfbfbf;
            position: relative;
            &::before {
              content: '';
              position: absolute;
              top: -3px;
              left: 50%;
              transform: translateX(-50%);
              border-left: 3px solid transparent;
              border-right: 3px solid transparent;
              border-top: 4px solid #bfbfbf;
            }
          }

          .legend-dot {
            width: 8px;
            height: 8px;
            border-radius: 2px;
            &.positive { background: #52c41a; }
            &.negative { background: #ff4d4f; }
          }
        }
      }
    }

    .details-panel {
      flex: 1;
      min-width: 0;
    }
  }

  .summary-section {
    margin: 0 24px 16px;
    background: #fff;
    border-radius: 8px;
    border: 1px solid #f0f0f0;
    padding: 16px 20px;

    .summary-header {
      font-size: 14px;
      font-weight: 600;
      color: #1890ff;
      margin-bottom: 8px;
    }

    .summary-content {
      font-size: 14px;
      color: #666;
      line-height: 1.8;
    }
  }

  .trend-section {
    margin: 0 24px;
    background: #fff;
    border-radius: 8px;
    border: 1px solid #f0f0f0;
    overflow: hidden;

    .trend-header {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 14px 20px;
      cursor: pointer;
      transition: background 0.2s;

      &:hover {
        background: #fafafa;
      }

      .trend-icon {
        font-size: 10px;
        color: #8c8c8c;
        width: 12px;
      }

      .trend-title {
        font-size: 14px;
        font-weight: 500;
        color: #1a1a1a;
      }

      .trend-hint {
        font-size: 12px;
        color: #bfbfbf;
        margin-left: auto;
      }
    }

    .trend-content {
      padding: 16px 20px;
      border-top: 1px solid #f0f0f0;
    }

    .trend-empty {
      padding: 32px;
      text-align: center;
      color: #8c8c8c;
      border-top: 1px solid #f0f0f0;
    }
  }

  :deep(.el-empty) {
    background: #fff;
    min-height: 50vh;
    display: flex;
    flex-direction: column;
    justify-content: center;
    margin: 24px;
    border-radius: 8px;
  }
}
</style>
