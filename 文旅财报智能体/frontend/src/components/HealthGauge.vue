<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from 'vue'
import * as echarts from 'echarts'
import type { EChartsOption } from 'echarts'
import { getHealthGaugeOption } from '@/utils/chart'

interface Props {
  score: number
  level: string
  theme?: 'light' | 'dark'
}

const props = withDefaults(defineProps<Props>(), {
  theme: 'light'
})

const chartRef = ref<HTMLDivElement>()
let chartInstance: echarts.ECharts | null = null

const initChart = () => {
  if (!chartRef.value) return

  chartInstance = echarts.init(chartRef.value, props.theme)
  updateChart()
}

const updateChart = () => {
  if (!chartInstance) return

  const option: EChartsOption = getHealthGaugeOption(props.score, props.level)
  chartInstance.setOption(option, true)
}

// 监听数据变化
watch(
  () => [props.score, props.level],
  () => {
    updateChart()
  }
)

// 响应式调整大小
const handleResize = () => {
  chartInstance?.resize()
}

onMounted(() => {
  initChart()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  chartInstance?.dispose()
})
</script>

<template>
  <div ref="chartRef" class="health-gauge" />
</template>

<style scoped lang="scss">
.health-gauge {
  width: 100%;
  height: 100%;
  min-height: 200px;
}
</style>
