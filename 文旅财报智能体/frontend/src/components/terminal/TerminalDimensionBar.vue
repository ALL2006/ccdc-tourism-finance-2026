<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  name: string
  score: number
  benchmark: number
  showLabel?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  showLabel: true
})

// 获取评级
const rating = computed(() => {
  const score = props.score
  if (score >= 90) return 'A+'
  if (score >= 80) return 'A'
  if (score >= 70) return 'B+'
  if (score >= 60) return 'B'
  if (score >= 50) return 'C+'
  if (score >= 40) return 'C'
  return 'D'
})

// 评分颜色
const scoreColor = computed(() => {
  const score = props.score
  if (score >= 80) return '#52c41a'
  if (score >= 60) return '#1890ff'
  if (score >= 40) return '#faad14'
  return '#ff4d4f'
})

// 与基准的差异
const diff = computed(() => {
  return props.score - props.benchmark
})

// 差异颜色
const diffColor = computed(() => {
  const d = diff.value
  if (d > 0) return '#52c41a'
  if (d < 0) return '#ff4d4f'
  return '#8c8c8c'
})

// 差异显示
const diffDisplay = computed(() => {
  const d = diff.value
  if (d > 0) return `+${d.toFixed(0)}`
  return d.toFixed(0)
})

// 进度条宽度
const progressWidth = computed(() => {
  return Math.min(100, Math.max(0, props.score))
})

// 基准线位置
const benchmarkPosition = computed(() => {
  return Math.min(100, Math.max(0, props.benchmark))
})
</script>

<template>
  <div class="dimension-item">
    <div class="dimension-header">
      <span class="dimension-name">{{ name }}</span>
      <div class="dimension-values">
        <span class="dimension-score" :style="{ color: scoreColor }">
          {{ score.toFixed(0) }}
        </span>
        <span class="dimension-rating" :style="{ backgroundColor: scoreColor }">
          {{ rating }}
        </span>
        <span class="dimension-diff" :style="{ color: diffColor }">
          {{ diffDisplay }}
        </span>
      </div>
    </div>
    <div class="dimension-bar">
      <div class="bar-bg">
        <div
          class="bar-fill"
          :style="{
            width: `${progressWidth}%`,
            backgroundColor: scoreColor
          }"
        />
        <div
          class="bar-benchmark"
          :style="{ left: `${benchmarkPosition}%` }"
        />
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.dimension-item {
  padding: 10px 0;
  border-bottom: 1px solid #f5f5f5;

  &:last-child {
    border-bottom: none;
  }

  .dimension-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;

    .dimension-name {
      font-size: 14px;
      color: #333;
      font-weight: 500;
    }

    .dimension-values {
      display: flex;
      align-items: center;
      gap: 8px;

      .dimension-score {
        font-size: 20px;
        font-weight: 600;
        font-family: 'SF Mono', 'Monaco', monospace;
      }

      .dimension-rating {
        font-size: 12px;
        font-weight: 600;
        color: #fff;
        padding: 2px 8px;
        border-radius: 4px;
        font-family: 'SF Mono', 'Monaco', monospace;
      }

      .dimension-diff {
        font-size: 13px;
        font-weight: 500;
        font-family: 'SF Mono', 'Monaco', monospace;
        min-width: 32px;
        text-align: right;
      }
    }
  }

  .dimension-bar {
    .bar-bg {
      position: relative;
      height: 6px;
      background: #f0f0f0;
      border-radius: 3px;
      overflow: visible;

      .bar-fill {
        height: 100%;
        border-radius: 3px;
        transition: width 0.3s ease;
      }

      .bar-benchmark {
        position: absolute;
        top: -3px;
        bottom: -3px;
        width: 2px;
        background: #bfbfbf;
        transform: translateX(-50%);

        &::before {
          content: '';
          position: absolute;
          top: -5px;
          left: 50%;
          transform: translateX(-50%);
          border-left: 4px solid transparent;
          border-right: 4px solid transparent;
          border-top: 5px solid #bfbfbf;
        }
      }
    }
  }
}
</style>
