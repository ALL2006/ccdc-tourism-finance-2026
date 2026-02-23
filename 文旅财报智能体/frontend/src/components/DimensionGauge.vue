<script setup lang="ts">
import { computed } from 'vue'

interface DimensionData {
  name: string
  score: number
  benchmark: number
  description?: string
}

interface Props {
  data: DimensionData
  showBenchmark?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  showBenchmark: true
})

// 获取评级
const getRating = computed(() => {
  const score = props.data.score
  if (score >= 90) return { level: 'A+', color: '#52c41a' }
  if (score >= 80) return { level: 'A', color: '#73d13d' }
  if (score >= 70) return { level: 'B+', color: '#1890ff' }
  if (score >= 60) return { level: 'B', color: '#69c0ff' }
  if (score >= 50) return { level: 'C+', color: '#faad14' }
  if (score >= 40) return { level: 'C', color: '#ffc53d' }
  return { level: 'D', color: '#ff4d4f' }
})

// 获取得分颜色
const scoreColor = computed(() => {
  const score = props.data.score
  if (score >= 80) return '#52c41a'
  if (score >= 60) return '#1890ff'
  if (score >= 40) return '#faad14'
  return '#ff4d4f'
})

// 计算差距
const gap = computed(() => {
  return props.data.score - props.data.benchmark
})

// 差距显示文本
const gapText = computed(() => {
  const value = gap.value
  if (value > 0) return `+${value.toFixed(1)}`
  return value.toFixed(1)
})

// 差距颜色
const gapColor = computed(() => {
  if (gap.value > 0) return '#52c41a'
  if (gap.value < 0) return '#ff4d4f'
  return '#8c8c8c'
})

// 环形进度
const progress = computed(() => {
  return Math.min(100, Math.max(0, props.data.score))
})

// 基准线位置
const benchmarkPosition = computed(() => {
  return Math.min(100, Math.max(0, props.data.benchmark))
})

// 评价语
const evaluation = computed(() => {
  const score = props.data.score
  const diff = gap.value
  const name = props.data.name

  if (diff >= 15) return `${name}显著优于行业水平`
  if (diff >= 5) return `${name}表现良好，高于行业平均`
  if (diff >= -5) return `${name}处于行业平均水平`
  if (diff >= -15) return `${name}略低于行业基准`
  return `${name}明显低于行业水平，需重点关注`
})

// 评价颜色
const evaluationColor = computed(() => {
  if (gap.value >= 5) return '#52c41a'
  if (gap.value >= -5) return '#1890ff'
  if (gap.value >= -15) return '#faad14'
  return '#ff4d4f'
})
</script>

<template>
  <div class="dimension-gauge">
    <!-- 仪表盘主体 -->
    <div class="gauge-container">
      <!-- 环形进度 -->
      <svg class="gauge-svg" viewBox="0 0 120 120">
        <!-- 背景环 -->
        <circle
          cx="60"
          cy="60"
          r="50"
          fill="none"
          stroke="#f0f0f0"
          stroke-width="10"
        />
        <!-- 进度环 -->
        <circle
          cx="60"
          cy="60"
          r="50"
          fill="none"
          :stroke="scoreColor"
          stroke-width="10"
          stroke-linecap="round"
          :stroke-dasharray="`${progress * 3.14} 314`"
          transform="rotate(-90 60 60)"
          class="progress-ring"
        />
        <!-- 基准线 -->
        <line
          v-if="showBenchmark"
          :x1="60 + 45 * Math.cos((benchmarkPosition * 3.6 - 90) * Math.PI / 180)"
          :y1="60 + 45 * Math.sin((benchmarkPosition * 3.6 - 90) * Math.PI / 180)"
          :x2="60 + 55 * Math.cos((benchmarkPosition * 3.6 - 90) * Math.PI / 180)"
          :y2="60 + 55 * Math.sin((benchmarkPosition * 3.6 - 90) * Math.PI / 180)"
          stroke="#8c8c8c"
          stroke-width="2"
          stroke-dasharray="3,2"
        />
        <!-- 中心内容 -->
        <text x="60" y="52" text-anchor="middle" class="score-text" :fill="scoreColor">
          {{ data.score.toFixed(0) }}
        </text>
        <text x="60" y="70" text-anchor="middle" class="unit-text" fill="#8c8c8c">
          分
        </text>
      </svg>

      <!-- 评级徽章 -->
      <div class="rating-badge" :style="{ backgroundColor: getRating.color }">
        {{ getRating.level }}
      </div>
    </div>

    <!-- 维度名称 -->
    <div class="dimension-name">{{ data.name }}</div>

    <!-- 基准对比 -->
    <div class="benchmark-info" v-if="showBenchmark">
      <span class="benchmark-label">行业基准</span>
      <span class="benchmark-value">{{ data.benchmark }}分</span>
      <span class="gap-value" :style="{ color: gapColor }">
        {{ gapText }}
      </span>
    </div>

    <!-- 评价 -->
    <div class="evaluation" :style="{ color: evaluationColor }">
      {{ evaluation }}
    </div>
  </div>
</template>

<style scoped lang="scss">
.dimension-gauge {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16px;
  background: #fff;
  border-radius: 12px;
  border: 1px solid #f0f0f0;
  transition: all 0.3s ease;

  &:hover {
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
    transform: translateY(-2px);
  }

  .gauge-container {
    position: relative;
    width: 120px;
    height: 120px;

    .gauge-svg {
      width: 100%;
      height: 100%;

      .progress-ring {
        transition: stroke-dasharray 0.8s ease-out;
      }

      .score-text {
        font-size: 28px;
        font-weight: 700;
        font-family: 'DIN Alternate', 'Helvetica Neue', sans-serif;
      }

      .unit-text {
        font-size: 12px;
        font-weight: 400;
      }
    }

    .rating-badge {
      position: absolute;
      bottom: 0;
      right: 5px;
      width: 28px;
      height: 28px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 12px;
      font-weight: 700;
      color: #fff;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
    }
  }

  .dimension-name {
    margin-top: 12px;
    font-size: 15px;
    font-weight: 600;
    color: #262626;
  }

  .benchmark-info {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-top: 8px;
    font-size: 12px;

    .benchmark-label {
      color: #8c8c8c;
    }

    .benchmark-value {
      color: #595959;
      font-weight: 500;
    }

    .gap-value {
      font-weight: 600;
      padding: 1px 6px;
      border-radius: 4px;
      background: rgba(0, 0, 0, 0.04);
    }
  }

  .evaluation {
    margin-top: 8px;
    font-size: 12px;
    text-align: center;
    line-height: 1.4;
    max-width: 140px;
  }
}
</style>
