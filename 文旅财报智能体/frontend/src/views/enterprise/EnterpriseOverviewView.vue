<script setup lang="ts">
import { onMounted, computed } from 'vue'
import {
  ElRow,
  ElCol,
  ElCard,
  ElTag,
  ElEmpty,
  ElButton,
  ElProgress,
  ElDescriptions,
  ElDescriptionsItem,
  ElAlert
} from 'element-plus'
import { TrendCharts, Warning, Timer, TopRight, Coin, DataAnalysis } from '@element-plus/icons-vue'
import HealthGauge from '@/components/HealthGauge.vue'
import RiskBadge from '@/components/RiskBadge.vue'
import MetricCard from '@/components/MetricCard.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import { useEnterpriseStore } from '@/stores/enterprise'

const store = useEnterpriseStore()

onMounted(() => {
  if (!store.selectedCompanyCode) {
    store.init()
  }
})

// 核心风险点
const riskPoints = computed(() => {
  if (!store.companyData?.risk?.risk_items) return []
  return store.companyData.risk.risk_items.slice(0, 5)
})

// 发展机会点
const opportunities = computed(() => {
  if (!store.companyData?.financial) return []

  const items = []
  const financial = store.companyData.financial

  // 盈利能力
  if (financial.profitability?.roe > 10) {
    items.push({ type: 'success', title: '盈利能力较强', desc: `ROE达${financial.profitability.roe.toFixed(1)}%，高于行业平均` })
  }

  // 营收增长
  if (financial.growth?.revenue_growth > 15) {
    items.push({ type: 'success', title: '营收高速增长', desc: `增长率${financial.growth.revenue_growth.toFixed(1)}%，发展势头良好` })
  }

  // 偿债能力
  if (financial.solvency?.current_ratio > 2) {
    items.push({ type: 'info', title: '流动资金充足', desc: `流动比率${financial.solvency.current_ratio.toFixed(2)}，短期偿债能力强` })
  }

  // 现金流
  if (financial.cash_flow?.operating_cash_flow > 0) {
    items.push({ type: 'success', title: '经营现金流为正', desc: '企业经营活动产生正向现金流' })
  }

  return items
})

// 关键问题点
const issues = computed(() => {
  if (!store.companyData?.financial) return []

  const items = []
  const financial = store.companyData.financial

  // 负债率过高
  if (financial.solvency?.debt_ratio > 60) {
    items.push({ severity: 'high', title: '资产负债率偏高', desc: `当前负债率${financial.solvency.debt_ratio.toFixed(1)}%，需关注债务风险` })
  }

  // 营收下滑
  if (financial.growth?.revenue_growth < 0) {
    items.push({ severity: 'high', title: '营收负增长', desc: `营收同比下降${Math.abs(financial.growth.revenue_growth).toFixed(1)}%，需分析原因` })
  }

  // 利润下滑
  if (financial.growth?.profit_growth < 0) {
    items.push({ severity: 'medium', title: '利润下滑', desc: `净利润同比下降${Math.abs(financial.growth.profit_growth).toFixed(1)}%` })
  }

  // ROE偏低
  if (financial.profitability?.roe < 5 && financial.profitability?.roe > 0) {
    items.push({ severity: 'medium', title: 'ROE偏低', desc: `ROE仅${financial.profitability.roe.toFixed(1)}%，盈利能力有待提升` })
  }

  return items
})

// 战略建议
const strategicSuggestions = computed(() => {
  if (!store.companyData) return []

  const suggestions = []
  const stats = store.companyStats

  if (!stats) return suggestions

  if (stats.healthScore >= 80) {
    suggestions.push({
      icon: TrendCharts,
      title: '维持优势，持续增长',
      desc: '企业财务状况健康，建议保持现有战略方向，同时探索新的增长点'
    })
  }

  if (stats.riskLevel === 'high') {
    suggestions.push({
      icon: Warning,
      title: '风险管控优先',
      desc: '当前风险较高，建议优先进行风险评估和控制，优化债务结构'
    })
  }

  if (stats.revenueGrowth < 10) {
    suggestions.push({
      icon: TopRight,
      title: '寻求增长突破',
      desc: '营收增长放缓，建议开拓新市场、优化产品结构或寻求战略合作'
    })
  }

  return suggestions
})
</script>

<template>
  <div class="enterprise-overview">
    <template v-if="!store.selectedCompanyCode">
      <el-empty description="请先在导航栏选择要分析的企业">
        <el-button type="primary" @click="store.init()">开始分析</el-button>
      </el-empty>
    </template>

    <template v-else-if="store.loading">
      <LoadingSpinner text="正在加载企业数据..." />
    </template>

    <template v-else>
      <!-- 核心指标概览 -->
      <div class="overview-header">
        <div class="header-left">
          <h2 class="page-title">
            {{ store.companyData?.company?.company_name || '企业' }} 健康概览
          </h2>
          <p class="page-subtitle">综合财务健康评估与战略发展建议</p>
        </div>
        <div class="header-right">
          <el-tag :type="store.companyStats?.healthLevel === 'good' ? 'success' : store.companyStats?.healthLevel === 'warning' ? 'warning' : 'danger'" size="large">
            {{ store.companyStats?.healthLevel === 'good' ? '健康' : store.companyStats?.healthLevel === 'warning' ? '一般' : '需关注' }}
          </el-tag>
        </div>
      </div>

      <!-- 核心仪表盘区域 -->
      <el-row :gutter="16" class="dashboard-row">
        <el-col :xs="24" :sm="12" :md="8">
          <el-card class="dashboard-card health-card">
            <template #header>
              <div class="card-header">
                <el-icon><TrendCharts /></el-icon>
                <span>健康度评分</span>
              </div>
            </template>
            <div class="health-gauge-wrapper">
              <HealthGauge
                :score="store.companyStats?.healthScore || 0"
                :level="store.companyStats?.healthLevel"
              />
            </div>
            <div class="score-info">
              <span class="score-value">{{ (store.companyStats?.healthScore || 0).toFixed(1) }}</span>
              <span class="score-unit">/ 100</span>
            </div>
          </el-card>
        </el-col>

        <el-col :xs="24" :sm="12" :md="8">
          <el-card class="dashboard-card">
            <template #header>
              <div class="card-header">
                <el-icon><Warning /></el-icon>
                <span>风险等级</span>
              </div>
            </template>
            <div class="risk-content">
              <RiskBadge :level="store.companyStats?.riskLevel" :count="store.companyStats?.riskCount" />
              <p class="risk-desc">
                识别到 <strong>{{ store.companyStats?.riskCount || 0 }}</strong> 项风险指标
              </p>
              <el-tag
                :type="store.companyStats?.riskLevel === 'high' ? 'danger' : store.companyStats?.riskLevel === 'medium' ? 'warning' : 'success'"
                size="small"
              >
                {{ store.companyStats?.riskLevel === 'high' ? '高风险' : store.companyStats?.riskLevel === 'medium' ? '中风险' : '低风险' }}
              </el-tag>
            </div>
          </el-card>
        </el-col>

        <el-col :xs="24" :sm="12" :md="8">
          <el-card class="dashboard-card">
            <template #header>
              <div class="card-header">
                <el-icon><Timer /></el-icon>
                <span>综合评级</span>
              </div>
            </template>
            <div class="rating-content">
              <div class="rating-badge" :class="store.companyStats?.healthLevel">
                {{ store.companyStats?.healthLevel === 'good' ? 'A' : store.companyStats?.healthLevel === 'warning' ? 'B' : 'C' }}
              </div>
              <p class="rating-desc">
                基于32年历史数据分析
              </p>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 关键财务指标 -->
      <el-card class="section-card">
        <template #header>
          <div class="section-header">
            <el-icon><Coin /></el-icon>
            <span>核心财务指标</span>
          </div>
        </template>
        <el-row :gutter="16">
          <el-col :xs="12" :sm="8" :md="6">
            <MetricCard
              title="营业收入"
              :value="store.companyStats?.revenue"
              :precision="2"
              suffix="元"
              :trend="store.companyStats?.revenueGrowth"
            />
          </el-col>
          <el-col :xs="12" :sm="8" :md="6">
            <MetricCard
              title="净利润"
              :value="store.companyStats?.netProfit"
              :precision="2"
              suffix="元"
            />
          </el-col>
          <el-col :xs="12" :sm="8" :md="6">
            <MetricCard
              title="ROE"
              :value="store.companyStats?.roe"
              :precision="2"
              suffix="%"
            />
          </el-col>
          <el-col :xs="12" :sm="8" :md="6">
            <MetricCard
              title="资产负债率"
              :value="store.companyStats?.debtRatio"
              :precision="2"
              suffix="%"
            />
          </el-col>
        </el-row>
      </el-card>

      <!-- 双栏布局：问题与机会 -->
      <el-row :gutter="16" class="analysis-row">
        <!-- 当前问题 -->
        <el-col :xs="24" :md="12">
          <el-card class="section-card issues-card">
            <template #header>
              <div class="section-header warning">
                <el-icon><Warning /></el-icon>
                <span>需要关注的问题</span>
              </div>
            </template>
            <div class="issues-list" v-if="issues.length > 0">
              <el-alert
                v-for="(issue, index) in issues"
                :key="index"
                :title="issue.title"
                :description="issue.desc"
                :type="issue.severity === 'high' ? 'error' : 'warning'"
                show-icon
                :closable="false"
                class="issue-item"
              />
            </div>
            <el-empty v-else description="暂无显著问题" :image-size="60" />
          </el-card>
        </el-col>

        <!-- 发展机会 -->
        <el-col :xs="24" :md="12">
          <el-card class="section-card opportunities-card">
            <template #header>
              <div class="section-header success">
                <el-icon><TopRight /></el-icon>
                <span>发展机会与优势</span>
              </div>
            </template>
            <div class="opportunities-list" v-if="opportunities.length > 0">
              <el-alert
                v-for="(opp, index) in opportunities"
                :key="index"
                :title="opp.title"
                :description="opp.desc"
                :type="opp.type"
                show-icon
                :closable="false"
                class="opp-item"
              />
            </div>
            <el-empty v-else description="正在分析中..." :image-size="60" />
          </el-card>
        </el-col>
      </el-row>

      <!-- 风险点详情 -->
      <el-card class="section-card" v-if="riskPoints.length > 0">
        <template #header>
          <div class="section-header">
            <el-icon><DataAnalysis /></el-icon>
            <span>风险点详情</span>
          </div>
        </template>
        <el-descriptions :column="1" border>
          <el-descriptions-item
            v-for="(risk, index) in riskPoints"
            :key="index"
            :label="risk.category || `风险${Number(index) + 1}`"
          >
            <el-tag :type="risk.level === 'high' ? 'danger' : risk.level === 'medium' ? 'warning' : 'info'" size="small">
              {{ risk.level === 'high' ? '高' : risk.level === 'medium' ? '中' : '低' }}
            </el-tag>
            <span class="risk-detail-text">{{ risk.description }}</span>
          </el-descriptions-item>
        </el-descriptions>
      </el-card>

      <!-- 战略建议 -->
      <el-card class="section-card" v-if="strategicSuggestions.length > 0">
        <template #header>
          <div class="section-header">
            <el-icon><TrendCharts /></el-icon>
            <span>战略发展建议</span>
          </div>
        </template>
        <div class="suggestions-grid">
          <div v-for="(suggestion, index) in strategicSuggestions" :key="index" class="suggestion-item">
            <div class="suggestion-icon">
              <el-icon :size="24"><component :is="suggestion.icon" /></el-icon>
            </div>
            <div class="suggestion-content">
              <h4>{{ suggestion.title }}</h4>
              <p>{{ suggestion.desc }}</p>
            </div>
          </div>
        </div>
      </el-card>
    </template>
  </div>
</template>

<style scoped lang="scss">
.enterprise-overview {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-height: 0;
}

.overview-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 16px 0;

  .page-title {
    margin: 0;
    font-size: 24px;
    font-weight: 600;
    color: #303133;
  }

  .page-subtitle {
    margin: 4px 0 0;
    font-size: 14px;
    color: #909399;
  }
}

.dashboard-row {
  margin-bottom: 0;
}

.dashboard-card {
  height: 100%;

  .card-header {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 15px;
    font-weight: 500;
    color: #606266;
  }

  &.health-card {
    text-align: center;

    .health-gauge-wrapper {
      height: 160px;
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .score-info {
      margin-top: 8px;

      .score-value {
        font-size: 32px;
        font-weight: 700;
        color: #303133;
      }

      .score-unit {
        font-size: 14px;
        color: #909399;
      }
    }
  }

  .risk-content, .rating-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 160px;
    gap: 12px;

    .risk-desc, .rating-desc {
      font-size: 14px;
      color: #606266;
      margin: 0;
    }
  }

  .rating-badge {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 36px;
    font-weight: 700;
    color: #fff;

    &.good {
      background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
    }

    &.warning {
      background: linear-gradient(135deg, #e6a23c 0%, #f56c6c 100%);
    }

    &.danger, &.unknown {
      background: linear-gradient(135deg, #f56c6c 0%, #f78989 100%);
    }
  }
}

.section-card {
  .section-header {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 16px;
    font-weight: 600;
    color: #303133;

    &.warning {
      color: #e6a23c;
    }

    &.success {
      color: #67c23a;
    }
  }
}

.issues-card, .opportunities-card {
  height: 100%;

  .issues-list, .opportunities-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .issue-item, .opp-item {
    border-radius: 8px;
  }
}

.risk-detail-text {
  margin-left: 12px;
  color: #606266;
}

.suggestions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 16px;

  .suggestion-item {
    display: flex;
    gap: 12px;
    padding: 16px;
    background: linear-gradient(135deg, #f5f7fa 0%, #fff 100%);
    border-radius: 12px;
    border: 1px solid #ebeef5;
    transition: all 0.3s ease;

    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
    }

    .suggestion-icon {
      width: 48px;
      height: 48px;
      border-radius: 12px;
      background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
      display: flex;
      align-items: center;
      justify-content: center;
      color: #fff;
      flex-shrink: 0;
    }

    .suggestion-content {
      h4 {
        margin: 0 0 4px;
        font-size: 15px;
        font-weight: 600;
        color: #303133;
      }

      p {
        margin: 0;
        font-size: 13px;
        color: #606266;
        line-height: 1.5;
      }
    }
  }
}

@media (max-width: 768px) {
  .overview-header {
    flex-direction: column;
    gap: 12px;

    .header-right {
      align-self: flex-start;
    }
  }

  .dashboard-card .rating-content .rating-badge {
    width: 60px;
    height: 60px;
    font-size: 28px;
  }
}
</style>
