<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElCard, ElTag } from 'element-plus'
import type { CompanyInfo } from '@/api/types'
import { getHealthLevelColor } from '@/utils/format'

interface Props {
  company: CompanyInfo
  healthScore?: number
  healthLevel?: string
  loading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  loading: false
})

const router = useRouter()

const healthColor = computed(() => {
  if (!props.healthLevel) return '#909399'
  return getHealthLevelColor(props.healthLevel)
})

const handleClick = () => {
  router.push({
    path: '/analysis',
    query: { code: props.company.stock_code }
  })
}
</script>

<template>
  <el-card
    class="company-card"
    :class="{ 'is-loading': loading }"
    shadow="hover"
    @click="handleClick"
  >
    <template v-if="loading">
      <el-skeleton :rows="3" animated />
    </template>
    <template v-else>
      <div class="card-header">
        <h3 class="company-name">{{ company.company_name }}</h3>
        <el-tag size="small" type="info">{{ company.company_type }}</el-tag>
      </div>
      <div class="card-body">
        <div class="stock-code">{{ company.stock_code.toUpperCase() }}</div>
        <div v-if="healthScore !== undefined" class="health-info">
          <span class="health-label">健康度:</span>
          <span class="health-score" :style="{ color: healthColor }">
            {{ healthScore.toFixed(0) }}
          </span>
          <span v-if="healthLevel" class="health-level" :style="{ color: healthColor }">
            {{ healthLevel }}
          </span>
        </div>
      </div>
    </template>
  </el-card>
</template>

<style scoped lang="scss">
.company-card {
  cursor: pointer;
  transition: all 0.3s ease;
  height: 100%;

  &:hover {
    transform: translateY(-4px);
    box-shadow: var(--shadow-md);
  }

  &.is-loading {
    cursor: default;
    &:hover {
      transform: none;
    }
  }

  :deep(.el-card__body) {
    height: 100%;
    display: flex;
    flex-direction: column;
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: var(--spacing-md);

    .company-name {
      font-size: 18px;
      font-weight: 600;
      color: var(--text-primary);
      margin: 0;
    }
  }

  .card-body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: var(--spacing-sm);

    .stock-code {
      font-size: 13px;
      color: var(--text-secondary);
      font-family: 'Courier New', monospace;
    }

    .health-info {
      display: flex;
      align-items: center;
      gap: var(--spacing-xs);

      .health-label {
        font-size: 14px;
        color: var(--text-regular);
      }

      .health-score {
        font-size: 20px;
        font-weight: 700;
      }

      .health-level {
        font-size: 13px;
        font-weight: 500;
      }
    }
  }
}
</style>
