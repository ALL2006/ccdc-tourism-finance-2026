<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElCard, ElTag, ElProgress } from 'element-plus'
import type { CompanyInfo } from '@/api/types'
import { getCompanyDetail, getListingYear } from '@/data/company-details'
import { getHealthLevelColor } from '@/utils/format'

interface Props {
  company: CompanyInfo
  healthScore?: number
  healthLevel?: string
  revenue?: number
  revenueGrowth?: number
  netProfit?: number
  roe?: number
  index?: number  // 用于计算动画延迟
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

// 健康度颜色
const healthColor = computed(() => {
  if (!props.healthLevel) return '#909399'
  return getHealthLevelColor(props.healthLevel)
})

// 健康度等级对应的颜色类
const healthClass = computed(() => {
  const score = props.healthScore || 0
  if (score >= 80) return 'health-excellent'
  if (score >= 60) return 'health-good'
  if (score >= 40) return 'health-fair'
  return 'health-poor'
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
  <el-card
    class="company-card-enhanced"
    :class="[healthClass, { 'is-loading': loading }]"
    :style="{ animationDelay }"
    shadow="hover"
    @click="handleClick"
  >
    <template v-if="loading">
      <el-skeleton :rows="4" animated />
    </template>
    <template v-else>
      <!-- 头部：公司名称和健康等级 -->
      <div class="card-header">
        <div class="header-left">
          <h3 class="company-name">{{ company.company_name }}</h3>
          <p class="company-full-name" v-if="companyDetail?.company_name_full">
            {{ companyDetail.company_name_full }}
          </p>
          <div class="company-meta">
            <span class="stock-code">{{ company.stock_code.toUpperCase() }}</span>
            <ElTag size="small" type="info">{{ company.company_type }}</ElTag>
          </div>
        </div>
        <div class="header-right" v-if="healthScore !== undefined">
          <div class="health-badge" :style="{ borderColor: healthColor }">
            <span class="health-score" :style="{ color: healthColor }">
              {{ healthScore.toFixed(0) }}
            </span>
            <span class="health-level" :style="{ color: healthColor }">
              {{ healthLevel }}
            </span>
          </div>
        </div>
      </div>

      <!-- 健康度仪表盘 -->
      <div class="health-section" v-if="healthScore !== undefined">
        <div class="health-gauge">
          <div class="gauge-circle" :style="{ borderColor: healthColor }">
            <div class="gauge-inner">
              <span class="gauge-score" :style="{ color: healthColor }">{{ healthScore.toFixed(0) }}</span>
              <span class="gauge-label">健康度</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 财务指标 -->
      <div class="financial-section">
        <div class="metric-row">
          <div class="metric-item">
            <span class="metric-icon">💰</span>
            <span class="metric-label">营收</span>
            <span class="metric-value" v-if="revenue">{{ formatRevenue(revenue) }}亿</span>
            <span class="metric-value empty" v-else>--</span>
          </div>
          <div class="metric-item">
            <span class="metric-icon">📈</span>
            <span class="metric-label">增长</span>
            <span class="metric-value" :class="{ positive: revenueGrowth && revenueGrowth > 0 }" v-if="revenueGrowth !== undefined">
              {{ revenueGrowth > 0 ? '+' : '' }}{{ revenueGrowth.toFixed(1) }}%
            </span>
            <span class="metric-value empty" v-else>--</span>
          </div>
        </div>
        <div class="metric-row">
          <div class="metric-item">
            <span class="metric-icon">💵</span>
            <span class="metric-label">净利润</span>
            <span class="metric-value" v-if="netProfit">{{ formatRevenue(netProfit) }}亿</span>
            <span class="metric-value empty" v-else>--</span>
          </div>
          <div class="metric-item">
            <span class="metric-icon">📊</span>
            <span class="metric-label">ROE</span>
            <span class="metric-value" v-if="roe !== undefined">{{ roe.toFixed(1) }}%</span>
            <span class="metric-value empty" v-else>--</span>
          </div>
        </div>
      </div>

      <!-- 公司特色信息 -->
      <div class="features-section" v-if="companyDetail">
        <div class="feature-row">
          <span class="feature-icon">🏛️</span>
          <span class="feature-text" v-if="listingYear">{{ listingYear }}年上市</span>
          <span class="feature-text empty" v-else>--</span>
        </div>
        <div class="feature-tags" v-if="companyDetail.cultural_features && companyDetail.cultural_features.length > 0">
          <ElTag
            v-for="(feature, idx) in companyDetail.cultural_features.slice(0, 2)"
            :key="idx"
            size="small"
            type="success"
            effect="plain"
            class="feature-tag"
          >
            {{ feature }}
          </ElTag>
        </div>
      </div>
    </template>
  </el-card>
</template>

<style scoped lang="scss">
.company-card-enhanced {
  cursor: pointer;
  height: 100%;
  animation: waveIn 0.5s ease-out backwards;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);

  &:hover {
    transform: translateY(-8px);
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.12);
  }

  &.is-loading {
    cursor: default;
    &:hover {
      transform: none;
    }
  }

  // 健康度>80时的呼吸光晕效果
  &.health-excellent {
    animation: waveIn 0.5s ease-out backwards, softGlow 3s ease-in-out 0.5s infinite;
  }

  :deep(.el-card__body) {
    height: 100%;
    display: flex;
    flex-direction: column;
    padding: var(--spacing-lg);
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: var(--spacing-md);

    .header-left {
      flex: 1;
      min-width: 0;

      .company-name {
        font-size: 18px;
        font-weight: 700;
        color: var(--text-primary);
        margin: 0 0 4px 0;
        line-height: 1.3;
      }

      .company-full-name {
        font-size: 12px;
        color: var(--text-secondary);
        margin: 0 0 6px 0;
        line-height: 1.3;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .company-meta {
        display: flex;
        align-items: center;
        gap: var(--spacing-xs);

        .stock-code {
          font-size: 12px;
          color: var(--text-secondary);
          font-family: 'Courier New', monospace;
        }
      }
    }

    .header-right {
      flex-shrink: 0;

      .health-badge {
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 6px 12px;
        border: 2px solid;
        border-radius: var(--border-radius-md);
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(248, 249, 250, 0.9) 100%);

        .health-score {
          font-size: 22px;
          font-weight: 700;
          line-height: 1;
        }

        .health-level {
          font-size: 12px;
          font-weight: 500;
          margin-top: 2px;
        }
      }
    }
  }

  .health-section {
    margin-bottom: var(--spacing-md);

    .health-gauge {
      display: flex;
      justify-content: center;

      .gauge-circle {
        width: 80px;
        height: 80px;
        border-radius: 50%;
        border: 4px solid;
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;

        &::before {
          content: '';
          position: absolute;
          inset: 4px;
          border-radius: 50%;
          background: conic-gradient(
            var(--gauge-color) 0%,
            var(--gauge-color) calc(var(--gauge-percent) * 1%),
            #e8e8e8 calc(var(--gauge-percent) * 1%),
            #e8e8e8 100%
          );
          opacity: 0.3;
        }

        .gauge-inner {
          width: 100%;
          height: 100%;
          border-radius: 50%;
          background: #ffffff;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          position: relative;
          z-index: 1;

          .gauge-score {
            font-size: 24px;
            font-weight: 700;
            line-height: 1;
          }

          .gauge-label {
            font-size: 11px;
            color: var(--text-secondary);
            margin-top: 2px;
          }
        }
      }
    }
  }

  .financial-section {
    margin-bottom: var(--spacing-md);
    padding: var(--spacing-sm) 0;
    border-top: 1px solid var(--border-lighter);
    border-bottom: 1px solid var(--border-lighter);

    .metric-row {
      display: flex;
      justify-content: space-around;
      margin-bottom: var(--spacing-xs);

      &:last-child {
        margin-bottom: 0;
      }

      .metric-item {
        display: flex;
        align-items: center;
        gap: 4px;

        .metric-icon {
          font-size: 14px;
        }

        .metric-label {
          font-size: 12px;
          color: var(--text-secondary);
        }

        .metric-value {
          font-size: 13px;
          font-weight: 600;
          color: var(--text-primary);

          &.positive {
            color: var(--color-health-excellent);
          }

          &.empty {
            color: var(--text-placeholder);
          }
        }
      }
    }
  }

  .features-section {
    margin-top: auto;

    .feature-row {
      display: flex;
      align-items: center;
      gap: var(--spacing-xs);
      margin-bottom: var(--spacing-sm);

      .feature-icon {
        font-size: 14px;
      }

      .feature-text {
        font-size: 13px;
        color: var(--text-regular);

        &.empty {
          color: var(--text-placeholder);
        }
      }
    }

    .feature-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;

      .feature-tag {
        font-size: 11px;
      }
    }
  }
}

// 波浪入场动画
@keyframes waveIn {
  from {
    opacity: 0;
    transform: translateY(25px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

// 呼吸光晕动画
@keyframes softGlow {
  0%, 100% {
    box-shadow: 0 4px 12px rgba(82, 196, 26, 0.15);
  }
  50% {
    box-shadow: 0 4px 16px rgba(82, 196, 26, 0.25);
  }
}
</style>
