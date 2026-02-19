<script setup lang="ts">
import { onMounted, ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  ElRow,
  ElCol,
  ElSelect,
  ElOption,
  ElButton,
  ElCard,
  ElDescriptions,
  ElDescriptionsItem,
  ElTable,
  ElTableColumn,
  ElEmpty,
  ElMessage,
  ElSkeleton,
  ElDivider,
  ElAlert
} from 'element-plus'
import { ArrowLeft, Refresh } from '@element-plus/icons-vue'
import HealthGauge from '@/components/HealthGauge.vue'
import RiskBadge from '@/components/RiskBadge.vue'
import MetricCard from '@/components/MetricCard.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import EChartComponent from '@/components/EChartComponent.vue'
import CalculationDetail from '@/components/CalculationDetail.vue'
import TrendCharts from '@/components/TrendCharts.vue'
import { useCompanyStore } from '@/stores/company'
import { useAnalysisStore } from '@/stores/analysis'
import { analysisApi } from '@/api/analysis'
import type { HistoryTrendData } from '@/api/types'
import { formatPercent, formatAmount, formatSign } from '@/utils/format'
import { getRadarChartOption } from '@/utils/chart'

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

// 雷达图数据
const radarChartData = computed<Record<string, number>>(() => {
  const data = analysisStore.currentAnalysis
  if (!data) return {}

  // 根据财务数据计算各维度得分
  const financial = data.financial
  const tourism = data.tourism
  const risk = data.risk

  return {
    '盈利能力': financial.profitability.roe * 5, // ROE转换为0-100
    '成长性': Math.max(0, financial.growth.revenue_growth + 50), // 转换为正数
    '偿债能力': financial.solvency.current_ratio * 30,
    '文旅特色': tourism.tourism_score,
    '风险控制': risk.risk_level === 'low' ? 90 : risk.risk_level === 'medium' ? 60 : 30
  }
})

// 返回首页
const goBack = () => {
  router.push('/')
}

// 刷新数据
const refreshData = async () => {
  if (!selectedStockCode.value) {
    ElMessage.warning('请先选择公司')
    return
  }
  await loadAnalysisData(selectedStockCode.value)
}

// 加载分析数据
const loadAnalysisData = async (stockCode: string) => {
  loading.value = true
  try {
    const result = await analysisApi.getFullAnalysis({ stock_code: stockCode })
    analysisStore.setCurrentAnalysis(result)
    companyStore.setSelectedCompany(stockCode)

    // 加载历史趋势数据
    try {
      historyTrend.value = await analysisApi.getHistoryTrend({ stock_code: stockCode })
    } catch (trendError) {
      console.error('加载历史趋势失败:', trendError)
    }
  } catch (error) {
    ElMessage.error('加载分析数据失败')
    analysisStore.setError('加载分析数据失败')
  } finally {
    loading.value = false
  }
}

// 组件挂载时加载数据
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

// 监听公司选择变化
watch(selectedStockCode, (newCode) => {
  if (newCode) {
    loadAnalysisData(newCode)
  }
})
</script>

<template>
  <div class="analysis-view fade-in">
    <!-- 页面头部 -->
    <div class="page-header">
      <ElButton :icon="ArrowLeft" @click="goBack">返回</ElButton>
      <ElSelect
        v-model="selectedStockCode"
        placeholder="选择公司"
        style="width: 200px; margin-left: 16px"
      >
        <ElOption
          v-for="company in companyStore.companies"
          :key="company.stock_code"
          :label="company.company_name"
          :value="company.stock_code"
        />
      </ElSelect>
      <ElButton :icon="Refresh" @click="refreshData" style="margin-left: auto">刷新</ElButton>
    </div>

    <!-- 加载状态 -->
    <LoadingSpinner v-if="loading" text="正在加载分析数据..." />

    <!-- 分析结果 -->
    <template v-else-if="analysisStore.currentAnalysis">
      <ElRow :gutter="16">
        <!-- 左侧：健康度和雷达图 -->
        <ElCol :xs="24" :md="8">
          <ElCard class="analysis-card">
            <template #header>
              <span class="card-title">企业健康度</span>
            </template>
            <div class="gauge-container">
              <HealthGauge
                :score="analysisStore.currentAnalysis.financial.health_score"
                :level="analysisStore.currentAnalysis.financial.health_level"
              />
            </div>
          </ElCard>

          <ElCard class="analysis-card">
            <template #header>
              <span class="card-title">多维分析</span>
            </template>
            <EChartComponent :option="getRadarChartOption(radarChartData)" style="height: 300px" />
          </ElCard>
        </ElCol>

        <!-- 右侧：详细指标 -->
        <ElCol :xs="24" :md="16">
          <!-- 基本信息 -->
          <ElCard class="analysis-card">
            <template #header>
              <span class="card-title">企业信息</span>
            </template>
            <ElDescriptions :column="3" border>
              <ElDescriptionsItem label="公司名称">
                {{ analysisStore.currentAnalysis.company.company_name }}
              </ElDescriptionsItem>
              <ElDescriptionsItem label="股票代码">
                {{ analysisStore.currentAnalysis.company.stock_code.toUpperCase() }}
              </ElDescriptionsItem>
              <ElDescriptionsItem label="公司类型">
                {{ analysisStore.currentAnalysis.company.company_type }}
              </ElDescriptionsItem>
            </ElDescriptions>
          </ElCard>

          <!-- 盈利能力 -->
          <ElCard class="analysis-card">
            <template #header>
              <span class="card-title">盈利能力</span>
            </template>
            <ElRow :gutter="16">
              <ElCol :xs="12" :sm="6">
                <MetricCard
                  title="净资产收益率"
                  :value="formatPercent(analysisStore.currentAnalysis.financial.profitability.roe)"
                  icon="money"
                />
              </ElCol>
              <ElCol :xs="12" :sm="6">
                <MetricCard
                  title="总资产收益率"
                  :value="formatPercent(analysisStore.currentAnalysis.financial.profitability.roa)"
                  icon="money"
                />
              </ElCol>
              <ElCol :xs="12" :sm="6">
                <MetricCard
                  title="毛利率"
                  :value="formatPercent(analysisStore.currentAnalysis.financial.profitability.gross_margin)"
                  icon="data"
                />
              </ElCol>
              <ElCol :xs="12" :sm="6">
                <MetricCard
                  title="净利率"
                  :value="formatPercent(analysisStore.currentAnalysis.financial.profitability.net_margin)"
                  icon="data"
                />
              </ElCol>
            </ElRow>
          </ElCard>

          <!-- 成长性 -->
          <ElCard class="analysis-card">
            <template #header>
              <span class="card-title">成长性</span>
            </template>
            <ElRow :gutter="16">
              <ElCol :xs="12" :sm="6">
                <MetricCard
                  title="营收增长"
                  :value="formatPercent(analysisStore.currentAnalysis.financial.growth.revenue_growth)"
                  :trend="analysisStore.currentAnalysis.financial.growth.revenue_growth"
                  icon="trend"
                />
              </ElCol>
              <ElCol :xs="12" :sm="6">
                <MetricCard
                  title="利润增长"
                  :value="formatPercent(analysisStore.currentAnalysis.financial.growth.profit_growth)"
                  :trend="analysisStore.currentAnalysis.financial.growth.profit_growth"
                  icon="trend"
                />
              </ElCol>
            </ElRow>
          </ElCard>

          <!-- 偿债能力 -->
          <ElCard class="analysis-card">
            <template #header>
              <span class="card-title">偿债能力</span>
            </template>
            <ElRow :gutter="16">
              <ElCol :xs="12" :sm="8">
                <MetricCard
                  title="资产负债率"
                  :value="formatPercent(analysisStore.currentAnalysis.financial.solvency.debt_ratio)"
                  icon="data"
                />
              </ElCol>
              <ElCol :xs="12" :sm="8">
                <MetricCard
                  title="权益比率"
                  :value="formatPercent(analysisStore.currentAnalysis.financial.solvency.equity_ratio)"
                  icon="data"
                />
              </ElCol>
              <ElCol :xs="12" :sm="8">
                <MetricCard
                  title="流动比率"
                  :value="analysisStore.currentAnalysis.financial.solvency.current_ratio.toFixed(2)"
                  icon="data"
                />
              </ElCol>
            </ElRow>
          </ElCard>

          <!-- 风险评估 -->
          <ElCard class="analysis-card">
            <template #header>
              <div class="card-header-with-badge">
                <span class="card-title">风险评估</span>
                <RiskBadge :level="analysisStore.currentAnalysis.risk.risk_level" />
              </div>
            </template>
            <div class="risk-summary">
              检测到 <strong>{{ analysisStore.currentAnalysis.risk.risk_count }}</strong> 项风险
            </div>
            <ElTable
              v-if="analysisStore.currentAnalysis.risk.risks.length > 0"
              :data="analysisStore.currentAnalysis.risk.risks"
              style="margin-top: 16px"
            >
              <ElTableColumn prop="type" label="风险类型" width="120" />
              <ElTableColumn prop="level" label="等级" width="80">
                <template #default="{ row }">
                  <RiskBadge :level="row.level" size="small" />
                </template>
              </ElTableColumn>
              <ElTableColumn prop="description" label="描述" />
              <ElTableColumn prop="suggestion" label="建议" />
            </ElTable>
            <ElEmpty
              v-else
              description="暂无风险"
              :image-size="80"
              style="margin-top: 16px"
            />
          </ElCard>

          <!-- 文旅特色分析 -->
          <ElCard class="analysis-card">
            <template #header>
              <span class="card-title">文旅特色分析</span>
            </template>
            <ElRow :gutter="16">
              <ElCol :xs="24" :sm="12">
                <div class="tourism-metric">
                  <div class="metric-label">疫情恢复率</div>
                  <div class="metric-value">
                    {{ formatPercent(analysisStore.currentAnalysis.tourism.recovery.recovery_rate) }}
                  </div>
                  <div class="metric-status">
                    {{ analysisStore.currentAnalysis.tourism.recovery.status }}
                  </div>
                </div>
              </ElCol>
              <ElCol :xs="24" :sm="12">
                <div class="tourism-metric">
                  <div class="metric-label">文旅特色评分</div>
                  <div class="metric-value">
                    {{ analysisStore.currentAnalysis.tourism.tourism_score.toFixed(0) }}
                  </div>
                  <div class="metric-status">
                    {{ analysisStore.currentAnalysis.tourism.trend.trend }}
                  </div>
                </div>
              </ElCol>
            </ElRow>
          </ElCard>

          <!-- 历史趋势 -->
          <ElCard v-if="historyTrend.periods && historyTrend.periods.length > 0"
                  class="analysis-card trend-card">
            <template #header>
              <span class="card-title">📈 历史趋势分析（{{ historyTrend.periods.length }}期数据）</span>
            </template>
            <TrendCharts :trend="historyTrend" />
          </ElCard>

          <!-- 计算详情 -->
          <ElCard v-if="analysisStore.currentAnalysis?.financial?.calculation_breakdown"
                  class="analysis-card calculation-detail-card">
            <template #header>
              <span class="card-title">🧮 计算详情</span>
            </template>
            <CalculationDetail
              :breakdown="analysisStore.currentAnalysis.financial.calculation_breakdown"
              :data-source="analysisStore.currentAnalysis.financial.data_source"
            />
          </ElCard>

          <!-- 综合评价 -->
          <ElCard class="analysis-card">
            <template #header>
              <span class="card-title">综合评价</span>
            </template>
            <p class="summary-text">
              {{ analysisStore.currentAnalysis.summary.evaluation }}
            </p>
          </ElCard>

          <!-- 数据来源与评分标准 -->
          <ElCard class="analysis-card benchmark-card">
            <template #header>
              <span class="card-title">📊 评分基准与数据来源</span>
            </template>
            <div class="benchmark-content">
              <h4 class="benchmark-section-title">财务指标基准</h4>
              <el-row :gutter="16" class="benchmark-grid">
                <el-col :xs="12" :sm="8">
                  <div class="benchmark-item">
                    <span class="benchmark-label">ROE基准</span>
                    <span class="benchmark-value">10%</span>
                    <span class="benchmark-source">龙头企业平均水平(7%-15%)</span>
                  </div>
                </el-col>
                <el-col :xs="12" :sm="8">
                  <div class="benchmark-item">
                    <span class="benchmark-label">毛利率基准</span>
                    <span class="benchmark-value">27.85%</span>
                    <span class="benchmark-source">42家文旅集团财务均值</span>
                  </div>
                </el-col>
                <el-col :xs="12" :sm="8">
                  <div class="benchmark-item">
                    <span class="benchmark-label">资产负债率基准</span>
                    <span class="benchmark-value">61%</span>
                    <span class="benchmark-source">2024年旅游行业中位数</span>
                  </div>
                </el-col>
              </el-row>
              <el-divider />
              <h4 class="benchmark-section-title">数据来源</h4>
              <ul class="benchmark-sources">
                <li>新世纪评级：《文旅基础设施与运营行业2024年信用回顾与2025年展望》</li>
                <li>联合资信：《2024年旅游行业运行分析》</li>
                <li>2024年文旅集团财务分析报告（42家样本）</li>
                <li>国家统计局：2024年国内旅游市场数据</li>
              </ul>
              <el-alert
                type="info"
                :closable="false"
                show-icon
                style="margin-top: 12px"
              >
                注：本系统评分基准基于文旅行业权威研究报告和上市公司财务数据，仅供参考，不构成投资建议。
              </el-alert>
            </div>
          </ElCard>
        </ElCol>
      </ElRow>
    </template>

    <!-- 无数据状态 -->
    <ElEmpty v-else description="暂无分析数据" />
  </div>
</template>

<style scoped lang="scss">
.analysis-view {
  .page-header {
    display: flex;
    align-items: center;
    margin-bottom: var(--spacing-lg);
  }

  .gauge-container {
    height: 250px;
  }

  .analysis-card {
    margin-bottom: var(--spacing-md);

    .card-title {
      font-size: 16px;
      font-weight: 600;
      color: var(--text-primary);
    }

    .card-header-with-badge {
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
  }

  .risk-summary {
    font-size: 14px;
    color: var(--text-regular);

    strong {
      color: var(--color-risk-high);
      font-size: 18px;
    }
  }

  .tourism-metric {
    text-align: center;
    padding: var(--spacing-md);
    background-color: var(--bg-color);
    border-radius: var(--border-radius-md);

    .metric-label {
      font-size: 14px;
      color: var(--text-secondary);
      margin-bottom: var(--spacing-sm);
    }

    .metric-value {
      font-size: 32px;
      font-weight: 700;
      color: var(--color-tourism-primary);
      margin-bottom: var(--spacing-xs);
    }

    .metric-status {
      font-size: 13px;
      color: var(--text-regular);
    }
  }

  .summary-text {
    font-size: 14px;
    color: var(--text-regular);
    line-height: 1.8;
    margin: 0;
  }

  .calculation-detail-card {
    border-left: 3px solid var(--color-primary);
  }

  .trend-card {
    border-left: 3px solid #5470c6;
  }

  .benchmark-card {
    .benchmark-content {
      .benchmark-section-title {
        font-size: 15px;
        font-weight: 600;
        color: var(--text-primary);
        margin: 0 0 12px 0;
      }

      .benchmark-grid {
        margin-bottom: 16px;
      }

      .benchmark-item {
        display: flex;
        flex-direction: column;
        padding: 12px;
        background-color: var(--bg-color-page);
        border-radius: var(--border-radius-sm);

        .benchmark-label {
          font-size: 12px;
          color: var(--text-secondary);
          margin-bottom: 4px;
        }

        .benchmark-value {
          font-size: 20px;
          font-weight: 700;
          color: var(--color-primary);
          margin-bottom: 4px;
        }

        .benchmark-source {
          font-size: 11px;
          color: var(--text-secondary);
          line-height: 1.4;
        }
      }

      .benchmark-sources {
        font-size: 13px;
        color: var(--text-regular);
        line-height: 1.8;
        padding-left: 20px;
        margin: 0;

        li {
          margin-bottom: 4px;
        }
      }
    }
  }
}
</style>
