<script setup lang="ts">
import { ref, computed, onMounted, reactive } from 'vue'
import {
  ElRow,
  ElCol,
  ElCard,
  ElSelect,
  ElIcon,
  ElButton,
  ElTabs,
  ElTabPane,
  ElEmpty,
  ElMessage,
  ElDescriptions,
  ElDescriptionsItem,
  ElTag,
  ElAlert,
  ElProgress,
  ElDivider
} from 'element-plus'
import { TrendCharts, Warning, OfficeBuilding, Document, Tickets, Download, DocumentChecked, Moon } from '@element-plus/icons-vue'
import HealthGauge from '@/components/HealthGauge.vue'
import RiskBadge from '@/components/RiskBadge.vue'
import MetricCard from '@/components/MetricCard.vue'
import ESGRadarChart from '@/components/ESGRadarChart.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import { useCompanyStore } from '@/stores/company'
import { analysisApi } from '@/api/analysis'
import { esgApi } from '@/api/esg'
import { reportApi } from '@/api/report'

// 导出状态管理
const exporting = reactive({
  report: false,
  excel: false
})

const companyStore = useCompanyStore()

// 选中的公司代码
const selectedCompanyCode = ref<string>('')

// 加载状态
const loading = ref(false)
const companyData = ref<any>(null)
const comparisonData = ref<any>(null)
const esgData = ref<any>(null)

// 当前激活的标签页
const activeTab = ref('diagnosis')

// 计算公司统计数据
const companyStats = computed(() => {
  if (!companyData.value) return null

  const financial = companyData.value.financial || {}
  const risk = companyData.value.risk || {}

  return {
    healthScore: financial.health_score || 0,
    healthLevel: financial.health_level || 'unknown',
    riskLevel: risk.risk_level || 'unknown',
    riskCount: risk.risk_count || 0,
    revenue: financial.revenue || 0,
    revenueGrowth: financial.growth?.revenue_growth || 0,
    netProfit: financial.net_profit || 0,
    debtRatio: financial.solvency?.debt_ratio || 0,
    currentRatio: financial.solvency?.current_ratio || 0,
    roe: financial.profitability?.roe || 0,
    roa: financial.profitability?.roa || 0
  }
})

// 加载公司数据
const loadCompanyData = async () => {
  if (!selectedCompanyCode.value) return

  loading.value = true
  try {
    const [fullResult, esgResult] = await Promise.all([
      analysisApi.getFullAnalysis({ stock_code: selectedCompanyCode.value }),
      esgApi.getESGAnalysis({ stock_code: selectedCompanyCode.value })
    ])

    companyData.value = fullResult
    esgData.value = esgResult
  } catch (error) {
    ElMessage.error('加载公司数据失败')
  } finally {
    loading.value = false
  }
}

// 获取改进建议
const improvementSuggestions = computed(() => {
  if (!companyData.value) return []

  const suggestions = []
  const stats = companyStats.value

  if (!stats) return suggestions

  // 基于健康度评分给出建议
  if (stats.healthScore < 50) {
    suggestions.push({
      type: 'warning' as const,
      icon: 'Warning',
      title: '健康度较低',
      description: '公司财务健康状况较差，建议重点关注现金流和负债率问题'
    })
  }

  // 基于风险等级给出建议
  if (stats.riskLevel === 'high') {
    suggestions.push({
      type: 'error' as const,
      icon: 'Warning',
      title: '高风险预警',
      description: '发现多项风险指标，建议加强风险管控'
    })
  }

  return suggestions
})

// 跳转到智能问答
const goToChat = (question: string) => {
  const encodedQuestion = encodeURIComponent(question)
  window.open(`/chat?q=${encodedQuestion}`, '_blank')
}

// 导出诊断报告（PDF）
const exportDiagnosticReport = async () => {
  exporting.report = true
  try {
    const companyName = companyStore.getCompanyByCode(selectedCompanyCode.value)?.company_name || '公司'
    const date = new Date().toISOString().split('T')[0]

    // 调用后端API生成PDF报告
    await reportApi.exportFinancialPDF(
      selectedCompanyCode.value,
      `${companyName}_诊断报告_${date}.pdf`
    )

    ElMessage.success({
      message: `${companyName}诊断报告已生成`,
      duration: 2000,
      showClose: true
    })

    console.log(`PDF报告已生成: ${companyName}_诊断报告_${date}.pdf`)
  } catch (error: any) {
    console.error('导出报告失败:', error)
    ElMessage.error({
      message: error.response?.data?.detail || '报告生成失败，请稍后重试',
      duration: 3000,
      showClose: true
    })
  } finally {
    exporting.report = false
  }
}

// 导出财务数据（Excel）
const exportFinancialData = async () => {
  exporting.excel = true
  try {
    const companyName = companyStore.getCompanyByCode(selectedCompanyCode.value)?.company_name || '公司'
    const date = new Date().toISOString().split('T')[0]

    // 调用后端API导出Excel
    await reportApi.exportFinancialExcel(
      selectedCompanyCode.value,
      `${companyName}_财务数据_${date}.xlsx`
    )

    ElMessage.success(`${companyName}财务数据已导出`)
    console.log(`Excel已导出: ${companyName}_财务数据_${date}.xlsx`)
  } catch (error: any) {
    console.error('导出失败:', error)
    ElMessage.error(error.response?.data?.detail || '导出失败，请稍后重试')
  } finally {
    exporting.excel = false
  }
}

onMounted(() => {
  // 默认选择第一家公司
  if (companyStore.companies.length > 0) {
    selectedCompanyCode.value = companyStore.companies[0].stock_code
    loadCompanyData()
  }
})

// 辅助函数
function getIndustryRanking(healthScore: number): string {
  if (healthScore >= 80) return '前20%'
  if (healthScore >= 60) return '前50%'
  return '后50%'
}
</script>

<template>
  <div class="enterprise-view">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2 class="page-title">企业管理者智能诊断平台</h2>
      <p class="page-subtitle">基于数据驱动的企业战略优化支持，智能诊断与行业对标分析</p>
    </div>

    <!-- 主要内容区 -->
    <div class="enterprise-layout">
      <!-- 左侧：公司选择器 -->
      <div class="company-selector">
        <el-card class="selector-card">
          <template #header>
            <div class="card-title">
              <el-icon><OfficeBuilding /></el-icon>
              <span>选择企业</span>
            </div>
          </template>

          <el-select
            v-model="selectedCompanyCode"
            @change="loadCompanyData"
            placeholder="请选择要分析的企业"
            size="large"
            style="width: 100%"
          >
            <el-option
              v-for="company in companyStore.companies"
              :key="company.stock_code"
              :label="company.company_name"
              :value="company.stock_code"
            >
              <div class="company-option">
                <span class="company-name">{{ company.company_name }}</span>
                <span class="company-type">{{ company.company_type }}</span>
              </div>
            </el-option>
          </el-select>

          <!-- 公司列表 -->
          <div class="company-list">
            <div
              v-for="company in companyStore.companies"
              :key="company.stock_code"
              :class="['company-item', { active: selectedCompanyCode === company.stock_code }]"
              @click="selectedCompanyCode = company.stock_code; loadCompanyData()"
            >
              <div class="company-item-header">
                <span class="company-name">{{ company.company_name }}</span>
                <el-tag v-if="company.company_type" size="small" type="info">{{ company.company_type }}</el-tag>
              </div>
            </div>
          </div>
        </el-card>

        <!-- 快捷操作 -->
        <el-card class="actions-card" v-if="companyData">
          <template #header>
            <div class="card-title">
              <el-icon><Download /></el-icon>
              <span>快捷操作</span>
            </div>
          </template>

          <div class="action-buttons">
            <!-- 主操作：导出诊断报告 -->
            <el-button
              type="primary"
              @click="exportDiagnosticReport"
              :loading="exporting.report"
              :disabled="exporting.report"
              size="large"
              block
            >
              <el-icon><Document /></el-icon>
              <span>导出诊断报告</span>
            </el-button>

            <el-divider style="margin: 12px 0;" />

            <!-- 次要操作 -->
            <el-button
              link
              @click="exportFinancialData"
              :loading="exporting.excel"
              :disabled="exporting.excel"
            >
              <el-icon><Tickets /></el-icon>
              <div class="button-content">
                <span class="button-title">导出财务数据</span>
                <span class="button-desc">Excel格式，含完整历史数据</span>
              </div>
            </el-button>
          </div>
        </el-card>
      </div>

      <!-- 右侧：诊断内容 -->
      <div class="diagnostic-content">
        <template v-if="!selectedCompanyCode">
          <el-empty description="请先选择一家企业开始分析">
            <el-button type="primary" @click="companyStore.companies[0]?.stock_code && (selectedCompanyCode = companyStore.companies[0].stock_code)">
              选择第一家企业
            </el-button>
          </el-empty>
        </template>

        <template v-else-if="loading">
          <LoadingSpinner text="正在加载企业数据..." />
        </template>

        <template v-else>
          <!-- 诊断仪表盘 -->
          <div class="dashboard-section" v-if="companyStats">
            <el-row :gutter="16">
              <!-- 健康度仪表盘 -->
              <el-col :xs="24" :sm="12" :md="12">
                <el-card class="dashboard-card health-card">
                  <div class="dashboard-header">
                    <h3>健康度评分</h3>
                    <el-tag :type="companyStats.healthLevel === 'good' ? 'success' : companyStats.healthLevel === 'warning' ? 'warning' : 'danger'">
                      {{ companyStats.healthLevel === 'good' ? '优秀' : companyStats.healthLevel === 'warning' ? '一般' : '较差' }}
                    </el-tag>
                  </div>
                  <div class="gauge-container">
                    <HealthGauge
                      :score="companyStats.healthScore"
                      :level="companyStats.healthLevel"
                    />
                  </div>
                  <div class="gauge-value">
                    <div class="value">{{ companyStats.healthScore.toFixed(1) }}</div>
                    <div class="label">满分100分</div>
                  </div>
                </el-card>
              </el-col>

              <!-- 风险等级 -->
              <el-col :xs="24" :sm="12" :md="12">
                <el-card class="dashboard-card">
                  <div class="dashboard-header">
                    <h3>风险等级</h3>
                    <RiskBadge :level="companyStats.riskLevel" :count="companyStats.riskCount" />
                  </div>
                  <div class="risk-summary">
                    <p class="risk-description">
                      发现 <strong>{{ companyStats.riskCount }}</strong> 项风险指标需要关注
                    </p>
                    <p class="risk-detail">
                      {{ companyStats.riskLevel === 'high' ? '高风险' : companyStats.riskLevel === 'medium' ? '中风险' : '低风险' }}
                      等级
                    </p>
                  </div>
                </el-card>
              </el-col>
            </el-row>

            <!-- 关键指标 -->
            <el-row :gutter="16" class="metrics-section">
              <el-col :xs="12" :sm="6">
                <MetricCard
                  title="营业收入"
                  :value="companyStats.revenue"
                  :precision="2"
                  suffix="元"
                  :trend="companyStats.revenueGrowth"
                />
              </el-col>
              <el-col :xs="12" :sm="6">
                <MetricCard
                  title="营收增长率"
                  :value="companyStats.revenueGrowth"
                  :precision="2"
                  suffix="%"
                  :trend="companyStats.revenueGrowth"
                />
              </el-col>
            </el-row>
          </div>

          <!-- 功能标签页 -->
          <el-tabs v-model="activeTab" class="diagnostic-tabs">
            <!-- 智能诊断 -->
            <el-tab-pane label="智能诊断" name="diagnosis">
              <el-card>
                <template #header>
                  <span class="card-title">智能诊断报告</span>
                </template>

                <!-- 财务健康诊断 -->
                <div class="diagnosis-section">
                  <h4 class="section-subtitle">
                    <el-icon><DocumentChecked /></el-icon>
                    财务健康诊断
                  </h4>
                  <div class="diagnosis-content">
                    <div class="diagnosis-list">
                      <div class="diagnosis-item">
                        <span class="diagnosis-label">盈利能力</span>
                        <div class="diagnosis-result">
                          <span v-if="companyData?.financial?.profitability">
                            ROE: {{ companyData.financial.profitability.roe?.toFixed(2) }}%
                            <el-tag
                              :type="parseFloat(companyData.financial.profitability.roe) > 10 ? 'success' : 'info'"
                            >
                              {{ parseFloat(companyData.financial.profitability.roe) > 10 ? '优秀' : '待改进' }}
                            </el-tag>
                          </span>
                        </div>
                      </div>
                      <div class="diagnosis-item">
                        <span class="diagnosis-label">偿债能力</span>
                        <div class="diagnosis-result">
                          <span v-if="companyData?.financial?.solvency">
                            资产负债率: {{ companyData.financial.solvency.debt_ratio?.toFixed(2) }}%
                            <el-tag
                              :type="parseFloat(companyData.financial.solvency.debt_ratio) < 61 ? 'success' : 'warning'"
                            >
                              {{ parseFloat(companyData.financial.solvency.debt_ratio) < 61 ? '健康' : '偏高' }}
                            </el-tag>
                          </span>
                        </div>
                      </div>
                      <div class="diagnosis-item">
                        <span class="diagnosis-label">成长性</span>
                        <div class="diagnosis-result">
                          <span v-if="companyData?.financial?.growth">
                            营收增长率: {{ companyData.financial.growth.revenue_growth?.toFixed(2) }}%
                            <el-tag
                              :type="parseFloat(companyData.financial.growth.revenue_growth) > 20 ? 'success' : 'info'"
                            >
                              {{ parseFloat(companyData.financial.growth.revenue_growth) > 20 ? '高速增长' : '正常' }}
                            </el-tag>
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- 风险诊断 -->
                <div class="diagnosis-section">
                  <h4 class="section-subtitle">
                    <el-icon><Warning /></el-icon>
                    风险点识别
                  </h4>
                  <div class="risk-items">
                    <div
                      v-for="risk in companyData?.risk?.risks.slice(0, 3)"
                      :key="risk.type"
                      class="risk-item"
                    >
                      <el-tag :type="risk.level === 'high' ? 'danger' : 'warning'">
                        {{ risk.type }}
                      </el-tag>
                      <span class="risk-description">{{ risk.description }}</span>
                    </div>
                  </div>
                </div>

                <!-- 改进建议 -->
                <div class="diagnosis-section" v-if="improvementSuggestions.length > 0">
                  <h4 class="section-subtitle">
                    <el-icon><Moon /></el-icon>
                    战略优化建议
                  </h4>
                  <div class="suggestions-list">
                    <div
                      v-for="suggestion in improvementSuggestions"
                      :key="suggestion.title"
                      class="suggestion-item"
                    >
                      <el-alert
                        :type="suggestion.type"
                        :closable="false"
                        show-icon
                      >
                        <template #default>
                          <div class="suggestion-content">
                            <strong>{{ suggestion.title }}</strong>
                            <p>{{ suggestion.description }}</p>
                          </div>
                        </template>
                      </el-alert>
                    </div>
                  </div>
                </div>
              </el-card>
            </el-tab-pane>

            <!-- 行业对标 -->
            <el-tab-pane label="行业对标" name="benchmark">
              <el-card>
                <template #header>
                  <span class="card-title">行业对标分析</span>
                </template>

                <div class="benchmark-content">
                  <h4>与行业龙头对比</h4>
                  <el-descriptions :column="2" border>
                    <el-descriptions-item label="公司">
                      {{ companyStore.getCompanyByCode(selectedCompanyCode)?.company_name }}
                    </el-descriptions-item>
                    <el-descriptions-item label="健康度">
                      <el-tag :type="companyStats?.healthLevel === 'good' ? 'success' : 'info'">
                        {{ companyStats?.healthScore?.toFixed(1) || 0 }}分
                      </el-tag>
                    </el-descriptions-item>
                    <el-descriptions-item label="行业地位">
                      <el-tag type="info">{{ getIndustryRanking(companyStats?.healthScore || 0) }}</el-tag>
                    </el-descriptions-item>
                  </el-descriptions>

                  <h4>与行业基准对比</h4>
                  <div class="benchmark-comparison">
                    <div class="benchmark-item">
                      <span class="benchmark-label">ROE</span>
                      <span class="benchmark-value">{{ companyData?.financial?.profitability?.roe?.toFixed(2) }}%</span>
                      <span class="benchmark-baseline">行业基准: 10%</span>
                    </div>
                    <div class="benchmark-item">
                      <span class="benchmark-label">毛利率</span>
                      <span class="benchmark-value">{{ companyData?.financial?.profitability?.gross_profit_margin?.toFixed(2) }}%</span>
                      <span class="benchmark-baseline">行业基准: 27.85%</span>
                    </div>
                    <div class="benchmark-item">
                      <span class="benchmark-label">资产负债率</span>
                      <span class="benchmark-value">{{ companyData?.financial?.solvency?.debt_ratio?.toFixed(2) }}%</span>
                      <span class="benchmark-baseline">行业基准: 61%</span>
                    </div>
                  </div>
                </div>
              </el-card>
            </el-tab-pane>

            <!-- ESG评估 -->
            <el-tab-pane label="ESG评估" name="esg">
              <el-card v-if="esgData">
                <template #header>
                  <span class="card-title">ESG三维度评估</span>
                </template>

                <div class="esg-content">
                  <!-- ESG总分和等级 -->
                  <div class="esg-summary">
                    <div class="esg-score">
                      <div class="score-value">{{ esgData.esg_score?.toFixed(1) || 0 }}</div>
                      <div class="score-label">ESG总分</div>
                    </div>
                    <div class="esg-rating">
                      <div class="rating-value">{{ esgData.esg_rating }}</div>
                      <div class="rating-label">{{ esgData.esg_level }}</div>
                    </div>
                    <div class="esg-percentile">
                      <div class="percentile-value">{{ esgData.industry_percentile?.toFixed(1) || 0 }}%</div>
                      <div class="percentile-label">行业分位</div>
                    </div>
                  </div>

                  <!-- ESG雷达图 -->
                  <div class="esg-radar">
                    <ESGRadarChart
                      :environmental-score="esgData.environmental_score || 0"
                      :social-score="esgData.social_score || 0"
                      :governance-score="esgData.governance_score || 0"
                    />
                  </div>

                  <!-- 三维度详情 -->
                  <el-row :gutter="16" class="esg-details">
                    <el-col :xs="24" :sm="8">
                      <div class="esg-dimension">
                        <div class="dimension-header">
                          <span class="dimension-icon">🌱</span>
                          <span class="dimension-name">环境维度</span>
                        </div>
                        <div class="dimension-score">
                          {{ esgData.environmental_score?.toFixed(1) || 0 }} / 35
                        </div>
                        <div class="dimension-bar">
                          <el-progress :percentage="Math.min(100, Math.max(0, (esgData.environmental_score || 0) / 35 * 100))" />
                        </div>
                      </div>
                    </el-col>
                    <el-col :xs="24" :sm="8">
                      <div class="esg-dimension">
                        <div class="dimension-header">
                          <span class="dimension-icon">👥</span>
                          <span class="dimension-name">社会维度</span>
                        </div>
                        <div class="dimension-score">
                          {{ esgData.social_score?.toFixed(1) || 0 }} / 35
                        </div>
                        <div class="dimension-bar">
                          <el-progress :percentage="Math.min(100, Math.max(0, (esgData.social_score || 0) / 35 * 100))" />
                        </div>
                      </div>
                    </el-col>
                    <el-col :xs="24" :sm="8">
                      <div class="esg-dimension">
                        <div class="dimension-header">
                          <span class="dimension-icon">⚖️</span>
                          <span class="dimension-name">治理维度</span>
                        </div>
                        <div class="dimension-score">
                          {{ esgData.governance_score?.toFixed(1) || 0 }} / 30
                        </div>
                        <div class="dimension-bar">
                          <el-progress :percentage="Math.min(100, Math.max(0, (esgData.governance_score || 0) / 30 * 100))" />
                        </div>
                      </div>
                    </el-col>
                  </el-row>

                  <!-- ESG风险 -->
                  <div class="esg-risks" v-if="esgData.risks && esgData.risks.length > 0">
                    <h4>ESG风险提示</h4>
                    <div class="risk-items">
                      <div
                        v-for="risk in esgData.risks.slice(0, 3)"
                        :key="risk.type"
                        class="risk-item"
                      >
                        <el-tag :type="risk.level === 'high' ? 'danger' : 'warning'">
                          {{ risk.type }}
                        </el-tag>
                        <span class="risk-description">{{ risk.description }}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </el-card>

              <el-empty v-else description="ESG数据加载中..." />
            </el-tab-pane>
          </el-tabs>
        </template>
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.enterprise-view {
  padding: var(--spacing-xl);
  max-width: 1400px;
  margin: 0 auto;
  height: 100%;
  .page-header {
    text-align: center;
    margin-bottom: var(--spacing-xl);

    .page-title {
      font-size: 28px;
      font-weight: 700;
      color: var(--text-primary);
      margin: 0 0 var(--spacing-sm) 0;
      background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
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

  .enterprise-layout {
    display: flex;
    gap: var(--spacing-lg);

    @media (max-width: 768px) {
      flex-direction: column;
    }
  }

  .company-selector {
    width: 280px;

    .selector-card {
      margin-bottom: var(--spacing-md);
    }

    .card-title {
      display: flex;
      align-items: center;
      gap: var(--spacing-xs);
      font-size: 16px;
      font-weight: 600;
      color: var(--text-primary);
    }

    .company-list {
      margin-top: var(--spacing-md);
    }

    .company-item {
      padding: var(--spacing-sm);
      border-radius: var(--border-radius-sm);
      cursor: pointer;
      transition: all 0.2s;
      margin-bottom: var(--spacing-xs);

      &:hover {
        background-color: var(--hover-bg);
      }

      &.active {
        background-color: var(--el-color-primary-light-9);
        border-color: var(--el-color-primary);
      }

      .company-item-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
      }

      .company-name {
        font-weight: 500;
      }

      .company-type {
        font-size: 12px;
        color: var(--text-secondary);
      }
    }
  }

  .actions-card {
    margin-bottom: var(--spacing-md);

    .card-title {
      display: flex;
      align-items: center;
      gap: var(--spacing-xs);
      font-size: 14px;
      font-weight: 600;
    }

    .action-buttons {
      display: flex;
      flex-direction: column;
      gap: 12px;

      // 主按钮样式
      .el-button--primary {
        height: 48px;
        font-size: 15px;
        font-weight: 500;
        border-radius: 8px;
        box-shadow: 0 2px 8px rgba(64, 158, 255, 0.25);
        transition: all 0.3s ease;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 6px;

        .el-icon {
          font-size: 18px;
        }

        &:hover:not(:disabled) {
          transform: translateY(-2px);
          box-shadow: 0 4px 16px rgba(64, 158, 255, 0.35);
        }

        &:active:not(:disabled) {
          transform: translateY(0);
        }
      }

      // 次要按钮样式
      .el-button--link {
        display: flex;
        align-items: center;
        justify-content: flex-start;
        padding: 10px 12px;
        height: auto;
        border-radius: 6px;
        color: var(--el-text-color-regular);
        transition: all 0.2s ease;
        width: 100%;

        &:hover {
          color: var(--el-color-primary);
          background: var(--el-fill-color-light);
        }

        .el-icon {
          margin-right: 10px;
          font-size: 16px;
          color: var(--el-text-color-secondary);
        }

        .button-content {
          display: flex;
          flex-direction: column;
          align-items: flex-start;
          gap: 2px;
          flex: 1;

          .button-title {
            font-size: 14px;
            font-weight: 500;
            line-height: 1.4;
          }

          .button-desc {
            font-size: 12px;
            color: var(--el-text-color-secondary);
            line-height: 1.3;
          }
        }
      }

      // 分割线
      .el-divider {
        margin: 0;
      }
    }
  }

  // 加载状态动画
  @keyframes pulse {
    0%, 100% {
      opacity: 1;
    }
    50% {
      opacity: 0.6;
    }
  }

  :deep(.el-button.is-loading) {
    animation: pulse 1.5s ease-in-out infinite;
  }

  .diagnostic-content {
    flex: 1;
  }

  .dashboard-section {
    margin-bottom: var(--spacing-lg);
  }

  .dashboard-card {
    height: 100%;

    .dashboard-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: var(--spacing-md);

      h3 {
        margin: 0;
        font-size: 16px;
        font-weight: 600;
      }
    }

    .health-card {
      text-align: center;

      .gauge-container {
        height: 200px;
      }

      .gauge-value {
        margin-top: var(--spacing-md);
      }
    }

    .risk-summary {
      .risk-description {
        font-size: 14px;
        margin: var(--spacing-xs) 0;
      }

      .risk-detail {
        font-size: 13px;
        color: var(--text-secondary);
      }
    }

    .gauge-value {
      display: flex;
      justify-content: center;
      gap: var(--spacing-sm);

      .value {
        font-size: 36px;
        font-weight: 700;
        color: var(--text-primary);
      }

      .label {
        font-size: 12px;
        color: var(--text-secondary);
      }
  }
  }

  .diagnostic-tabs {
    .diagnosis-section {
      margin-bottom: var(--spacing-lg);

      &:last-child {
        margin-bottom: 0;
      }

      .section-subtitle {
        display: flex;
        align-items: center;
        gap: var(--spacing-xs);
        font-size: 16px;
        font-weight: 600;
        color: var(--text-primary);
        margin: 0 0 var(--spacing-md) 0;
      }

      .diagnosis-content {
        .diagnosis-list {
          .diagnosis-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: var(--spacing-sm) 0;
            border-bottom: 1px solid var(--border-lighter);

            &:last-child {
              border-bottom: none;
            }

            .diagnosis-label {
              font-size: 14px;
              color: var(--text-secondary);
            }

            .diagnosis-result {
              display: flex;
              align-items: center;
              gap: var(--spacing-sm);
              font-size: 14px;
            }
          }
        }

        .risk-items {
          .risk-item {
            display: flex;
            align-items: center;
            gap: var(--spacing-sm);
            padding: var(--spacing-sm);
            margin-bottom: var(--spacing-xs);
            background-color: var(--bg-light);
            border-radius: var(--border-radius-sm);

            .risk-description {
              font-size: 13px;
              color: var(--text-secondary);
            }
          }
        }

        .suggestions-list {
          .suggestion-item {
            margin-bottom: var(--spacing-sm);

            .suggestion-content {
              strong {
                display: block;
                margin-bottom: var(--spacing-xs);
              }

              p {
                margin: 0;
                font-size: 13px;
                color: var(--text-secondary);
              }
            }
          }
        }
      }

      .benchmark-content {
        .benchmark-comparison {
          .benchmark-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: var(--spacing-sm);
            margin-bottom: var(--spacing-xs);
            background-color: var(--bg-light);
            border-radius: var(--border-radius-sm);

            .benchmark-label {
              font-size: 14px;
              color: var(--text-secondary);
            }

            .benchmark-value {
              font-size: 14px;
              font-weight: 500;
            }

            .benchmark-baseline {
              font-size: 12px;
              color: var(--text-secondary);
            }
          }
        }
      }
    }

    .esg-content {
      .esg-summary {
        display: flex;
        justify-content: space-around;
        gap: var(--spacing-lg);
        margin-bottom: var(--spacing-xl);

        .esg-score {
          text-align: center;

          .score-value {
            font-size: 48px;
            font-weight: 700;
            color: var(--text-primary);
          }

          .score-label {
            font-size: 14px;
            color: var(--text-secondary);
          }
        }

        .esg-rating {
          text-align: center;

          .rating-value {
            font-size: 32px;
            font-weight: 600;
            color: var(--el-color-primary);
          }

          .rating-label {
            font-size: 14px;
            color: var(--text-secondary);
          }
        }

        .esg-percentile {
          text-align: center;

          .percentile-value {
            font-size: 28px;
            font-weight: 600;
          }

          .percentile-label {
            font-size: 14px;
            color: var(--text-secondary);
          }
        }
      }

      .esg-radar {
        height: 350px;
        margin-bottom: var(--spacing-xl);
      }

      .esg-details {
        .esg-dimension {
          margin-bottom: var(--spacing-md);

          .dimension-header {
            display: flex;
            align-items: center;
            gap: var(--spacing-xs);
            margin-bottom: var(--spacing-sm);
          }

          .dimension-name {
            font-size: 14px;
            font-weight: 500;
          }

          .dimension-score {
            font-size: 13px;
            color: var(--text-secondary);
            margin-bottom: var(--spacing-xs);
          }

          .dimension-bar {
            margin-bottom: var(--spacing-md);
          }
        }
      }

      .esg-risks {
        .risk-items {
          display: flex;
          flex-wrap: wrap;
          gap: var(--spacing-sm);
        }

        .risk-item {
          display: flex;
          align-items: center;
          gap: var(--spacing-sm);

          .risk-description {
            font-size: 13px;
            color: var(--text-secondary);
          }
        }
      }
    }
  }

  .metrics-section {
    margin-bottom: var(--spacing-lg);
  }
}
</style>
