<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  label: string
  value: string | number
  unit?: string
  change?: number
  benchmark?: number
  benchmarkLabel?: string
  invertColors?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  unit: '',
  invertColors: false
})

// 变化率颜色
const changeColor = computed(() => {
  if (props.change === undefined) return '#999'
  if (props.invertColors) {
    return props.change > 0 ? '#ff4d4f' : props.change < 0 ? '#52c41a' : '#999'
  }
  return props.change > 0 ? '#52c41a' : props.change < 0 ? '#ff4d4f' : '#999'
})

// 变化率箭头
const changeArrow = computed(() => {
  if (props.change === undefined) return ''
  if (props.change > 0) return '↑'
  if (props.change < 0) return '↓'
  return ''
})

// 变化率显示
const changeDisplay = computed(() => {
  if (props.change === undefined) return ''
  const absValue = Math.abs(props.change)
  return `${changeArrow.value}${absValue.toFixed(1)}%`
})

// 与基准的差异
const benchmarkDiff = computed(() => {
  if (props.benchmark === undefined) return null
  const val = typeof props.value === 'string' ? parseFloat(props.value) : props.value
  if (isNaN(val)) return null
  return val - props.benchmark
})

// 基准差异颜色
const benchmarkDiffColor = computed(() => {
  const diff = benchmarkDiff.value
  if (diff === null) return '#999'
  if (props.invertColors) {
    return diff > 0 ? '#ff4d4f' : diff < 0 ? '#52c41a' : '#999'
  }
  return diff > 0 ? '#52c41a' : diff < 0 ? '#ff4d4f' : '#999'
})
</script>

<template>
  <div class="metric-card">
    <div class="metric-header">
      <span class="metric-label">{{ label }}</span>
      <span
        v-if="change !== undefined"
        class="metric-change"
        :style="{ color: changeColor, backgroundColor: changeColor + '10' }"
      >
        {{ changeDisplay }}
      </span>
    </div>
    <div class="metric-body">
      <span class="metric-value">{{ value }}</span>
      <span v-if="unit" class="metric-unit">{{ unit }}</span>
    </div>
    <div v-if="benchmark !== undefined" class="metric-footer">
      <span class="benchmark-label">行业基准</span>
      <span class="benchmark-value">{{ benchmark }}{{ unit }}</span>
      <span
        v-if="benchmarkDiff !== null"
        class="benchmark-diff"
        :style="{ color: benchmarkDiffColor }"
      >
        {{ benchmarkDiff > 0 ? '+' : '' }}{{ benchmarkDiff.toFixed(1) }}
      </span>
    </div>
  </div>
</template>

<style scoped lang="scss">
.metric-card {
  background: #fff;
  border: 1px solid #f0f0f0;
  border-radius: 8px;
  padding: 16px;
  transition: all 0.2s ease;

  &:hover {
    border-color: #d9d9d9;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  }

  .metric-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;

    .metric-label {
      font-size: 13px;
      color: #8c8c8c;
    }

    .metric-change {
      font-size: 12px;
      font-weight: 500;
      padding: 2px 6px;
      border-radius: 4px;
      font-family: 'SF Mono', 'Monaco', monospace;
    }
  }

  .metric-body {
    display: flex;
    align-items: baseline;
    gap: 4px;

    .metric-value {
      font-size: 28px;
      font-weight: 600;
      color: #1a1a1a;
      font-family: 'SF Mono', 'Monaco', 'Inconsolata', monospace;
      line-height: 1.2;
    }

    .metric-unit {
      font-size: 14px;
      color: #8c8c8c;
      font-weight: 400;
    }
  }

  .metric-footer {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-top: 8px;
    padding-top: 8px;
    border-top: 1px solid #f5f5f5;
    font-size: 12px;

    .benchmark-label {
      color: #bfbfbf;
    }

    .benchmark-value {
      color: #8c8c8c;
      font-family: 'SF Mono', 'Monaco', monospace;
    }

    .benchmark-diff {
      font-weight: 500;
      margin-left: auto;
      font-family: 'SF Mono', 'Monaco', monospace;
    }
  }
}
</style>
