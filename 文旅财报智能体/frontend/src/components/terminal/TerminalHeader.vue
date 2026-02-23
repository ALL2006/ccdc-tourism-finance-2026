<script setup lang="ts">
import { computed } from 'vue'
import { ElButton, ElTag } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'

interface Props {
  companyName: string
  stockCode: string
  companyType: string
  listedYears?: number
  healthScore?: number
  healthLevel?: string
  reportYear?: number
}

const props = defineProps<Props>()
const emit = defineEmits<{
  (e: 'back'): void
}>()

// 获取评分颜色
const scoreColor = computed(() => {
  const score = props.healthScore || 0
  if (score >= 80) return '#52c41a'
  if (score >= 60) return '#1890ff'
  if (score >= 40) return '#faad14'
  return '#ff4d4f'
})

// 获取评级
const rating = computed(() => {
  const score = props.healthScore || 0
  if (score >= 90) return 'A+'
  if (score >= 80) return 'A'
  if (score >= 70) return 'B+'
  if (score >= 60) return 'B'
  if (score >= 50) return 'C+'
  if (score >= 40) return 'C'
  return 'D'
})

// 格式化股票代码
const formattedCode = computed(() => {
  return props.stockCode.toUpperCase()
})

// 报告期间显示
const reportPeriod = computed(() => {
  return props.reportYear ? `${props.reportYear}年年报` : '最新年报'
})
</script>

<template>
  <div class="company-header">
    <div class="header-left">
      <ElButton
        class="back-btn"
        :icon="ArrowLeft"
        text
        @click="emit('back')"
      >
        返回列表
      </ElButton>
      <div class="company-info">
        <span class="company-name">{{ companyName }}</span>
        <span class="stock-code">{{ formattedCode }}</span>
      </div>
    </div>
    <div class="header-right">
      <div class="info-tags">
        <span class="tag report-tag">{{ reportPeriod }}</span>
        <span class="tag type-tag">{{ companyType }}</span>
        <span v-if="listedYears" class="tag years-tag">上市{{ listedYears }}年</span>
      </div>
      <div class="score-box" :style="{ borderColor: scoreColor }">
        <div class="score-left">
          <span class="score-value" :style="{ color: scoreColor }">
            {{ healthScore?.toFixed(0) || '--' }}
          </span>
          <span class="score-label">综合评分</span>
        </div>
        <div class="score-divider"></div>
        <div class="score-right">
          <span class="rating-badge" :style="{ backgroundColor: scoreColor }">
            {{ rating }}
          </span>
          <span class="rating-label">{{ healthLevel || '--' }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.company-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background: #fff;
  border-bottom: 1px solid #f0f0f0;

  .header-left {
    display: flex;
    align-items: center;
    gap: 16px;

    .back-btn {
      color: #666;
      font-size: 14px;
      padding: 4px 8px;

      &:hover {
        color: #1890ff;
      }
    }

    .company-info {
      display: flex;
      align-items: baseline;
      gap: 12px;

      .company-name {
        font-size: 20px;
        font-weight: 600;
        color: #1a1a1a;
      }

      .stock-code {
        font-size: 14px;
        color: #1890ff;
        font-weight: 500;
        font-family: 'SF Mono', 'Monaco', 'Inconsolata', 'Fira Mono', monospace;
      }
    }
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 20px;

    .info-tags {
      display: flex;
      gap: 8px;

      .tag {
        font-size: 12px;
        padding: 4px 10px;
        border-radius: 4px;

        &.report-tag {
          background: #fff7e6;
          color: #fa8c16;
          font-weight: 500;
        }

        &.type-tag {
          background: #f5f5f5;
          color: #666;
        }

        &.years-tag {
          background: #e6f7ff;
          color: #1890ff;
        }
      }
    }

    .score-box {
      display: flex;
      align-items: center;
      gap: 16px;
      padding: 12px 20px;
      border: 2px solid;
      border-radius: 8px;
      background: #fafafa;

      .score-left {
        display: flex;
        flex-direction: column;
        align-items: center;

        .score-value {
          font-size: 32px;
          font-weight: 700;
          font-family: 'SF Mono', 'Monaco', monospace;
          line-height: 1;
        }

        .score-label {
          font-size: 12px;
          color: #999;
          margin-top: 4px;
        }
      }

      .score-divider {
        width: 1px;
        height: 40px;
        background: #e8e8e8;
      }

      .score-right {
        display: flex;
        flex-direction: column;
        align-items: center;

        .rating-badge {
          font-size: 18px;
          font-weight: 700;
          color: #fff;
          padding: 4px 12px;
          border-radius: 4px;
          font-family: 'SF Mono', 'Monaco', monospace;
        }

        .rating-label {
          font-size: 12px;
          color: #999;
          margin-top: 4px;
        }
      }
    }
  }
}

@media (max-width: 768px) {
  .company-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;

    .header-right {
      width: 100%;
      justify-content: space-between;
    }

    .score-box {
      padding: 10px 16px;

      .score-left .score-value {
        font-size: 24px;
      }
    }
  }
}
</style>
