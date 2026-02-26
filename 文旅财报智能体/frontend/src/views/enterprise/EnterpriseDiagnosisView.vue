<script setup lang="ts">
import { onMounted, computed } from 'vue'
import {
  ElRow,
  ElCol,
  ElCard,
  ElTag,
  ElDescriptions,
  ElDescriptionsItem,
  ElAlert,
  ElEmpty
} from 'element-plus'
import { Warning, DocumentChecked, Moon } from '@element-plus/icons-vue'
import { useEnterpriseStore } from '@/stores/enterprise'
import { useCompanyStore } from '@/stores/company'

const store = useEnterpriseStore()
const companyStore = useCompanyStore()

onMounted(() => {
  if (!store.selectedCompanyCode) {
    store.init()
  }
})

// 获取行业排名
function getIndustryRanking(healthScore: number): string {
  if (healthScore >= 80) return '前20%'
  if (healthScore >= 60) return '前50%'
  return '后50%'
}
</script>

<template>
  <div class="enterprise-diagnosis">
    <template v-if="!store.selectedCompanyCode">
      <el-empty description="请先选择一家企业开始分析" />
    </template>

    <template v-else-if="store.loading">
      <el-empty description="正在加载数据..." />
    </template>

    <template v-else>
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
                  <span v-if="store.companyData?.financial?.profitability">
                    ROE: {{ store.companyData.financial.profitability.roe?.toFixed(2) }}%
                    <el-tag
                      :type="parseFloat(store.companyData.financial.profitability.roe) > 10 ? 'success' : 'info'"
                    >
                      {{ parseFloat(store.companyData.financial.profitability.roe) > 10 ? '优秀' : '待改进' }}
                    </el-tag>
                  </span>
                </div>
              </div>
              <div class="diagnosis-item">
                <span class="diagnosis-label">偿债能力</span>
                <div class="diagnosis-result">
                  <span v-if="store.companyData?.financial?.solvency">
                    资产负债率: {{ store.companyData.financial.solvency.debt_ratio?.toFixed(2) }}%
                    <el-tag
                      :type="parseFloat(store.companyData.financial.solvency.debt_ratio) < 61 ? 'success' : 'warning'"
                    >
                      {{ parseFloat(store.companyData.financial.solvency.debt_ratio) < 61 ? '健康' : '偏高' }}
                    </el-tag>
                  </span>
                </div>
              </div>
              <div class="diagnosis-item">
                <span class="diagnosis-label">成长性</span>
                <div class="diagnosis-result">
                  <span v-if="store.companyData?.financial?.growth">
                    营收增长率: {{ store.companyData.financial.growth.revenue_growth?.toFixed(2) }}%
                    <el-tag
                      :type="parseFloat(store.companyData.financial.growth.revenue_growth) > 20 ? 'success' : 'info'"
                    >
                      {{ parseFloat(store.companyData.financial.growth.revenue_growth) > 20 ? '高速增长' : '正常' }}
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
              v-for="risk in store.companyData?.risk?.risks.slice(0, 3)"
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
        <div class="diagnosis-section" v-if="store.improvementSuggestions.length > 0">
          <h4 class="section-subtitle">
            <el-icon><Moon /></el-icon>
            战略优化建议
          </h4>
          <div class="suggestions-list">
            <div
              v-for="suggestion in store.improvementSuggestions"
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

      <!-- 行业对标 -->
      <el-card style="margin-top: 16px;">
        <template #header>
          <span class="card-title">行业对标分析</span>
        </template>

        <div class="benchmark-content">
          <h4>与行业龙头对比</h4>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="公司">
              {{ companyStore.getCompanyByCode(store.selectedCompanyCode)?.company_name }}
            </el-descriptions-item>
            <el-descriptions-item label="健康度">
              <el-tag :type="store.companyStats?.healthLevel === 'good' ? 'success' : 'info'">
                {{ store.companyStats?.healthScore?.toFixed(1) || 0 }}分
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="行业地位">
              <el-tag type="info">{{ getIndustryRanking(store.companyStats?.healthScore || 0) }}</el-tag>
            </el-descriptions-item>
          </el-descriptions>

          <h4 style="margin-top: 16px;">与行业基准对比</h4>
          <div class="benchmark-comparison">
            <div class="benchmark-item">
              <span class="benchmark-label">ROE</span>
              <span class="benchmark-value">{{ store.companyData?.financial?.profitability?.roe?.toFixed(2) }}%</span>
              <span class="benchmark-baseline">行业基准: 10%</span>
            </div>
            <div class="benchmark-item">
              <span class="benchmark-label">毛利率</span>
              <span class="benchmark-value">{{ store.companyData?.financial?.profitability?.gross_profit_margin?.toFixed(2) }}%</span>
              <span class="benchmark-baseline">行业基准: 27.85%</span>
            </div>
            <div class="benchmark-item">
              <span class="benchmark-label">资产负债率</span>
              <span class="benchmark-value">{{ store.companyData?.financial?.solvency?.debt_ratio?.toFixed(2) }}%</span>
              <span class="benchmark-baseline">行业基准: 61%</span>
            </div>
          </div>
        </div>
      </el-card>
    </template>
  </div>
</template>

<style scoped lang="scss">
.enterprise-diagnosis {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;

  .card-title {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
  }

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
}
</style>
