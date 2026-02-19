<script setup lang="ts">
import { ref } from 'vue'
import { ElCollapse, ElCollapseItem } from 'element-plus'
import type { DimensionBreakdown, DataSourceInfo } from '@/api/types'

interface Props {
  breakdown: Record<string, DimensionBreakdown>
  dataSource: DataSourceInfo
}

const props = defineProps<Props>()

const activeNames = ref(['profitability', 'solvency', 'growth', 'efficiency'])

// 根据得分比例获取颜色
const getScoreColor = (score: number, max: number) => {
  const ratio = score / max
  if (ratio >= 0.8) return '#52c41a'  // 优秀 - 绿色
  if (ratio >= 0.6) return '#13c2c2'  // 良好 - 青色
  if (ratio >= 0.4) return '#faad14'  // 一般 - 橙色
  return '#f5222d'               // 较差 - 红色
}

// 获取得分进度条样式
const getProgressStyle = (score: number, max: number) => {
  const percentage = (score / max) * 100
  return {
    width: `${percentage}%`,
    backgroundColor: getScoreColor(score, max)
  }
}
</script>

<template>
  <div class="calculation-detail">
    <ElCollapse v-model="activeNames">
      <!-- 盈利能力 -->
      <ElCollapseItem name="profitability">
        <template #title>
          <span class="collapse-title">
            盈利能力
            <span class="score-highlight">{{ breakdown.profitability.total_score }}</span>
            / {{ breakdown.profitability.max_score }}分
          </span>
        </template>
        <div class="calculation-items">
          <div v-for="item in breakdown.profitability.items" :key="item.name" class="calc-item">
            <span class="item-name">{{ item.name }}</span>
            <span class="item-value">{{ item.actual }}%</span>
            <span class="item-divider">/ 基准{{ item.benchmark }}%</span>
            <span class="item-score" :style="{ color: getScoreColor(item.score, item.max_score) }">
              {{ item.score.toFixed(2) }}分
            </span>
            <div class="item-progress">
              <div class="progress-bg">
                <div class="progress-bar" :style="getProgressStyle(item.score, item.max_score)"></div>
              </div>
            </div>
          </div>
        </div>
      </ElCollapseItem>

      <!-- 偿债能力 -->
      <ElCollapseItem name="solvency">
        <template #title>
          <span class="collapse-title">
            偿债能力
            <span class="score-highlight">{{ breakdown.solvency.total_score }}</span>
            / {{ breakdown.solvency.max_score }}分
          </span>
        </template>
        <div class="calculation-items">
          <div v-for="item in breakdown.solvency.items" :key="item.name" class="calc-item">
            <span class="item-name">{{ item.name }}</span>
            <span class="item-value">{{ item.actual }}%</span>
            <span class="item-divider">/ 基准{{ item.benchmark }}%</span>
            <span class="item-score" :style="{ color: getScoreColor(item.score, item.max_score) }">
              {{ item.score.toFixed(2) }}分
            </span>
            <div class="item-progress">
              <div class="progress-bg">
                <div class="progress-bar" :style="getProgressStyle(item.score, item.max_score)"></div>
              </div>
            </div>
          </div>
        </div>
      </ElCollapseItem>

      <!-- 成长性 -->
      <ElCollapseItem name="growth">
        <template #title>
          <span class="collapse-title">
            成长性
            <span class="score-highlight">{{ breakdown.growth.total_score }}</span>
            / {{ breakdown.growth.max_score }}分
          </span>
        </template>
        <div class="calculation-items">
          <div v-for="item in breakdown.growth.items" :key="item.name" class="calc-item">
            <span class="item-name">{{ item.name }}</span>
            <span class="item-value">{{ item.actual }}%</span>
            <span class="item-divider">{{ item.formula || '分段计分' }}</span>
            <span class="item-score" :style="{ color: getScoreColor(item.score, item.max_score) }">
              {{ item.score.toFixed(2) }}分
            </span>
            <div class="item-progress">
              <div class="progress-bg">
                <div class="progress-bar" :style="getProgressStyle(item.score, item.max_score)"></div>
              </div>
            </div>
          </div>
        </div>
      </ElCollapseItem>

      <!-- 运营效率 -->
      <ElCollapseItem name="efficiency">
        <template #title>
          <span class="collapse-title">
            运营效率
            <span class="score-highlight">{{ breakdown.efficiency.total_score }}</span>
            / {{ breakdown.efficiency.max_score }}分
          </span>
        </template>
        <div class="calculation-items">
          <div v-for="item in breakdown.efficiency.items" :key="item.name" class="calc-item">
            <span class="item-name">{{ item.name }}</span>
            <span class="item-value">{{ item.actual }}%</span>
            <span class="item-divider">/ 基准{{ item.benchmark }}%</span>
            <span class="item-score" :style="{ color: getScoreColor(item.score, item.max_score) }">
              {{ item.score.toFixed(2) }}分
            </span>
            <div class="item-progress">
              <div class="progress-bg">
                <div class="progress-bar" :style="getProgressStyle(item.score, item.max_score)"></div>
              </div>
            </div>
          </div>
        </div>
      </ElCollapseItem>
    </ElCollapse>

    <!-- 数据来源信息 -->
    <div class="data-source">
      📅 数据来源:
      <span class="period-badge">{{ dataSource.current_period }}</span>
      （与
      <span class="period-badge">{{ dataSource.previous_period }}</span>
      对比）
      <span class="report-date">报告日期: {{ dataSource.report_date }}</span>
    </div>
  </div>
</template>

<style scoped lang="scss">
.calculation-detail {
  .collapse-title {
    font-size: 15px;
    font-weight: 600;
    color: var(--text-primary);

    .score-highlight {
      font-size: 18px;
      font-weight: 700;
      color: var(--color-primary);
      margin: 0 4px;
    }
  }

  .calculation-items {
    padding: var(--spacing-sm) 0;
  }

  .calc-item {
    display: grid;
    grid-template-columns: 80px 80px 140px 80px 1fr;
    align-items: center;
    gap: var(--spacing-sm);
    padding: var(--spacing-sm);
    margin-bottom: var(--spacing-xs);
    background-color: var(--bg-color-page);
    border-radius: var(--border-radius-sm);

    .item-name {
      font-weight: 500;
      color: var(--text-primary);
    }

    .item-value {
      font-weight: 600;
      color: var(--color-primary);
    }

    .item-divider {
      font-size: 12px;
      color: var(--text-secondary);
    }

    .item-score {
      font-weight: 600;
      text-align: right;
    }

    .item-progress {
      .progress-bg {
        height: 6px;
        background-color: var(--bg-color);
        border-radius: 3px;
        overflow: hidden;
      }

      .progress-bar {
        height: 100%;
        border-radius: 3px;
        transition: width 0.3s ease;
      }
    }
  }

  .data-source {
    display: flex;
    align-items: center;
    gap: var(--spacing-sm);
    padding: var(--spacing-md);
    margin-top: var(--spacing-md);
    background-color: var(--bg-color-page);
    border-radius: var(--border-radius-sm);
    font-size: 13px;
    color: var(--text-regular);

    .period-badge {
      display: inline-block;
      padding: 2px 8px;
      background-color: var(--color-primary-light);
      color: var(--color-primary);
      border-radius: 4px;
      font-weight: 500;
    }

    .report-date {
      margin-left: auto;
      color: var(--text-secondary);
      font-size: 12px;
    }
  }
}
</style>
