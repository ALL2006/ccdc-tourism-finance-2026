<template>
  <div class="esg-radar-chart" :style="{ width: '100%', height: '400px' }">
    <div v-if="loading" v-loading="loading" :style="{ width: '100%', height: '100%' }">
      <el-skeleton :rows="1" animated />
    </div>
    <div v-else ref="chartRef" :style="{ width: '100%', height: '100%' }"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import type { EChartsOption } from 'echarts'

// ESG雷达图组件Props
interface Props {
  environmentalScore?: number
  socialScore?: number
  governanceScore?: number
  loading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  environmentalScore: 0,
  socialScore: 0,
  governanceScore: 0,
  loading: false
})

const chartRef = ref<HTMLElement>()
let chartInstance: echarts.ECharts | null = null

// 计算ESG总分
const esgScore = computed(() => {
  return (props.environmentalScore || 0) + (props.socialScore || 0) + (props.governanceScore || 0)
})

// 图表配置
const getChartOption = (): EChartsOption => {
  return {
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        if (params && params.data) {
          return `${params.name}: ${params.value}分`
        }
        return ''
      }
    },
    radar: {
      indicator: [
        { name: '环境(E)', max: 35 },
        { name: '社会(S)', max: 35 },
        { name: '治理(G)', max: 30 }
      ],
      center: ['50%', '55%'],
      radius: '65%',
      splitNumber: 4,
      name: {
        textStyle: {
          color: '#606266',
          fontSize: 14
        }
      },
      splitArea: {
        areaStyle: {
          color: ['rgba(102, 126, 234, 0.05)', 'rgba(102, 126, 234, 0.1)']
        }
      },
      axisLine: {
        lineStyle: {
          color: 'rgba(102, 126, 234, 0.2)'
        }
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(102, 126, 234, 0.2)'
        }
      }
    },
    series: [
      {
        name: 'ESG评分',
        type: 'radar',
        data: [
          {
            value: [
              props.environmentalScore || 0,
              props.socialScore || 0,
              props.governanceScore || 0
            ],
            name: 'ESG得分',
            areaStyle: {
              color: 'rgba(102, 126, 234, 0.3)'
            },
            lineStyle: {
              color: '#667eea',
              width: 2
            },
            itemStyle: {
              color: '#667eea'
            }
          }
        ]
      }
    ]
  }
}

// 初始化图表
const initChart = () => {
  if (!chartRef.value) return

  chartInstance = echarts.init(chartRef.value)
  chartInstance.setOption(getChartOption())
}

// 更新图表
const updateChart = () => {
  if (chartInstance) {
    chartInstance.setOption(getChartOption())
  }
}

// 监听数据变化
watch(
  () => [props.environmentalScore, props.socialScore, props.governanceScore],
  () => {
    updateChart()
  },
  { deep: true }
)

// 监听loading状态
watch(
  () => props.loading,
  (newLoading) => {
    if (!newLoading && chartRef.value) {
      // 当loading结束时，初始化图表
      setTimeout(() => {
        initChart()
      }, 100)
    }
  }
)

onMounted(() => {
  if (!props.loading) {
    initChart()
  }

  // 响应式处理
  window.addEventListener('resize', () => {
    chartInstance?.resize()
  })
})

onUnmounted(() => {
  window.removeEventListener('resize', () => {
    chartInstance?.resize()
  })
  chartInstance?.dispose()
})
</script>

<style scoped lang="scss">
.esg-radar-chart {
  width: 100%;
  height: 100%;
}
</style>
