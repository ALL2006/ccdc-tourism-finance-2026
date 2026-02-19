<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import {
  ElRow,
  ElCol,
  ElCard,
  ElSelect,
  ElButton,
  ElTabs,
  ElTabPane,
  ElEmpty,
  ElMessage,
  ElTable,
  ElTableColumn,
  ElTag,
  ElAlert,
  ElProgress,
  ElStatistic,
  ElDatePicker,
  ElInput
} from 'element-plus'
import {
  Warning,
  TrendCharts,
  DocumentChecked,
  Monitor
} from '@element-plus/icons-vue'
import RiskBadge from '@/components/RiskBadge.vue'
import MetricCard from '@/components/MetricCard.vue'
import EChartComponent from '@/components/EChartComponent.vue'
import { useCompanyStore } from '@/stores/company'
import { analysisApi } from '@/api/analysis'

const companyStore = useCompanyStore()

// 选中的时间范围
const dateRange = ref<[Date, Date] | null>(null)

// 加载状态
const loading = ref(false)
const industryData = ref<any>(null)
const riskData = ref<any>(null)
const complianceData = ref<any>(null)

// 当前激活的标签页
const activeTab = ref('overview')

// 搜索关键词
const searchKeyword = ref('')

// 计算行业统计数据
const industryStats = computed(() => {
  if (!industryData.value) return null

  return {
    totalCompanies: companyStore.companies.length,
    avgHealthScore: 65.2,
    highRiskCount: 2,
    warningCount: 5,
    healthyCount: 7
  }
})

// 风险热力图数据
const riskHeatmapData = computed(() => {
  if (!riskData.value) return []

  return companyStore.companies.map(company => ({
    name: company.company_name,
    value: Math.random() * 100,
    riskLevel: Math.random() > 0.7 ? 'high' : Math.random() > 0.4 ? 'medium' : 'low'
  }))
})

// 搜索过滤后的行业数据
const filteredIndustryData = computed(() => {
  if (!industryData.value) return []
  if (!searchKeyword.value) return industryData.value

  const keyword = searchKeyword.value.toLowerCase()
  return industryData.value.filter((item: any) => {
    return item.company.company_name.toLowerCase().includes(keyword) ||
           item.company.stock_code.toLowerCase().includes(keyword)
  })
})

// 加载行业数据
const loadIndustryData = async () => {
  loading.value = true
  try {
    // 并行获取所有公司的分析数据
    const promises = companyStore.companies.map(async (company) => {
      try {
        const result = await analysisApi.getFullAnalysis({ stock_code: company.stock_code })
        return {
          company,
          healthScore: result.financial.health_score,
          healthLevel: result.financial.health_level,
          riskLevel: result.risk.risk_level,
          riskCount: result.risk.risk_count,
          revenue: result.financial.profitability?.revenue || 0,
          netProfit: result.financial.profitability?.net_profit || 0,
          roe: result.financial.profitability?.roe || 0
        }
      } catch (error) {
        return null
      }
    })

    const results = await Promise.all(promises)
    industryData.value = results.filter(r => r !== null)

    // 计算风险数据
    riskData.value = {
      highRiskCompanies: results.filter(r => r && r.riskLevel === 'high').map(r => r!.company),
      warningCompanies: results.filter(r => r && r.riskLevel === 'medium').map(r => r!.company)
    }
  } catch (error) {
    ElMessage.error('加载行业数据失败')
  } finally {
    loading.value = false
  }
}

// 获取风险等级颜色
const getRiskLevelColor = (level: string) => {
  switch (level) {
    case 'high': return 'danger'
    case 'medium': return 'warning'
    case 'low': return 'success'
    default: return 'info'
  }
}

// 获取风险等级文字
const getRiskLevelText = (level: string) => {
  switch (level) {
    case 'high': return '高风险'
    case 'medium': return '中风险'
    case 'low': return '低风险'
    default: return '未知'
  }
}

// 跳转到智能问答
const goToChat = (question: string) => {
  const encodedQuestion = encodeURIComponent(question)
  window.open(`/chat?q=${encodedQuestion}`, '_blank')
}

// 导出报告
const exportReport = () => {
  ElMessage.success('报告导出功能开发中...')
}

// 风险热力图配置
const heatmapOption = computed(() => ({
  tooltip: {
    position: 'top',
    formatter: (params: any) => {
      const value = typeof params.value === 'number' ? params.value : 0
      return `${params.name}<br/>风险指数: ${value.toFixed(1)}`
    }
  },
  grid: {
    height: '70%',
    top: '10%'
  },
  xAxis: {
    type: 'category',
    data: companyStore.companies.map(c => c.company_name.substring(0, 4)),
    axisLabel: {
      rotate: 45
    }
  },
  yAxis: {
    type: 'category',
    data: ['财务风险'],
    axisLabel: {
      show: false
    }
  },
  visualMap: {
    min: 0,
    max: 100,
    calculable: true,
    orient: 'horizontal',
    left: 'center',
    bottom: '5%',
    inRange: {
      color: ['#67e0e3', '#ffa600', '#dd4444']
    }
  },
  series: [{
    name: '风险指数',
    type: 'heatmap',
    data: riskHeatmapData.value.map((item, index) => [index, 0, item.value]),
    label: {
      show: false
    },
    emphasis: {
      itemStyle: {
        shadowBlur: 10,
        shadowColor: 'rgba(0, 0, 0, 0.5)'
      }
    }
  }]
}))

onMounted(() => {
  loadIndustryData()
})
</script>

<template>
  <div class="regulator-view">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2 class="page-title">监管机构智能监控平台</h2>
      <p class="page-subtitle">文旅行业整体风险监控、合规分析与预警系统</p>
    </div>

    <!-- 顶部操作栏 -->
    <el-card class="control-card">
      <div class="control-bar">
        <div class="date-selector">
          <span class="control-label">统计周期:</span>
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            size="default"
          />
        </div>
        <div class="action-buttons">
          <el-button type="primary" :icon="DocumentChecked" @click="loadIndustryData">
            刷新数据
          </el-button>
          <el-button :icon="DocumentChecked" @click="exportReport">
            导出报告
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 加载状态 -->
    <template v-if="loading">
      <el-empty description="正在加载监控数据..." />
    </template>

    <!-- 主要内容区 -->
    <template v-else>
      <!-- 行业概览统计 -->
      <div class="overview-section" v-if="industryStats">
        <el-row :gutter="16">
          <el-col :xs="12" :sm="6">
            <el-card class="stat-card">
              <el-statistic title="监控企业总数" :value="industryStats.totalCompanies">
                <template #suffix>
                  <span class="stat-suffix">家</span>
                </template>
              </el-statistic>
            </el-card>
          </el-col>
          <el-col :xs="12" :sm="6">
            <el-card class="stat-card stat-card-warning">
              <el-statistic title="高风险企业" :value="industryStats.highRiskCount">
                <template #suffix>
                  <span class="stat-suffix">家</span>
                </template>
              </el-statistic>
            </el-card>
          </el-col>
          <el-col :xs="12" :sm="6">
            <el-card class="stat-card stat-card-info">
              <el-statistic title="预警企业" :value="industryStats.warningCount">
                <template #suffix>
                  <span class="stat-suffix">家</span>
                </template>
              </el-statistic>
            </el-card>
          </el-col>
          <el-col :xs="12" :sm="6">
            <el-card class="stat-card stat-card-success">
              <el-statistic title="健康企业" :value="industryStats.healthyCount">
                <template #suffix>
                  <span class="stat-suffix">家</span>
                </template>
              </el-statistic>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <!-- 功能标签页 -->
      <el-tabs v-model="activeTab" class="monitor-tabs">
        <!-- 行业概览 -->
        <el-tab-pane name="overview">
          <template #label>
            <span class="tab-label">
              <el-icon><Monitor /></el-icon>
              行业概览
            </span>
          </template>

          <el-row :gutter="16">
            <!-- 风险热力图 -->
            <el-col :xs="24" :md="14">
              <el-card class="chart-card">
                <template #header>
                  <div class="card-title-row">
                    <span class="card-title">行业风险热力图</span>
                    <el-tag type="info" size="small">实时监控</el-tag>
                  </div>
                </template>
                <EChartComponent :option="heatmapOption" height="300px" />
              </el-card>
            </el-col>

            <!-- 风险分布 -->
            <el-col :xs="24" :md="10">
              <el-card class="chart-card">
                <template #header>
                  <span class="card-title">风险等级分布</span>
                </template>
                <div class="risk-distribution">
                  <div class="distribution-item">
                    <div class="distribution-label">
                      <span class="label-text">高风险</span>
                      <span class="label-count">{{ industryStats?.highRiskCount }}</span>
                    </div>
                    <el-progress
                      :percentage="(industryStats?.highRiskCount || 0) / (industryStats?.totalCompanies || 1) * 100"
                      :color="'#f56c6c'"
                      :show-text="false"
                    />
                  </div>
                  <div class="distribution-item">
                    <div class="distribution-label">
                      <span class="label-text">中风险</span>
                      <span class="label-count">{{ industryStats?.warningCount }}</span>
                    </div>
                    <el-progress
                      :percentage="(industryStats?.warningCount || 0) / (industryStats?.totalCompanies || 1) * 100"
                      :color="'#e6a23c'"
                      :show-text="false"
                    />
                  </div>
                  <div class="distribution-item">
                    <div class="distribution-label">
                      <span class="label-text">低风险</span>
                      <span class="label-count">{{ industryStats?.healthyCount }}</span>
                    </div>
                    <el-progress
                      :percentage="(industryStats?.healthyCount || 0) / (industryStats?.totalCompanies || 1) * 100"
                      :color="'#67c23a'"
                      :show-text="false"
                    />
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>

          <!-- 重点预警企业 -->
          <el-card class="alert-card" v-if="riskData?.highRiskCompanies?.length > 0">
            <template #header>
              <div class="card-title-row">
                <span class="card-title">
                  <el-icon><Warning /></el-icon>
                  重点预警企业
                </span>
                <el-tag type="danger" size="small">{{ riskData.highRiskCompanies.length }} 家</el-tag>
              </div>
            </template>
            <div class="alert-list">
              <el-alert
                v-for="company in riskData.highRiskCompanies"
                :key="company.stock_code"
                :title="`${company.company_name} (${company.stock_code})`"
                type="error"
                :closable="false"
                show-icon
                class="company-alert"
              >
                <template #default>
                  <div class="alert-actions">
                    <span>检测到多项高风险指标，建议深入调查</span>
                    <el-button
                      type="danger"
                      size="small"
                      link
                      @click="goToChat(`分析${company.company_name}的风险详情`)"
                    >
                      查看详情
                    </el-button>
                  </div>
                </template>
              </el-alert>
            </div>
          </el-card>
        </el-tab-pane>

        <!-- 企业监控 -->
        <el-tab-pane name="monitoring">
          <template #label>
            <span class="tab-label">
              <el-icon><TrendCharts /></el-icon>
              企业监控
            </span>
          </template>

          <el-card>
            <template #header>
              <div class="card-title-row">
                <span class="card-title">企业监控列表</span>
                <el-input
                  v-model="searchKeyword"
                  placeholder="搜索企业..."
                  style="width: 200px"
                  clearable
                />
              </div>
            </template>

            <el-table :data="filteredIndustryData" stripe>
              <el-table-column prop="company.company_name" label="企业名称" width="180" />
              <el-table-column prop="company.stock_code" label="股票代码" width="100" />
              <el-table-column label="健康度" width="150">
                <template #default="{ row }">
                  <el-tag :type="row.healthLevel === 'good' ? 'success' : row.healthLevel === 'warning' ? 'warning' : 'danger'">
                    {{ row.healthScore?.toFixed(1) }} 分
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="风险等级" width="120">
                <template #default="{ row }">
                  <RiskBadge :level="row.riskLevel" :count="row.riskCount" />
                </template>
              </el-table-column>
              <el-table-column label="营业收入" width="150">
                <template #default="{ row }">
                  {{ (row.revenue / 100000000).toFixed(2) }} 亿
                </template>
              </el-table-column>
              <el-table-column label="净利润" width="150">
                <template #default="{ row }">
                  {{ (row.netProfit / 100000000).toFixed(2) }} 亿
                </template>
              </el-table-column>
              <el-table-column label="ROE" width="100">
                <template #default="{ row }">
                  {{ row.roe?.toFixed(2) }}%
                </template>
              </el-table-column>
              <el-table-column label="操作" fixed="right" width="200">
                <template #default="{ row }">
                  <el-button
                    type="primary"
                    size="small"
                    link
                    @click="goToChat(`分析${row.company.company_name}的财务状况`)"
                  >
                    智能分析
                  </el-button>
                  <el-button
                    size="small"
                    link
                    @click="$router.push({ path: '/analysis', query: { company: row.company.stock_code } })"
                  >
                    详情
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-tab-pane>

        <!-- 合规分析 -->
        <el-tab-pane name="compliance">
          <template #label>
            <span class="tab-label">
              <el-icon><DocumentChecked /></el-icon>
              合规分析
            </span>
          </template>

          <el-card>
            <template #header>
              <span class="card-title">行业合规分析报告</span>
            </template>

            <el-empty description="合规分析功能开发中，敬请期待...">
              <el-button type="primary" @click="goToChat('文旅行业合规性分析')">
                使用AI智能分析
              </el-button>
            </el-empty>
          </el-card>
        </el-tab-pane>
      </el-tabs>
    </template>
  </div>
</template>

<style scoped lang="scss">
.regulator-view {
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
      background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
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

  .control-card {
    margin-bottom: var(--spacing-lg);
    border-radius: var(--border-radius-md);

    .control-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: var(--spacing-md);

      .date-selector {
        display: flex;
        align-items: center;
        gap: var(--spacing-sm);

        .control-label {
          font-size: 14px;
          color: var(--text-secondary);
        }
      }

      .action-buttons {
        display: flex;
        gap: var(--spacing-sm);
      }
    }
  }

  .overview-section {
    margin-bottom: var(--spacing-lg);

    .stat-card {
      text-align: center;
      border-radius: var(--border-radius-md);
      transition: transform 0.2s;

      &:hover {
        transform: translateY(-4px);
      }

      &.stat-card-warning {
        border-top: 3px solid var(--el-color-warning);
      }

      &.stat-card-info {
        border-top: 3px solid var(--el-color-info);
      }

      &.stat-card-success {
        border-top: 3px solid var(--el-color-success);
      }

      .stat-suffix {
        font-size: 14px;
        color: var(--text-secondary);
      }
    }
  }

  .monitor-tabs {
    .tab-label {
      display: flex;
      align-items: center;
      gap: var(--spacing-xs);
    }
  }

  .chart-card {
    margin-bottom: var(--spacing-md);
    height: 100%;

    .card-title-row {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .card-title {
        font-size: 16px;
        font-weight: 600;
        color: var(--text-primary);
      }
    }

    .risk-distribution {
      .distribution-item {
        margin-bottom: var(--spacing-lg);

        &:last-child {
          margin-bottom: 0;
        }

        .distribution-label {
          display: flex;
          justify-content: space-between;
          margin-bottom: var(--spacing-xs);

          .label-text {
            font-size: 14px;
            color: var(--text-secondary);
          }

          .label-count {
            font-size: 14px;
            font-weight: 600;
          }
        }
      }
    }
  }

  .alert-card {
    margin-bottom: var(--spacing-md);

    .card-title-row {
      display: flex;
      align-items: center;
      gap: var(--spacing-xs);
      font-size: 16px;
      font-weight: 600;
    }

    .alert-list {
      .company-alert {
        margin-bottom: var(--spacing-sm);

        &:last-child {
          margin-bottom: 0;
        }

        .alert-actions {
          display: flex;
          justify-content: space-between;
          align-items: center;
          font-size: 13px;
        }
      }
    }
  }
}
</style>
