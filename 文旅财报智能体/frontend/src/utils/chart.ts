import type { EChartsOption } from 'echarts'

/**
 * ECharts 图表配置工具函数
 */

/**
 * 健康度仪表盘配置
 */
export function getHealthGaugeOption(score: number, level: string): EChartsOption {
  return {
    series: [
      {
        type: 'gauge',
        startAngle: 180,
        endAngle: 0,
        min: 0,
        max: 100,
        radius: '80%',
        center: ['50%', '60%'],
        splitNumber: 5,
        axisLine: {
          lineStyle: {
            width: 20,
            color: [
              [0.4, '#f5222d'],    // 0-40 红色
              [0.6, '#faad14'],    // 40-60 橙色
              [0.8, '#1890ff'],    // 60-80 蓝色
              [1, '#52c41a']       // 80-100 绿色
            ]
          }
        },
        pointer: {
          icon: 'path://M12.8,0.7l12,40.1H0.7L12.8,0.7z',
          length: '12%',
          width: 20,
          offsetCenter: [0, '-60%'],
          itemStyle: {
            color: 'auto'
          }
        },
        axisTick: {
          length: 12,
          lineStyle: {
            color: 'auto',
            width: 2
          }
        },
        splitLine: {
          length: 20,
          lineStyle: {
            color: 'auto',
            width: 5
          }
        },
        axisLabel: {
          color: '#464646',
          fontSize: 14,
          distance: -60,
          formatter: function (value: number) {
            if (value === 0) return '0'
            if (value === 20) return '40'
            if (value === 40) return '60'
            if (value === 60) return '80'
            if (value === 80) return '100'
            return ''
          }
        },
        title: {
          offsetCenter: [0, '-20%'],
          fontSize: 24,
          fontWeight: 'bold',
          color: '#303133'
        },
        detail: {
          fontSize: 48,
          offsetCenter: [0, '0%'],
          valueAnimation: true,
          formatter: function (value: number) {
            return Math.round(value).toString()
          },
          color: 'auto'
        },
        data: [
          {
            value: score,
            name: level
          }
        ]
      }
    ]
  }
}

/**
 * 多维分析雷达图配置
 */
export function getRadarChartOption(data: Record<string, number>): EChartsOption {
  const maxValue = 100

  return {
    tooltip: {
      trigger: 'item'
    },
    radar: {
      indicator: [
        { name: '盈利能力', max: maxValue },
        { name: '成长性', max: maxValue },
        { name: '偿债能力', max: maxValue },
        { name: '文旅特色', max: maxValue },
        { name: '风险控制', max: maxValue }
      ],
      shape: 'polygon',
      radius: '65%',
      axisName: {
        color: '#303133',
        fontSize: 14
      },
      splitArea: {
        areaStyle: {
          color: ['rgba(24, 144, 255, 0.05)', 'rgba(24, 144, 255, 0.1)']
        }
      },
      axisLine: {
        lineStyle: {
          color: 'rgba(24, 144, 255, 0.3)'
        }
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(24, 144, 255, 0.3)'
        }
      }
    },
    series: [
      {
        type: 'radar',
        data: [
          {
            value: Object.values(data),
            name: '分析指标',
            areaStyle: {
              color: 'rgba(24, 144, 255, 0.3)'
            },
            lineStyle: {
              color: '#1890ff',
              width: 2
            },
            itemStyle: {
              color: '#1890ff'
            }
          }
        ]
      }
    ]
  }
}

/**
 * 公司对比柱状图配置
 */
export function getComparisonBarOption(data: { name: string; value: number }[], title: string): EChartsOption {
  return {
    title: {
      text: title,
      left: 'center',
      textStyle: {
        fontSize: 16,
        color: '#303133'
      }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: data.map(d => d.name),
      axisLabel: {
        interval: 0,
        rotate: 30,
        color: '#606266'
      },
      axisLine: {
        lineStyle: {
          color: '#dcdfe6'
        }
      }
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        color: '#606266'
      },
      splitLine: {
        lineStyle: {
          color: '#ebeef5'
        }
      }
    },
    series: [
      {
        type: 'bar',
        data: data.map(d => ({
          value: d.value,
          itemStyle: {
            color: d.value >= 80 ? '#52c41a' : d.value >= 60 ? '#1890ff' : d.value >= 40 ? '#faad14' : '#f5222d'
          }
        })),
        barWidth: '50%',
        label: {
          show: true,
          position: 'top',
          color: '#606266'
        }
      }
    ]
  }
}

/**
 * 趋势图配置（折线图）
 */
export function getTrendLineOption(
  categories: string[],
  seriesData: Array<{ name: string; data: number[] }>
): EChartsOption {
  return {
    title: {
      text: '历史趋势',
      left: 'center',
      textStyle: {
        fontSize: 16,
        color: '#303133'
      }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      }
    },
    legend: {
      data: seriesData.map(s => s.name),
      bottom: 10
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: categories,
      boundaryGap: false
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        formatter: '{value}'
      }
    },
    series: seriesData.map((s, index) => ({
      name: s.name,
      type: 'line',
      data: s.data,
      smooth: true,
      itemStyle: {
        color: index === 0 ? '#1890ff' : '#52c41a'
      },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: index === 0 ? 'rgba(24, 144, 255, 0.3)' : 'rgba(82, 196, 26, 0.3)' },
            { offset: 1, color: index === 0 ? 'rgba(24, 144, 255, 0.05)' : 'rgba(82, 196, 26, 0.05)' }
          ]
        }
      }
    }))
  }
}

/**
 * 风险分布饼图配置
 */
export function getRiskPieOption(data: Array<{ name: string; value: number }>): EChartsOption {
  return {
    title: {
      text: '风险分布',
      left: 'center',
      textStyle: {
        fontSize: 16,
        color: '#303133'
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      left: 'left',
      top: 'middle'
    },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['60%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: true,
          formatter: '{b}\n{d}%'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold'
          }
        },
        data: data
      }
    ]
  }
}

/**
 * 恢复率进度条配置（使用仪表盘）
 */
export function getRecoveryGaugeOption(rate: number, label: string): EChartsOption {
  return {
    series: [
      {
        type: 'gauge',
        startAngle: 90,
        endAngle: -270,
        pointer: {
          show: false
        },
        progress: {
          show: true,
          overlap: false,
          roundCap: true,
          clip: false,
          itemStyle: {
            color: {
              type: 'linear',
              x: 0,
              y: 0,
              x2: 1,
              y2: 0,
              colorStops: [
                { offset: 0, color: '#f5222d' },
                { offset: 0.5, color: '#faad14' },
                { offset: 1, color: '#52c41a' }
              ]
            }
          }
        },
        axisLine: {
          lineStyle: {
            width: 20
          }
        },
        splitLine: {
          show: false
        },
        axisTick: {
          show: false
        },
        axisLabel: {
          show: false
        },
        data: [
          {
            value: rate,
            name: label,
            title: {
              offsetCenter: ['0%', '20%'],
              fontSize: 20
            },
            detail: {
              valueAnimation: true,
              offsetCenter: ['0%', '-20%'],
              fontSize: 36,
              formatter: '{value}%'
            }
          }
        ]
      }
    ]
  }
}
