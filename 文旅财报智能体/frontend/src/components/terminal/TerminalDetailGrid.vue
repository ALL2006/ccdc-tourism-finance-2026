<script setup lang="ts">
import { computed } from 'vue'

interface MetricItem {
  label: string
  value: string | number
  unit?: string
  benchmark?: number
  trend?: number
}

interface MetricGroup {
  title: string
  metrics: MetricItem[]
}

interface Props {
  groups: MetricGroup[]
}

const props = defineProps<Props>()

// 获取趋势颜色
const getTrendColor = (trend?: number): string => {
  if (trend === undefined) return '#8c8c8c'
  return trend > 0 ? '#52c41a' : trend < 0 ? '#ff4d4f' : '#8c8c8c'
}

// 获取趋势箭头
const getTrendArrow = (trend?: number): string => {
  if (trend === undefined) return ''
  if (trend > 0) return '↑'
  if (trend < 0) return '↓'
  return ''
}
</script>

<template>
  <div class="detail-grid">
    <div
      v-for="(group, groupIndex) in groups"
      :key="groupIndex"
      class="metric-group"
    >
      <div class="group-header">{{ group.title }}</div>
      <div class="group-content">
        <div
          v-for="(metric, metricIndex) in group.metrics"
          :key="metricIndex"
          class="metric-row"
        >
          <span class="metric-label">{{ metric.label }}</span>
          <div class="metric-value-wrap">
            <span class="metric-value">{{ metric.value }}</span>
            <span v-if="metric.unit" class="metric-unit">{{ metric.unit }}</span>
            <span
              v-if="metric.trend !== undefined"
              class="metric-trend"
              :style="{ color: getTrendColor(metric.trend) }"
            >
              {{ getTrendArrow(metric.trend) }}{{ Math.abs(metric.trend).toFixed(1) }}%
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.detail-grid {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
  overflow-y: auto;

  .metric-group {
    background: #fff;
    border: 1px solid #f0f0f0;
    border-radius: 8px;
    overflow: hidden;

    .group-header {
      font-size: 13px;
      font-weight: 600;
      color: #1890ff;
      padding: 12px 16px;
      background: #fafafa;
      border-bottom: 1px solid #f0f0f0;
    }

    .group-content {
      padding: 8px 16px;

      .metric-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px 0;
        border-bottom: 1px solid #f5f5f5;

        &:last-child {
          border-bottom: none;
        }

        .metric-label {
          font-size: 13px;
          color: #666;
        }

        .metric-value-wrap {
          display: flex;
          align-items: center;
          gap: 6px;

          .metric-value {
            font-size: 15px;
            font-weight: 600;
            color: #1a1a1a;
            font-family: 'SF Mono', 'Monaco', monospace;
          }

          .metric-unit {
            font-size: 12px;
            color: #8c8c8c;
          }

          .metric-trend {
            font-size: 12px;
            font-weight: 500;
            padding: 2px 6px;
            border-radius: 4px;
            background: currentColor;
            background-clip: padding-box;
            position: relative;

            &::before {
              content: '';
              position: absolute;
              inset: 0;
              background: currentColor;
              opacity: 0.1;
              border-radius: 4px;
            }
          }
        }
      }
    }
  }
}
</style>
