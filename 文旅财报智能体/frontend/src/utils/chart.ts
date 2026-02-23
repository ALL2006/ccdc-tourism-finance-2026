import type { EChartsOption } from 'echarts'

/**
 * ECharts 图表配置工具函数
 */

/**
 * 健康度仪表盘配置
 *
 * 健康等级定义（与后端保持一致）：
 * - 优秀：≥90分 (绿色)
 * - 良好：75-90分 (蓝色)
 * - 中等：60-75分 (青色)
 * - 一般：45-60分 (橙色)
 * - 较差：30-45分 (红色)
 * - 很差：<30分 (深红色)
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
        splitNumber: 10,
        axisLine: {
          lineStyle: {
            width: 20,
            color: [
              [0.30, '#8b0000'],   // 0-30 很差 (深红色)
              [0.45, '#f5222d'],   // 30-45 较差 (红色)
              [0.60, '#faad14'],   // 45-60 一般 (橙色)
              [0.75, '#13c2c2'],   // 60-75 中等 (青色)
              [0.90, '#1890ff'],   // 75-90 良好 (蓝色)
              [1.00, '#52c41a']    // 90-100 优秀 (绿色)
            ]
          }
        },
        pointer: {
          icon: 'path://M12.8,0.7l12,40.1H0.7L12.8,0.7z',
          length: '12%',
          width: 20,
          offsetCenter: [0, '-60%'],
          itemStyle: {
            color: 'inherit'
          }
        },
        axisTick: {
          length: 12,
          lineStyle: {
            color: 'inherit',
            width: 2
          }
        },
        splitLine: {
          length: 20,
          lineStyle: {
            color: 'inherit',
            width: 5
          }
        },
        axisLabel: {
          color: '#464646',
          fontSize: 12,
          distance: -50,
          formatter: function (value: number) {
            // 显示6个等级的关键刻度
            if (value === 0) return '0'
            if (value === 15) return '30'
            if (value === 30) return '45'
            if (value === 45) return '60'
            if (value === 60) return '75'
            if (value === 75) return '90'
            if (value === 90) return '100'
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
          color: 'inherit'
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
 * 根据分数获取颜色
 */
function getScoreColor(score: number): string {
  if (score >= 80) return '#52c41a' // 优秀 - 绿色
  if (score >= 60) return '#1890ff' // 良好 - 蓝色
  if (score >= 40) return '#faad14' // 一般 - 橙色
  return '#ff4d4f' // 较差 - 红色
}

/**
 * 根据分数获取渐变色
 */
function getScoreGradientColor(score: number): { start: string; end: string } {
  if (score >= 80) return { start: '#73d13d', end: '#52c41a' }
  if (score >= 60) return { start: '#69c0ff', end: '#1890ff' }
  if (score >= 40) return { start: '#ffc53d', end: '#faad14' }
  return { start: '#ff7875', end: '#ff4d4f' }
}

/**
 * 多维分析雷达图配置 - 数据仪表盘风格
 */
export function getRadarChartOption(data: Record<string, number>): EChartsOption {
  const maxValue = 100
  const values = Object.values(data)
  const labels = Object.keys(data)

  // 计算综合得分（平均值）
  const avgScore = values.length > 0
    ? values.reduce((a, b) => a + b, 0) / values.length
    : 0

  // 获取主色调
  const mainColor = getScoreColor(avgScore)
  const gradientColor = getScoreGradientColor(avgScore)

  // 行业基准值（用于对比）
  const benchmarkValues = [75, 60, 70, 65, 70] // 盈利能力、成长性、偿债能力、文旅特色、风险控制

  // 为每个数据点生成颜色
  const itemColors = values.map(v => getScoreColor(v))

  return {
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e8e8e8',
      borderWidth: 1,
      padding: [12, 16],
      textStyle: {
        color: '#333',
        fontSize: 13
      },
      formatter: (params: any) => {
        const vals = params.value
        let html = `<div style="font-weight:600;margin-bottom:8px;font-size:14px;">${params.name}</div>`
        labels.forEach((label, idx) => {
          const color = getScoreColor(vals[idx])
          const level = vals[idx] >= 80 ? '优秀' : vals[idx] >= 60 ? '良好' : vals[idx] >= 40 ? '一般' : '待改进'
          html += `<div style="display:flex;justify-content:space-between;align-items:center;margin:4px 0;">
            <span>${label}</span>
            <span style="color:${color};font-weight:600;margin-left:12px;">${vals[idx].toFixed(0)}分 <span style="font-size:11px;color:#999;">(${level})</span></span>
          </div>`
        })
        return html
      }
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
      radius: '60%',
      center: ['50%', '50%'],
      axisName: {
        color: '#595959',
        fontSize: 13,
        fontWeight: 500,
        borderRadius: 4,
        padding: [4, 8]
      },
      splitArea: {
        areaStyle: {
          color: [
            'rgba(255, 255, 255, 0)',
            'rgba(24, 144, 255, 0.02)',
            'rgba(24, 144, 255, 0.04)',
            'rgba(24, 144, 255, 0.06)',
            'rgba(24, 144, 255, 0.08)'
          ]
        }
      },
      axisLine: {
        lineStyle: {
          color: 'rgba(0, 0, 0, 0.08)'
        }
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(0, 0, 0, 0.06)',
          type: 'dashed' as const
        }
      }
    },
    series: [
      {
        type: 'radar',
        name: '行业基准',
        data: [
          {
            value: benchmarkValues,
            name: '行业基准',
            symbol: 'none',
            lineStyle: {
              color: '#d9d9d9',
              width: 1,
              type: 'dashed' as const
            },
            areaStyle: {
              color: 'transparent'
            }
          }
        ],
        z: 1
      },
      {
        type: 'radar',
        name: '企业表现',
        data: [
          {
            value: values,
            name: '企业表现',
            symbol: 'circle',
            symbolSize: 8,
            areaStyle: {
              color: {
                type: 'radial',
                x: 0.5,
                y: 0.5,
                r: 0.5,
                colorStops: [
                  { offset: 0, color: `${mainColor}15` },
                  { offset: 1, color: `${mainColor}40` }
                ]
              }
            },
            lineStyle: {
              color: {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 1,
                y2: 1,
                colorStops: [
                  { offset: 0, color: gradientColor.start },
                  { offset: 1, color: gradientColor.end }
                ]
              },
              width: 3,
              shadowColor: mainColor,
              shadowBlur: 8
            },
            itemStyle: {
              color: (params: any) => {
                return itemColors[params.dataIndex] || mainColor
              },
              borderColor: '#fff',
              borderWidth: 2,
              shadowColor: 'rgba(0, 0, 0, 0.2)',
              shadowBlur: 4
            },
            label: {
              show: true,
              formatter: (params: any) => {
                return params.value.toFixed(0)
              },
              color: '#595959',
              fontSize: 11,
              fontWeight: 600,
              distance: 6
            }
          }
        ],
        z: 2
      },
      // 中心综合得分显示
      {
        type: 'custom',
        renderItem: (params: any, api: any) => {
          const center = [params.coordSys.cx, params.coordSys.cy]
          return {
            type: 'group',
            children: [
              // 背景圆
              {
                type: 'circle',
                shape: {
                  cx: center[0],
                  cy: center[1],
                  r: 35
                },
                style: {
                  fill: '#fff',
                  shadowColor: 'rgba(0, 0, 0, 0.1)',
                  shadowBlur: 10,
                  shadowOffsetY: 2
                }
              },
              // 分数
              {
                type: 'text',
                style: {
                  x: center[0],
                  y: center[1] - 5,
                  text: avgScore.toFixed(0),
                  textAlign: 'center',
                  textVerticalAlign: 'middle',
                  fontSize: 28,
                  fontWeight: 'bold',
                  fill: mainColor
                }
              },
              // 标签
              {
                type: 'text',
                style: {
                  x: center[0],
                  y: center[1] + 18,
                  text: '综合得分',
                  textAlign: 'center',
                  textVerticalAlign: 'middle',
                  fontSize: 10,
                  fill: '#8c8c8c'
                }
              }
            ]
          }
        },
        data: [0],
        z: 10
      }
    ],
    // 图例
    legend: {
      show: true,
      bottom: 0,
      itemWidth: 16,
      itemHeight: 10,
      textStyle: {
        fontSize: 12,
        color: '#8c8c8c'
      },
      data: [
        {
          name: '企业表现',
          icon: 'roundRect',
          itemStyle: {
            color: mainColor
          }
        },
        {
          name: '行业基准',
          icon: 'roundRect',
          itemStyle: {
            color: '#d9d9d9'
          }
        }
      ]
    }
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
