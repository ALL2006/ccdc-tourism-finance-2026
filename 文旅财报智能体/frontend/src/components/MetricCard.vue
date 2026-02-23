<script setup lang="ts">
import { computed } from 'vue'
import { ElCard, ElIcon } from 'element-plus'
import { TrendCharts, Money, Calendar, DataLine } from '@element-plus/icons-vue'

interface Props {
  title: string
  value: string | number
  unit?: string
  suffix?: string
  precision?: number
  icon?: 'trend' | 'money' | 'calendar' | 'data' | 'none'
  trend?: number // 趋势百分比，正数向上，负数向下
  loading?: boolean
  highlight?: boolean // 是否高亮显示
}

const props = withDefaults(defineProps<Props>(), {
  unit: '',
  suffix: '',
  precision: 0,
  icon: 'data',
  loading: false,
  highlight: false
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

// 格式化显示值（不包含单位）
const displayValue = computed(() => {
  if (props.value === null || props.value === undefined) return '-'

  // 如果是字符串且包含%，提取数字部分
  if (typeof props.value === 'string') {
    if (props.value.includes('%')) {
      return props.value.replace('%', '')
    }
    if (props.value.includes('亿') || props.value.includes('万')) {
      // 提取数字部分
      return props.value.replace(/[亿万]/g, '')
    }
    // 尝试解析为数字
    const numValue = parseFloat(props.value)
    if (isNaN(numValue)) return props.value
    return formatNumber(numValue)
  }

  // 数字类型
  return formatNumber(props.value)
})

// 格式化数字
const formatNumber = (numValue: number): string => {
  // 处理大数字，转换为亿或万（但单位单独显示）
  if (Math.abs(numValue) >= 100000000) {
    return (numValue / 100000000).toFixed(2)
  } else if (Math.abs(numValue) >= 10000) {
    return (numValue / 10000).toFixed(2)
  } else if (props.precision > 0) {
    return numValue.toFixed(props.precision)
  }

  return numValue.toLocaleString()
}

// 获取单位（优先使用传入的unit/suffix，否则根据数值大小或字符串内容自动判断）
const displayUnit = computed(() => {
  if (props.suffix) return props.suffix
  if (props.unit) return props.unit

  // 如果字符串值包含单位，提取它
  if (typeof props.value === 'string') {
    if (props.value.includes('%')) return '%'
    if (props.value.includes('亿元')) return '亿元'
    if (props.value.includes('亿')) return '亿'
    if (props.value.includes('万元')) return '万元'
    if (props.value.includes('万')) return '万'
  }

  // 自动判断单位（数字类型）
  const numValue = typeof props.value === 'string' ? parseFloat(props.value) : props.value
  if (isNaN(numValue)) return ''

  if (Math.abs(numValue) >= 100000000) return '亿元'
  if (Math.abs(numValue) >= 10000) return '万元'

  return ''
})
</script>

<template>
  <el-card class="metric-card" :class="{ 'metric-card-highlight': highlight }" shadow="hover">
    <el-skeleton v-if="loading" :rows="2" animated />
    <template v-else>
      <div class="metric-header">
        <div v-if="iconComponent" class="metric-icon">
          <el-icon :size="20">
            <component :is="iconComponent" />
          </el-icon>
        </div>
        <span class="metric-title">{{ title }}</span>
      </div>
      <div class="metric-body">
        <div class="metric-value-wrapper">
          <span class="metric-value">{{ displayValue }}</span>
          <span v-if="displayUnit" class="metric-unit">{{ displayUnit }}</span>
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
  transition: all 0.3s ease;
  border: 1px solid var(--border-lighter);

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.08);
  }

  :deep(.el-card__body) {
    padding: 16px;
  }

  .metric-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 12px;

    .metric-icon {
      display: flex;
      align-items: center;
      justify-content: center;
      width: 36px;
      height: 36px;
      border-radius: 10px;
      background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%);
      color: #1890ff;
    }

    .metric-title {
      font-size: 13px;
      font-weight: 500;
      color: #8c8c8c;
    }
  }

  .metric-body {
    .metric-value-wrapper {
      display: flex;
      align-items: baseline;
      gap: 4px;
    }

    .metric-value {
      font-size: 32px;
      font-weight: 700;
      color: #262626;
      line-height: 1.2;
      letter-spacing: -0.5px;
    }

    .metric-unit {
      font-size: 16px;
      font-weight: 500;
      color: #595959;
      margin-left: 2px;
    }

    .metric-trend {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      margin-top: 8px;
      padding: 2px 8px;
      border-radius: 4px;
      font-size: 13px;
      font-weight: 500;

      &.trend-up {
        color: #52c41a;
        background-color: rgba(82, 196, 26, 0.1);
      }

      &.trend-down {
        color: #ff4d4f;
        background-color: rgba(255, 77, 79, 0.1);
      }

      &.trend-flat {
        color: #8c8c8c;
        background-color: rgba(140, 140, 140, 0.1);
      }

      .trend-icon {
        font-weight: 700;
      }
    }
  }

  // 高亮样式
  &.metric-card-highlight {
    border-color: #1890ff;
    background: linear-gradient(135deg, #ffffff 0%, #f0f7ff 100%);

    .metric-value {
      color: #1890ff;
    }
  }
}
</style>
