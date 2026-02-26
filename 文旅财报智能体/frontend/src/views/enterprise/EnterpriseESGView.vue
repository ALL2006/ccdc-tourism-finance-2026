<script setup lang="ts">
import { onMounted } from 'vue'
import {
  ElRow,
  ElCol,
  ElCard,
  ElProgress,
  ElTag,
  ElEmpty
} from 'element-plus'
import ESGRadarChart from '@/components/ESGRadarChart.vue'
import { useEnterpriseStore } from '@/stores/enterprise'

const store = useEnterpriseStore()

onMounted(() => {
  if (!store.selectedCompanyCode) {
    store.init()
  }
})
</script>

<template>
  <div class="enterprise-esg">
    <template v-if="!store.selectedCompanyCode">
      <el-empty description="请先选择一家企业开始分析" />
    </template>

    <template v-else-if="store.loading">
      <el-empty description="正在加载数据..." />
    </template>

    <template v-else>
      <el-card v-if="store.esgData">
        <template #header>
          <span class="card-title">ESG三维度评估</span>
        </template>

        <div class="esg-content">
          <!-- ESG总分和等级 -->
          <div class="esg-summary">
            <div class="esg-score">
              <div class="score-value">{{ store.esgData.esg_score?.toFixed(1) || 0 }}</div>
              <div class="score-label">ESG总分</div>
            </div>
            <div class="esg-rating">
              <div class="rating-value">{{ store.esgData.esg_rating }}</div>
              <div class="rating-label">{{ store.esgData.esg_level }}</div>
            </div>
            <div class="esg-percentile">
              <div class="percentile-value">{{ store.esgData.industry_percentile?.toFixed(1) || 0 }}%</div>
              <div class="percentile-label">行业分位</div>
            </div>
          </div>

          <!-- ESG雷达图 -->
          <div class="esg-radar">
            <ESGRadarChart
              :environmental-score="store.esgData.environmental_score || 0"
              :social-score="store.esgData.social_score || 0"
              :governance-score="store.esgData.governance_score || 0"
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
                  {{ store.esgData.environmental_score?.toFixed(1) || 0 }} / 35
                </div>
                <div class="dimension-bar">
                  <el-progress :percentage="Math.min(100, Math.max(0, (store.esgData.environmental_score || 0) / 35 * 100))" />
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
                  {{ store.esgData.social_score?.toFixed(1) || 0 }} / 35
                </div>
                <div class="dimension-bar">
                  <el-progress :percentage="Math.min(100, Math.max(0, (store.esgData.social_score || 0) / 35 * 100))" />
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
                  {{ store.esgData.governance_score?.toFixed(1) || 0 }} / 30
                </div>
                <div class="dimension-bar">
                  <el-progress :percentage="Math.min(100, Math.max(0, (store.esgData.governance_score || 0) / 30 * 100))" />
                </div>
              </div>
            </el-col>
          </el-row>

          <!-- ESG风险 -->
          <div class="esg-risks" v-if="store.esgData.risks && store.esgData.risks.length > 0">
            <h4>ESG风险提示</h4>
            <div class="risk-items">
              <div
                v-for="risk in store.esgData.risks.slice(0, 3)"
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
    </template>
  </div>
</template>

<style scoped lang="scss">
.enterprise-esg {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;

  .card-title {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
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
      margin-top: var(--spacing-lg);

      h4 {
        font-size: 16px;
        font-weight: 600;
        margin-bottom: var(--spacing-md);
      }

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
</style>
