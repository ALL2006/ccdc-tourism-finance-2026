<script setup lang="ts">
import { onMounted, computed, ref } from 'vue'
import { ElRow, ElCol, ElCard, ElButton, ElStatistic, ElTabs, ElTabPane } from 'element-plus'
import { TrendCharts, Star, Top, DataAnalysis, Grid, DataLine, ChatDotRound } from '@element-plus/icons-vue'
import CompanyCardEnhanced from '@/components/CompanyCardEnhanced.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import ComparisonView from '@/components/ComparisonView.vue'
import ComparisonTable from '@/components/ComparisonTable.vue'
import ComparisonAIAnalysis from '@/components/ComparisonAIAnalysis.vue'
import InvestorChatView from './InvestorChatView.vue'
import { useInvestorStore } from '@/stores/investor'
import { useOnboardingStore } from '@/stores/onboarding'

const investorStore = useInvestorStore()
const onboardingStore = useOnboardingStore()

// 当前激活的Tab
const activeTab = ref('overview')

onMounted(() => {
  investorStore.loadCompaniesData()
})

// 计算统计数据
const statsData = computed(() => {
  const companies = investorStore.companiesData
  if (companies.length === 0) return { total: 0, avgHealth: 0, highGrowth: 0, excellentCount: 0 }

  const total = companies.length
  const healthScores = companies.filter(c => c.healthScore !== undefined).map(c => c.healthScore as number)
  const avgHealth = healthScores.length > 0
    ? Math.round(healthScores.reduce((a, b) => a + b, 0) / healthScores.length)
    : 0
  const highGrowth = companies.filter(c => c.revenueGrowth && c.revenueGrowth > 20).length
  const excellentCount = companies.filter(c => c.healthScore && c.healthScore >= 80).length

  return { total, avgHealth, highGrowth, excellentCount }
})

// 开始引导
const startTour = () => {
  onboardingStore.startTour()
}
</script>

<template>
  <div class="investor-overview">
    <!-- 欢迎区域 -->
    <el-card class="welcome-card">
      <div class="welcome-content">
        <div class="welcome-text">
          <h1 class="welcome-title">
            <span class="gradient-text">文旅企业投资概览</span>
          </h1>
          <p class="welcome-desc">
            AI驱动的财务分析平台，帮助您发现文旅行业投资机会。点击任意公司卡片查看详细分析，或使用智能问数直接提问。
          </p>
        </div>
        <div class="welcome-action" v-if="!onboardingStore.hasCompletedTour">
          <el-button type="primary" size="large" @click="startTour" class="tour-btn">
            <el-icon><DataAnalysis /></el-icon>
            <span>开始引导</span>
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 快速统计卡片 -->
    <el-row :gutter="16" class="stats-row">
      <el-col :xs="12" :sm="6">
        <el-card class="stat-card stat-total" shadow="hover">
          <div class="stat-content">
            <el-icon class="stat-icon"><TrendCharts /></el-icon>
            <el-statistic title="文旅企业" :value="statsData.total" suffix="家" />
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="6">
        <el-card class="stat-card stat-health" shadow="hover">
          <div class="stat-content">
            <el-icon class="stat-icon"><Star /></el-icon>
            <el-statistic title="平均健康度" :value="statsData.avgHealth" suffix="分" />
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="6">
        <el-card class="stat-card stat-growth" shadow="hover">
          <div class="stat-content">
            <el-icon class="stat-icon"><Top /></el-icon>
            <el-statistic title="高增长企业" :value="statsData.highGrowth" suffix="家" />
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="6">
        <el-card class="stat-card stat-excellent" shadow="hover">
          <div class="stat-content">
            <el-icon class="stat-icon"><Star /></el-icon>
            <el-statistic title="优秀企业" :value="statsData.excellentCount" suffix="家" />
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 功能说明区 -->
    <el-card class="features-hint-card" v-if="!onboardingStore.hasCompletedTour">
      <div class="features-hint">
        <div class="hint-item">
          <span class="hint-icon">📊</span>
          <span class="hint-text">点击卡片查看公司<strong>健康度评估</strong></span>
        </div>
        <div class="hint-item">
          <span class="hint-icon">📈</span>
          <span class="hint-text">切换到<strong>公司对比</strong>进行多公司分析</span>
        </div>
        <div class="hint-item">
          <span class="hint-icon">🤖</span>
          <span class="hint-text">使用<strong>智能问数</strong>直接提问</span>
        </div>
      </div>
    </el-card>

    <!-- Tab切换区域 -->
    <el-card class="main-tabs-card">
      <el-tabs v-model="activeTab" class="main-tabs">
        <el-tab-pane name="overview">
          <template #label>
            <span class="tab-label">
              <el-icon><Grid /></el-icon>
              <span>公司概览</span>
            </span>
          </template>

          <!-- 加载状态 -->
          <LoadingSpinner v-if="investorStore.loading" text="正在加载公司数据..." />

          <!-- 公司卡片列表 -->
          <template v-else>
            <div v-if="investorStore.companiesData.length > 0" class="companies-section">
              <el-row :gutter="20">
                <el-col
                  v-for="(item, index) in investorStore.companiesData"
                  :key="item.company.stock_code"
                  :xs="24"
                  :sm="12"
                  :md="8"
                  :lg="6"
                  class="company-col"
                >
                  <CompanyCardEnhanced
                    :company="item.company"
                    :health-score="item.healthScore"
                    :health-level="item.healthLevel"
                    :revenue="item.revenue"
                    :revenue-growth="item.revenueGrowth"
                    :net-profit="item.netProfit"
                    :roe="item.roe"
                    :index="index"
                  />
                </el-col>
              </el-row>
            </div>

            <el-empty v-else description="暂无公司数据" :image-size="200" />
          </template>
        </el-tab-pane>

        <el-tab-pane name="comparison">
          <template #label>
            <span class="tab-label">
              <el-icon><DataLine /></el-icon>
              <span>公司对比</span>
            </span>
          </template>

          <!-- 对比选择界面 -->
          <ComparisonView
            v-if="!investorStore.comparisonState.isActive"
            @compare="investorStore.startComparison"
          />

          <!-- 对比结果界面 -->
          <div v-else class="comparison-results">
            <el-button @click="investorStore.resetComparison" style="margin-bottom: 16px;">
              ← 重新选择公司
            </el-button>

            <ComparisonTable
              :data="investorStore.comparisonState.data || {}"
              :loading="investorStore.comparisonState.loading"
            />

            <ComparisonAIAnalysis
              :analysis="investorStore.comparisonState.aiAnalysis"
              :insights="investorStore.comparisonState.insights"
              :loading="investorStore.comparisonState.loading"
              :error="investorStore.comparisonState.error"
            />
          </div>
        </el-tab-pane>

        <el-tab-pane name="chat">
          <template #label>
            <span class="tab-label">
              <el-icon><ChatDotRound /></el-icon>
              <span>智能问数</span>
            </span>
          </template>

          <!-- 智能问数组件 -->
          <InvestorChatView />
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.investor-overview {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
  gap: 16px;

  // 欢迎区域
  .welcome-card {
    border-radius: 16px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: none;
    overflow: hidden;

    :deep(.el-card__body) {
      padding: 24px 32px;
    }

    .welcome-content {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 24px;

      @media (max-width: 768px) {
        flex-direction: column;
        text-align: center;
      }
    }

    .welcome-text {
      flex: 1;

      .welcome-title {
        margin: 0 0 8px 0;
        font-size: 28px;
        font-weight: 700;

        .gradient-text {
          background: linear-gradient(90deg, #ffffff 0%, rgba(255,255,255,0.85) 100%);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
          background-clip: text;
        }
      }

      .welcome-desc {
        margin: 0;
        font-size: 15px;
        color: rgba(255, 255, 255, 0.9);
        line-height: 1.6;
        max-width: 600px;
      }
    }

    .welcome-action {
      .tour-btn {
        background: rgba(255, 255, 255, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.3);
        backdrop-filter: blur(10px);
        font-weight: 600;

        &:hover {
          background: rgba(255, 255, 255, 0.3);
          border-color: rgba(255, 255, 255, 0.5);
        }
      }
    }
  }

  // 统计卡片
  .stats-row {
    margin-bottom: 0;
  }

  .stat-card {
    border-radius: 12px;
    border: none;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);

    &:hover {
      transform: translateY(-4px);
    }

    :deep(.el-card__body) {
      padding: 20px;
    }

    .stat-content {
      display: flex;
      align-items: center;
      gap: 12px;

      .stat-icon {
        font-size: 32px;
        padding: 12px;
        border-radius: 12px;
        color: #ffffff;
      }
    }

    :deep(.el-statistic__head) {
      font-size: 13px;
      color: var(--text-secondary);
      margin-bottom: 4px;
    }

    :deep(.el-statistic__number) {
      font-size: 28px;
      font-weight: 700;
    }

    :deep(.el-statistic__suffix) {
      font-size: 14px;
      color: var(--text-secondary);
      margin-left: 4px;
    }

    &.stat-total {
      .stat-icon { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
    }

    &.stat-health {
      .stat-icon { background: linear-gradient(135deg, #10b981 0%, #34d399 100%); }
      :deep(.el-statistic__number) { color: #10b981; }
    }

    &.stat-growth {
      .stat-icon { background: linear-gradient(135deg, #3b82f6 0%, #60a5fa 100%); }
      :deep(.el-statistic__number) { color: #3b82f6; }
    }

    &.stat-excellent {
      .stat-icon { background: linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%); }
      :deep(.el-statistic__number) { color: #f59e0b; }
    }
  }

  // 功能提示
  .features-hint-card {
    border-radius: 12px;
    background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
    border: 1px solid #bae6fd;

    :deep(.el-card__body) {
      padding: 16px 24px;
    }

    .features-hint {
      display: flex;
      justify-content: center;
      gap: 32px;
      flex-wrap: wrap;

      .hint-item {
        display: flex;
        align-items: center;
        gap: 8px;

        .hint-icon {
          font-size: 20px;
        }

        .hint-text {
          font-size: 14px;
          color: var(--text-secondary);

          strong {
            color: var(--text-primary);
          }
        }
      }
    }
  }

  // 公司列表区域
  .companies-section {
    flex: 1;
    display: flex;
    flex-direction: column;

    .section-title {
      font-size: 18px;
      font-weight: 600;
      color: var(--text-primary);
      margin: 0 0 16px 0;
    }
  }

  .company-col {
    margin-bottom: 16px;
  }

  // 主Tab卡片
  .main-tabs-card {
    flex: 1;
    border-radius: 16px;
    border: none;
    overflow: hidden;

    :deep(.el-card__body) {
      padding: 0;
      height: 100%;
      display: flex;
      flex-direction: column;
    }

    .main-tabs {
      height: 100%;
      display: flex;
      flex-direction: column;

      :deep(.el-tabs__header) {
        margin: 0;
        padding: 0 20px;
        background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
        border-bottom: 1px solid var(--border-lighter);

        .el-tabs__nav-wrap::after {
          display: none;
        }

        .el-tabs__item {
          height: 56px;
          line-height: 56px;
          padding: 0 24px;
          font-size: 15px;
          font-weight: 500;
          color: var(--text-secondary);
          transition: all 0.3s ease;

          .tab-label {
            display: flex;
            align-items: center;
            gap: 8px;

            .el-icon {
              font-size: 18px;
            }
          }

          &:hover {
            color: #667eea;
          }

          &.is-active {
            color: #667eea;
            font-weight: 600;

            .tab-label .el-icon {
              transform: scale(1.1);
            }
          }
        }

        .el-tabs__active-bar {
          height: 3px;
          background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
          border-radius: 2px;
        }
      }

      :deep(.el-tabs__content) {
        flex: 1;
        overflow-y: auto;
        padding: 20px;

        .el-tab-pane {
          height: 100%;
        }
      }
    }
  }

  // 对比结果区域
  .comparison-results {
    flex: 1;
    overflow-y: auto;
  }
}

// 响应式
@media (max-width: 768px) {
  .investor-overview {
    .welcome-card {
      .welcome-text {
        .welcome-title {
          font-size: 22px;
        }

        .welcome-desc {
          font-size: 14px;
        }
      }
    }

    .stat-card {
      margin-bottom: 12px;

      .stat-content {
        .stat-icon {
          font-size: 24px;
          padding: 8px;
        }
      }

      :deep(.el-statistic__number) {
        font-size: 22px;
      }
    }

    .features-hint-card {
      .features-hint {
        flex-direction: column;
        align-items: center;
        gap: 12px;
      }
    }
  }
}
</style>
