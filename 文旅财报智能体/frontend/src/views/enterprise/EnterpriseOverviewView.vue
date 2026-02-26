<script setup lang="ts">
import { onMounted } from 'vue'
import {
  ElRow,
  ElCol,
  ElCard,
  ElSelect,
  ElIcon,
  ElButton,
  ElEmpty,
  ElTag,
  ElDivider,
  ElMessage
} from 'element-plus'
import { OfficeBuilding, Document, Tickets, Download } from '@element-plus/icons-vue'
import HealthGauge from '@/components/HealthGauge.vue'
import RiskBadge from '@/components/RiskBadge.vue'
import MetricCard from '@/components/MetricCard.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import { useEnterpriseStore } from '@/stores/enterprise'
import { useCompanyStore } from '@/stores/company'

const store = useEnterpriseStore()
const companyStore = useCompanyStore()

onMounted(() => {
  if (!store.selectedCompanyCode) {
    store.init()
  }
})
</script>

<template>
  <div class="enterprise-overview">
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
            :model-value="store.selectedCompanyCode"
            @change="store.selectCompany"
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
              :class="['company-item', { active: store.selectedCompanyCode === company.stock_code }]"
              @click="store.selectCompany(company.stock_code)"
            >
              <div class="company-item-header">
                <span class="company-name">{{ company.company_name }}</span>
                <el-tag v-if="company.company_type" size="small" type="info">{{ company.company_type }}</el-tag>
              </div>
            </div>
          </div>
        </el-card>

        <!-- 快捷操作 -->
        <el-card class="actions-card" v-if="store.companyData">
          <template #header>
            <div class="card-title">
              <el-icon><Download /></el-icon>
              <span>快捷操作</span>
            </div>
          </template>

          <div class="action-buttons">
            <el-button
              type="primary"
              @click="store.exportDiagnosticReport"
              :loading="store.exporting.report"
              :disabled="store.exporting.report"
              size="large"
              block
            >
              <el-icon><Document /></el-icon>
              <span>导出诊断报告</span>
            </el-button>

            <el-divider style="margin: 12px 0;" />

            <el-button
              link
              @click="store.exportFinancialData"
              :loading="store.exporting.excel"
              :disabled="store.exporting.excel"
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

      <!-- 右侧：概览内容 -->
      <div class="overview-content">
        <template v-if="!store.selectedCompanyCode">
          <el-empty description="请先选择一家企业开始分析">
            <el-button type="primary" @click="companyStore.companies[0]?.stock_code && store.selectCompany(companyStore.companies[0].stock_code)">
              选择第一家企业
            </el-button>
          </el-empty>
        </template>

        <template v-else-if="store.loading">
          <LoadingSpinner text="正在加载企业数据..." />
        </template>

        <template v-else>
          <!-- 诊断仪表盘 -->
          <div class="dashboard-section" v-if="store.companyStats">
            <el-row :gutter="16">
              <!-- 健康度仪表盘 -->
              <el-col :xs="24" :sm="12" :md="12">
                <el-card class="dashboard-card health-card">
                  <div class="dashboard-header">
                    <h3>健康度评分</h3>
                    <el-tag :type="store.companyStats.healthLevel === 'good' ? 'success' : store.companyStats.healthLevel === 'warning' ? 'warning' : 'danger'">
                      {{ store.companyStats.healthLevel === 'good' ? '优秀' : store.companyStats.healthLevel === 'warning' ? '一般' : '较差' }}
                    </el-tag>
                  </div>
                  <div class="gauge-container">
                    <HealthGauge
                      :score="store.companyStats.healthScore"
                      :level="store.companyStats.healthLevel"
                    />
                  </div>
                  <div class="gauge-value">
                    <div class="value">{{ store.companyStats.healthScore.toFixed(1) }}</div>
                    <div class="label">满分100分</div>
                  </div>
                </el-card>
              </el-col>

              <!-- 风险等级 -->
              <el-col :xs="24" :sm="12" :md="12">
                <el-card class="dashboard-card">
                  <div class="dashboard-header">
                    <h3>风险等级</h3>
                    <RiskBadge :level="store.companyStats.riskLevel" :count="store.companyStats.riskCount" />
                  </div>
                  <div class="risk-summary">
                    <p class="risk-description">
                      发现 <strong>{{ store.companyStats.riskCount }}</strong> 项风险指标需要关注
                    </p>
                    <p class="risk-detail">
                      {{ store.companyStats.riskLevel === 'high' ? '高风险' : store.companyStats.riskLevel === 'medium' ? '中风险' : '低风险' }}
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
                  :value="store.companyStats.revenue"
                  :precision="2"
                  suffix="元"
                  :trend="store.companyStats.revenueGrowth"
                />
              </el-col>
              <el-col :xs="12" :sm="6">
                <MetricCard
                  title="营收增长率"
                  :value="store.companyStats.revenueGrowth"
                  :precision="2"
                  suffix="%"
                  :trend="store.companyStats.revenueGrowth"
                />
              </el-col>
            </el-row>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.enterprise-overview {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.enterprise-layout {
  display: flex;
  gap: var(--spacing-lg);
  flex: 1;

  @media (max-width: 768px) {
    flex-direction: column;
  }
}

.company-selector {
  width: 280px;
  flex-shrink: 0;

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
    }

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
  }
}

.overview-content {
  flex: 1;
  min-width: 0;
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

.metrics-section {
  margin-bottom: var(--spacing-lg);
}
</style>
