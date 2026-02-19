<script setup lang="ts">
import { computed } from 'vue'
import EChartComponent from '@/components/EChartComponent.vue'
import type { HistoryTrendData } from '@/api/types'
import { getTrendLineOption } from '@/utils/chart'

interface Props {
  trend: HistoryTrendData
}

const props = defineProps<Props>()

// 营收与利润趋势图
const revenueProfitOption = computed(() =>
  getTrendLineOption(
    props.trend.periods,
    [
      { name: '营收', data: props.trend.revenue, color: '#5470c6' },
      { name: '净利润', data: props.trend.net_profit, color: '#91cc75' }
    ],
    `营收与利润趋势（${props.trend.periods.length}期数据）`,
    '金额（元）'
  )
)

// 盈利能力趋势图
const profitabilityOption = computed(() =>
  getTrendLineOption(
    props.trend.periods,
    [
      { name: 'ROE', data: props.trend.roe, color: '#fac858' },
      { name: 'ROA', data: props.trend.roa, color: '#ee6666' }
    ],
    '盈利能力趋势（ROE/ROA）',
    '百分比（%）'
  )
)

// 健康度评分历史
const healthScoreOption = computed(() =>
  getTrendLineOption(
    props.trend.periods,
    [{ name: '健康度评分', data: props.trend.health_scores, color: '#73c0de' }],
    '健康度评分历史',
    '分'
  )
)
</script>

<template>
  <div class="trend-charts">
    <div class="chart-row">
      <div class="chart-item full-width">
        <h4 class="chart-title">📈 营收与利润趋势（{{ trend.periods.length }}期数据，32年）</h4>
        <EChartComponent :option="revenueProfitOption" style="height: 300px" />
      </div>
    </div>
    <div class="chart-row">
      <div class="chart-item">
        <h4 class="chart-title">💰 盈利能力趋势</h4>
        <EChartComponent :option="profitabilityOption" style="height: 250px" />
      </div>
      <div class="chart-item">
        <h4 class="chart-title">⭐ 健康度评分历史</h4>
        <EChartComponent :option="healthScoreOption" style="height: 250px" />
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.trend-charts {
  .chart-row {
    display: flex;
    gap: var(--spacing-md);
    margin-bottom: var(--spacing-md);

    .chart-item {
      flex: 1;

      &.full-width {
        flex: 0 0 100%;
      }
    }

    .chart-title {
      font-size: 14px;
      font-weight: 600;
      color: var(--text-primary);
      margin-bottom: var(--spacing-sm);
    }
  }
}
</style>
