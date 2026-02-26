<script setup lang="ts">
import { onMounted, computed } from 'vue'
import {
  ElRow,
  ElCol,
  ElCard,
  ElTag,
  ElProgress,
  ElAlert,
  ElButton,
  ElStatistic,
  ElEmpty
} from 'element-plus'
import { Warning } from '@element-plus/icons-vue'
import EChartComponent from '@/components/EChartComponent.vue'
import { useRegulatorStore } from '@/stores/regulator'
import { useCompanyStore } from '@/stores/company'

const store = useRegulatorStore()
const companyStore = useCompanyStore()

onMounted(() => {
  if (!store.industryData.length) {
    store.init()
  }
})

// 风险热力图配置
const heatmapOption = computed(() => ({
  tooltip: {
    position: 'top',
    formatter: (params: any) => {
      const value = typeof params.value === 'number' ? params.value : 0
      return `${params.name}<br/>健康度: ${value.toFixed(1)}`
    }
  },
  grid: {
    height: '70%',
    top: '10%'
  },
  xAxis: {
    type: 'category',
    data: store.riskHeatmapData.map(item => item.name.substring(0, 4)),
    axisLabel: {
      rotate: 45
    }
  },
  yAxis: {
    type: 'category',
    data: ['健康度'],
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
      color: ['#dd4444', '#ffa600', '#67e0e3']
    }
  },
  series: [{
    name: '健康度',
    type: 'heatmap',
    data: store.riskHeatmapData.map((item, index) => [index, 0, item.value]),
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
</script>

<template>
  <div class="regulator-overview">
    <template v-if="store.loading">
      <el-empty description="正在加载监控数据..." />
    </template>

    <template v-else>
      <!-- 行业概览统计 -->
      <div class="overview-section" v-if="store.industryStats">
        <el-row :gutter="16">
          <el-col :xs="12" :sm="6">
            <el-card class="stat-card">
              <el-statistic title="监控企业总数" :value="store.industryStats.totalCompanies">
                <template #suffix>
                  <span class="stat-suffix">家</span>
                </template>
              </el-statistic>
            </el-card>
          </el-col>
          <el-col :xs="12" :sm="6">
            <el-card class="stat-card stat-card-warning">
              <el-statistic title="高风险企业" :value="store.industryStats.highRiskCount">
                <template #suffix>
                  <span class="stat-suffix">家</span>
                </template>
              </el-statistic>
            </el-card>
          </el-col>
          <el-col :xs="12" :sm="6">
            <el-card class="stat-card stat-card-info">
              <el-statistic title="预警企业" :value="store.industryStats.warningCount">
                <template #suffix>
                  <span class="stat-suffix">家</span>
                </template>
              </el-statistic>
            </el-card>
          </el-col>
          <el-col :xs="12" :sm="6">
            <el-card class="stat-card stat-card-success">
              <el-statistic title="健康企业" :value="store.industryStats.healthyCount">
                <template #suffix>
                  <span class="stat-suffix">家</span>
                </template>
              </el-statistic>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <el-row :gutter="16">
        <!-- 风险热力图 -->
        <el-col :xs="24" :md="14">
          <el-card class="chart-card">
            <template #header>
              <div class="card-title-row">
                <span class="card-title">行业健康度热力图</span>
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
                  <span class="label-count">{{ store.industryStats?.highRiskCount }}</span>
                </div>
                <el-progress
                  :percentage="(store.industryStats?.highRiskCount || 0) / (store.industryStats?.totalCompanies || 1) * 100"
                  :color="'#f56c6c'"
                  :show-text="false"
                />
              </div>
              <div class="distribution-item">
                <div class="distribution-label">
                  <span class="label-text">中风险</span>
                  <span class="label-count">{{ store.industryStats?.warningCount }}</span>
                </div>
                <el-progress
                  :percentage="(store.industryStats?.warningCount || 0) / (store.industryStats?.totalCompanies || 1) * 100"
                  :color="'#e6a23c'"
                  :show-text="false"
                />
              </div>
              <div class="distribution-item">
                <div class="distribution-label">
                  <span class="label-text">低风险</span>
                  <span class="label-count">{{ store.industryStats?.healthyCount }}</span>
                </div>
                <el-progress
                  :percentage="(store.industryStats?.healthyCount || 0) / (store.industryStats?.totalCompanies || 1) * 100"
                  :color="'#67c23a'"
                  :show-text="false"
                />
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 重点预警企业 -->
      <el-card class="alert-card" v-if="store.riskData?.highRiskCompanies?.length > 0">
        <template #header>
          <div class="card-title-row">
            <span class="card-title">
              <el-icon><Warning /></el-icon>
              重点预警企业
            </span>
            <el-tag type="danger" size="small">{{ store.riskData.highRiskCompanies.length }} 家</el-tag>
          </div>
        </template>
        <div class="alert-list">
          <el-alert
            v-for="company in store.riskData.highRiskCompanies"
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
                  @click="store.goToChat(`分析${company.company_name}的风险详情`)"
                >
                  查看详情
                </el-button>
              </div>
            </template>
          </el-alert>
        </div>
      </el-card>
    </template>
  </div>
</template>

<style scoped lang="scss">
.regulator-overview {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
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
</style>
