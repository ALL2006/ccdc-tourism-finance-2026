<script setup lang="ts">
import { computed } from 'vue'
import { ElCard, ElIcon } from 'element-plus'
import { TrendCharts, Money, Calendar, DataLine } from '@element-plus/icons-vue'

interface Props {
  title: string
  value: string | number
  unit?: string
  icon?: 'trend' | 'money' | 'calendar' | 'data' | 'none'
  trend?: number // 趋势百分比，正数向上，负数向下
  loading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  unit: '',
  icon: 'data',
  loading: false
})

const trendClass = computed(() => {
  if (props.trend === undefined) return ''
  return props.trend > 0 ? 'trend-up' : props.trend < 0 ? 'trend-down' : 'trend-flat'
})

const trendIcon = computed(() => {
  if (props.trend === undefined) return ''
  return props.trend > 0 ? '↑' : props.trend < 0 ? '↓' : '→'
})

const iconMap = {
  trend: TrendCharts,
  money: Money,
  calendar: Calendar,
  data: DataLine,
  none: null
}

const iconComponent = computed(() => iconMap[props.icon])
</script>

<template>
  <el-card class="metric-card" shadow="hover">
    <el-skeleton v-if="loading" :rows="2" animated />
    <template v-else>
      <div class="metric-header">
        <div v-if="iconComponent" class="metric-icon">
          <el-icon :size="24">
            <component :is="iconComponent" />
          </el-icon>
        </div>
        <span class="metric-title">{{ title }}</span>
      </div>
      <div class="metric-body">
        <div class="metric-value">
          {{ value }}
          <span v-if="unit" class="metric-unit">{{ unit }}</span>
        </div>
        <div v-if="trend !== undefined" class="metric-trend" :class="trendClass">
          <span class="trend-icon">{{ trendIcon }}</span>
          <span class="trend-value">{{ Math.abs(trend).toFixed(2) }}%</span>
        </div>
      </div>
    </template>
  </el-card>
</template>

<style scoped lang="scss">
.metric-card {
  height: 100%;

  :deep(.el-card__body) {
    padding: var(--spacing-md);
  }

  .metric-header {
    display: flex;
    align-items: center;
    gap: var(--spacing-sm);
    margin-bottom: var(--spacing-sm);

    .metric-icon {
      display: flex;
      align-items: center;
      justify-content: center;
      width: 36px;
      height: 36px;
      border-radius: var(--border-radius-sm);
      background-color: var(--color-tourism-light);
      color: var(--color-tourism-primary);
    }

    .metric-title {
      font-size: 13px;
      color: var(--text-secondary);
    }
  }

  .metric-body {
    .metric-value {
      font-size: 24px;
      font-weight: 700;
      color: var(--text-primary);

      .metric-unit {
        font-size: 14px;
        font-weight: 400;
        color: var(--text-secondary);
        margin-left: 4px;
      }
    }

    .metric-trend {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      margin-top: var(--spacing-xs);
      font-size: 13px;
      font-weight: 500;

      &.trend-up {
        color: var(--color-health-excellent);
      }

      &.trend-down {
        color: var(--color-health-poor);
      }

      &.trend-flat {
        color: var(--text-secondary);
      }

      .trend-icon {
        font-weight: 700;
      }
    }
  }
}
</style>
