<script setup lang="ts">
import { ref, computed } from 'vue'
import { ElRow, ElCol, ElCard, ElTable, ElProgress, ElTag, ElAlert, ElSkeleton, ElEmpty } from 'element-plus'

interface ComparisonData {
  companies: string[]
  stock_codes: string[]
  health_score: { values: number[]; unit: string }
  revenue: { values: number[]; unit: string }
  revenue_growth: { values: number[]; unit: string }
  net_profit: { values: number[]; unit: string }
  roe: { values: number[]; unit: string }
  risk_level: { values: string[]; unit: string }
}

interface Props {
  data: ComparisonData
  loading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  loading: false
})

// 表格数据
const tableData = computed(() => {
  const metrics = [
    { key: 'health_score', label: '健康度评分', unit: '分' },
    { key: 'revenue', label: '营业收入', unit: '亿元' },
    { key: 'revenue_growth', label: '营收增长率', unit: '%' },
    { key: 'net_profit', label: '净利润', unit: '亿元' },
    { key: 'roe', label: 'ROE', unit: '%' }
  ]

  return metrics.map(metric => {
    const row: any = {
      metric: metric.label
    }

    props.data.companies.forEach((company, index) => {
      const value = props.data[metric.key as keyof ComparisonData]?.values[index]
      row[company] = value !== null && value !== undefined ? `${value}${metric.unit}` : '-'
    })

    return row
  })
})

// 获取健康度等级和颜色
const getHealthLevel = (score: number) => {
  if (score >= 80) return { level: '优秀', color: 'success' }
  if (score >= 60) return { level: '良好', color: 'primary' }
  if (score >= 40) return { level: '一般', color: 'warning' }
  return { level: '较差', color: 'danger' }
}

// 获取风险等级颜色
const getRiskColor = (level: string) => {
  const colorMap: Record<string, string> = {
    '低': 'success',
    '中': 'warning',
    '高': 'danger'
  }
  return colorMap[level] || 'info'
}
</script>

<template>
  <div class="comparison-result">
    <!-- 数据表格 -->
    <el-card class="result-card">
      <template #header>
        <div class="card-header">
          <span class="card-title">📊 数据对比表格</span>
        </div>
      </template>

      <el-skeleton :loading="loading" animated :rows="5">
        <el-table :data="tableData" stripe border>
          <el-table-column prop="metric" label="指标" width="120" fixed />
          <el-table-column
            v-for="company in data.companies"
            :key="company"
            :prop="company"
            :label="company"
            align="center"
          />
        </el-table>
      </el-skeleton>
    </el-card>

    <!-- 关键指标可视化 -->
    <el-row :gutter="16">
      <el-col :xs="24" :sm="12">
        <el-card class="result-card">
          <template #header>
            <span class="card-title">🏥 健康度评分</span>
          </template>

          <el-skeleton :loading="loading" animated :rows="3">
            <div v-if="data.health_score" class="metric-bars">
              <div
                v-for="(company, index) in data.companies"
                :key="company"
                class="metric-bar-item"
              >
                <div class="bar-header">
                  <span class="company-name">{{ company }}</span>
                  <span class="metric-value">{{ data.health_score.values[index] !== null && data.health_score.values[index] !== undefined ? data.health_score.values[index] : '-' }}分</span>
                </div>
                <el-progress
                  v-if="data.health_score.values[index] !== null && data.health_score.values[index] !== undefined"
                  :percentage="data.health_score.values[index]"
                  :color="getHealthLevel(data.health_score.values[index]).color === 'success' ? '#67c23a' :
                         getHealthLevel(data.health_score.values[index]).color === 'primary' ? '#409eff' :
                         getHealthLevel(data.health_score.values[index]).color === 'warning' ? '#e6a23c' : '#f56c6c'"
                  :show-text="false"
                />
                <div v-else class="no-data-bar">-</div>
              </div>
            </div>
          </el-skeleton>
        </el-card>
      </el-col>

      <el-col :xs="24" :sm="12">
        <el-card class="result-card">
          <template #header>
            <span class="card-title">💰 营收规模</span>
          </template>

          <el-skeleton :loading="loading" animated :rows="3">
            <div v-if="data.revenue" class="metric-bars">
              <div
                v-for="(company, index) in data.companies"
                :key="company"
                class="metric-bar-item"
              >
                <div class="bar-header">
                  <span class="company-name">{{ company }}</span>
                  <span class="metric-value">{{ data.revenue.values[index] !== null && data.revenue.values[index] !== undefined ? data.revenue.values[index] : '-' }}亿元</span>
                </div>
                <el-progress
                  v-if="data.revenue.values[index] !== null && data.revenue.values[index] !== undefined"
                  :percentage="Math.min(100, (data.revenue.values[index] / Math.max(...data.revenue.values.filter(v => v !== null && v !== undefined))) * 100)"
                  :show-text="false"
                />
                <div v-else class="no-data-bar">-</div>
              </div>
            </div>
          </el-skeleton>
        </el-card>
      </el-col>
    </el-row>

    <!-- 增长率对比 -->
    <el-card class="result-card">
      <template #header>
        <span class="card-title">📈 营收增长率对比</span>
      </template>

      <el-skeleton :loading="loading" animated :rows="3">
        <div v-if="data.revenue_growth" class="growth-bars">
          <div
            v-for="(company, index) in data.companies"
            :key="company"
            class="growth-bar-item"
          >
            <div class="growth-header">
              <span class="company-name">{{ company }}</span>
              <el-tag
                v-if="data.revenue_growth.values[index] !== null && data.revenue_growth.values[index] !== undefined"
                :type="data.revenue_growth.values[index] > 0 ? 'success' : 'danger'"
                size="small"
              >
                {{ data.revenue_growth.values[index] > 0 ? '+' : '' }}{{ data.revenue_growth.values[index] }}%
              </el-tag>
              <el-tag v-else type="info" size="small">-</el-tag>
            </div>
            <el-progress
              v-if="data.revenue_growth.values[index] !== null && data.revenue_growth.values[index] !== undefined"
              :percentage="Math.abs(data.revenue_growth.values[index])"
              :color="data.revenue_growth.values[index] > 0 ? '#67c23a' : '#f56c6c'"
              :show-text="false"
            />
            <div v-else class="no-data-bar">-</div>
          </div>
        </div>
      </el-skeleton>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.comparison-result {
  .result-card {
    margin-bottom: var(--spacing-md);
    border-radius: var(--border-radius-lg);
    overflow: hidden;

    :deep(.el-card__header) {
      padding: 14px 20px;
      background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
      border-bottom: 1px solid var(--border-lighter);
    }

    .card-title {
      font-size: 18px;
      font-weight: 700;
      color: var(--text-primary);
      display: flex;
      align-items: center;
      gap: 8px;

      &::before {
        content: '';
        width: 4px;
        height: 18px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 2px;
      }
    }

    // 美化Element Plus表格
    :deep(.el-table) {
      border-radius: 8px;
      overflow: hidden;
      font-size: 13px;

      th.el-table__cell {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: #fff !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        padding: 14px 12px !important;
        border: none !important;
        letter-spacing: 0.5px;

        .cell {
          color: #fff;
        }
      }

      td.el-table__cell {
        padding: 12px;
        border-bottom: 1px solid #eee;
        color: var(--text-regular);
        font-size: 13px;

        &:first-child {
          font-weight: 600;
          color: var(--text-primary);
          background: #fafbfc;
        }
      }

      .el-table__row {
        transition: background 0.2s;

        &:hover td {
          background: rgba(102, 126, 234, 0.05) !important;
        }
      }

      // 斑马纹
      .el-table__row--striped td {
        background: #f8f9fa;

        &:first-child {
          background: #f0f2f5;
        }
      }
    }
  }

  .metric-bars,
  .growth-bars {
    .metric-bar-item,
    .growth-bar-item {
      margin-bottom: var(--spacing-md);
      padding: 12px;
      background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
      border-radius: 8px;
      border: 1px solid #eee;
      transition: all 0.3s ease;

      &:hover {
        border-color: rgba(102, 126, 234, 0.3);
        box-shadow: 0 2px 8px rgba(102, 126, 234, 0.1);
      }

      &:last-child {
        margin-bottom: 0;
      }

      .bar-header,
      .growth-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;

        .company-name {
          font-size: 14px;
          font-weight: 600;
          color: var(--text-primary);
        }

        .metric-value {
          font-size: 15px;
          font-weight: 700;
          color: var(--el-color-primary);
          font-family: 'SF Mono', 'Monaco', monospace;
        }
      }

      .no-data-bar {
        height: 8px;
        background: var(--border-lighter);
        border-radius: 4px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: var(--text-secondary);
        font-size: 12px;
      }
    }
  }
}
</style>
