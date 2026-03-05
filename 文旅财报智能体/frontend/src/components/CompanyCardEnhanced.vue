<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElTag } from 'element-plus'
import { ArrowRight } from '@element-plus/icons-vue'
import type { CompanyInfo } from '@/api/types'
import { getCompanyDetail, getListingYear } from '@/data/company-details'

interface Props {
  company: CompanyInfo
  healthScore?: number
  healthLevel?: string
  revenue?: number
  revenueGrowth?: number
  netProfit?: number
  roe?: number
  index?: number
  loading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  loading: false,
  index: 0
})

const router = useRouter()

// 获取公司详细信息
const companyDetail = computed(() => getCompanyDetail(props.company.stock_code))
const listingYear = computed(() => getListingYear(props.company.stock_code))

// 健康度等级
const healthGrade = computed(() => {
  const score = props.healthScore || 0
  if (score >= 80) return 'excellent'
  if (score >= 60) return 'good'
  if (score >= 40) return 'fair'
  return 'poor'
})

// 健康度渐变色
const healthGradient = computed(() => {
  const gradients = {
    excellent: 'linear-gradient(135deg, #10b981 0%, #34d399 100%)',
    good: 'linear-gradient(135deg, #3b82f6 0%, #60a5fa 100%)',
    fair: 'linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%)',
    poor: 'linear-gradient(135deg, #ef4444 0%, #f87171 100%)'
  }
  return gradients[healthGrade.value]
})

// 健康度颜色
const healthColor = computed(() => {
  const colors = {
    excellent: '#10b981',
    good: '#3b82f6',
    fair: '#f59e0b',
    poor: '#ef4444'
  }
  return colors[healthGrade.value]
})

// 卡片动画延迟
const animationDelay = computed(() => `${props.index * 0.08}s`)

// 格式化营收
const formatRevenue = (value: number) => {
  return (value / 100000000).toFixed(1)
}

// 点击跳转
const handleClick = () => {
  router.push({
    path: '/analysis',
    query: { code: props.company.stock_code }
  })
}
</script>

<template>
  <div
    class="company-card"
    :class="[`health-${healthGrade}`, { 'is-loading': loading }]"
    :style="{ animationDelay }"
    @click="handleClick"
  >
    <!-- 光泽扫过效果层 -->
    <div class="shine-effect"></div>

    <!-- 渐变头部 -->
    <div class="card-header" :style="{ background: healthGradient }">
      <div class="header-content">
        <div class="company-info">
          <h3 class="company-name">{{ company.company_name }}</h3>
          <span class="stock-code">{{ company.stock_code.toUpperCase() }}</span>
        </div>
        <div class="health-badge" v-if="healthScore !== undefined">
          <div class="health-ring">
            <svg viewBox="0 0 36 36" class="ring-svg">
              <path
                class="ring-bg"
                d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
              />
              <path
                class="ring-fill"
                :style="{ stroke: healthColor }"
                :stroke-dasharray="`${healthScore}, 100`"
                d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
              />
            </svg>
            <span class="ring-score">{{ healthScore.toFixed(0) }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 财务指标区 -->
    <div class="card-metrics">
      <div class="metric-item">
        <span class="metric-label">营收</span>
        <span class="metric-value" v-if="revenue">{{ formatRevenue(revenue) }}亿</span>
        <span class="metric-value empty" v-else>--</span>
      </div>
      <div class="metric-item">
        <span class="metric-label">增长</span>
        <span
          class="metric-value"
          :class="{ positive: revenueGrowth && revenueGrowth > 0, negative: revenueGrowth && revenueGrowth < 0 }"
          v-if="revenueGrowth !== undefined"
        >
          {{ revenueGrowth > 0 ? '+' : '' }}{{ revenueGrowth.toFixed(1) }}%
        </span>
        <span class="metric-value empty" v-else>--</span>
      </div>
      <div class="metric-item">
        <span class="metric-label">净利</span>
        <span class="metric-value" v-if="netProfit">{{ formatRevenue(netProfit) }}亿</span>
        <span class="metric-value empty" v-else>--</span>
      </div>
      <div class="metric-item">
        <span class="metric-label">ROE</span>
        <span class="metric-value" v-if="roe !== undefined">{{ roe.toFixed(1) }}%</span>
        <span class="metric-value empty" v-else>--</span>
      </div>
    </div>

    <!-- 底部信息 -->
    <div class="card-footer">
      <div class="footer-left">
        <span class="listing-year" v-if="listingYear">{{ listingYear }}年上市</span>
        <div class="feature-tags" v-if="companyDetail?.cultural_features?.length">
          <ElTag
            v-for="(feature, idx) in companyDetail.cultural_features.slice(0, 2)"
            :key="idx"
            size="small"
            type="info"
            effect="plain"
          >
            {{ feature }}
          </ElTag>
        </div>
      </div>
      <div class="view-detail">
        <span>详情</span>
        <el-icon><ArrowRight /></el-icon>
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.company-card {
  position: relative;
  background: #ffffff;
  border-radius: 16px;
  overflow: hidden;
  cursor: pointer;
  height: 100%;
  animation: cardFadeIn 0.5s ease-out backwards;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);

  &:hover {
    transform: translateY(-12px) rotateX(5deg);
    box-shadow:
      0 20px 40px rgba(0, 0, 0, 0.15),
      0 0 60px rgba(59, 130, 246, 0.1);

    .shine-effect {
      left: 100%;
    }

    .view-detail {
      color: var(--el-color-primary);
      transform: translateX(4px);
    }
  }

  &.is-loading {
    cursor: default;
    &:hover {
      transform: none;
    }
  }

  // 光泽扫过效果
  .shine-effect {
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(
      90deg,
      transparent 0%,
      rgba(255, 255, 255, 0.3) 50%,
      transparent 100%
    );
    transition: left 0.6s ease;
    z-index: 10;
    pointer-events: none;
  }

  // 渐变头部
  .card-header {
    padding: 20px;
    position: relative;

    .header-content {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .company-info {
      .company-name {
        font-size: 18px;
        font-weight: 700;
        color: #ffffff;
        margin: 0 0 4px 0;
        line-height: 1.3;
      }

      .stock-code {
        font-size: 13px;
        color: rgba(255, 255, 255, 0.8);
        font-family: 'Courier New', monospace;
        font-weight: 500;
      }
    }

    .health-badge {
      .health-ring {
        position: relative;
        width: 48px;
        height: 48px;

        .ring-svg {
          width: 100%;
          height: 100%;
          transform: rotate(-90deg);

          .ring-bg {
            fill: none;
            stroke: rgba(255, 255, 255, 0.2);
            stroke-width: 3;
          }

          .ring-fill {
            fill: none;
            stroke-width: 3;
            stroke-linecap: round;
            transition: stroke-dasharray 0.5s ease;
          }
        }

        .ring-score {
          position: absolute;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          font-size: 14px;
          font-weight: 700;
          color: #ffffff;
        }
      }
    }
  }

  // 财务指标
  .card-metrics {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    padding: 16px;
    border-bottom: 1px solid #f0f0f0;

    .metric-item {
      text-align: center;

      .metric-label {
        display: block;
        font-size: 12px;
        color: var(--text-secondary);
        margin-bottom: 4px;
      }

      .metric-value {
        font-size: 15px;
        font-weight: 600;
        color: var(--text-primary);

        &.positive {
          color: #10b981;
        }

        &.negative {
          color: #ef4444;
        }

        &.empty {
          color: #c0c4cc;
        }
      }
    }
  }

  // 底部
  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 16px;

    .footer-left {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;

      .listing-year {
        font-size: 12px;
        color: var(--text-secondary);
      }

      .feature-tags {
        display: flex;
        gap: 4px;

        :deep(.el-tag) {
          font-size: 11px;
          padding: 2px 6px;
          height: auto;
        }
      }
    }

    .view-detail {
      display: flex;
      align-items: center;
      gap: 4px;
      font-size: 13px;
      color: var(--text-secondary);
      transition: all 0.3s ease;
    }
  }
}

// 入场动画
@keyframes cardFadeIn {
  from {
    opacity: 0;
    transform: translateY(25px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

// 响应式
@media (max-width: 768px) {
  .company-card {
    .card-header {
      padding: 16px;

      .company-info {
        .company-name {
          font-size: 16px;
        }
      }

      .health-badge {
        .health-ring {
          width: 40px;
          height: 40px;

          .ring-score {
            font-size: 12px;
          }
        }
      }
    }

    .card-metrics {
      padding: 12px;

      .metric-item {
        .metric-value {
          font-size: 14px;
        }
      }
    }
  }
}
</style>
