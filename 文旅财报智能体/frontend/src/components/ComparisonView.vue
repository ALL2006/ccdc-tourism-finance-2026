<script setup lang="ts">
import { ref, computed } from 'vue'
import { ElRow, ElCol, ElCard, ElCheckbox, ElCheckboxGroup, ElRadioGroup, ElRadio, ElButton, ElTable, ElTag, ElAlert, ElSkeleton } from 'element-plus'
import { useCompanyStore } from '@/stores/company'

interface Props {
  onCompare?: (params: any) => void
}

const props = defineProps<Props>()

const emit = defineEmits<{
  compare: [params: { stockCodes: string[]; template: string }]
}>()

const companyStore = useCompanyStore()

// 选中的公司
const selectedCompanies = ref<string[]>(['sh600054', 'sz000888']) // 默认选中2家

// 对比模板
const comparisonTemplate = ref('financial') // financial, comprehensive, tourism

// 对比模板选项
const templateOptions = [
  { value: 'financial', label: '财务对比', desc: '营收、利润、增长率、ROE' },
  { value: 'comprehensive', label: '综合对比', desc: '健康度、财务、风险、ESG' },
  { value: 'tourism', label: '文旅特色对比', desc: '恢复率、波动性、增长趋势' }
]

// 按类型快速选择公司
const selectByType = (type: string) => {
  const companiesOfType = companyStore.companies
    .filter(c => c.company_type === type)
    .map(c => c.stock_code)

  // 添加到已选中（最多5家）
  for (const code of companiesOfType) {
    if (selectedCompanies.value.length < 5 && !selectedCompanies.value.includes(code)) {
      selectedCompanies.value.push(code)
    }
  }
}

// 全选（最多5家）
const selectAll = () => {
  selectedCompanies.value = companyStore.companies.slice(0, 5).map(c => c.stock_code)
}

// 清空选择
const clearSelection = () => {
  selectedCompanies.value = []
}

// 开始对比
const startComparison = () => {
  if (selectedCompanies.value.length < 2) {
    return
  }
  emit('compare', {
    stockCodes: selectedCompanies.value,
    template: comparisonTemplate.value
  })
}

// 计算属性：是否可以开始对比
const canCompare = computed(() => selectedCompanies.value.length >= 2)

// 计算属性：还可以选择几家
const remainingSlots = computed(() => 5 - selectedCompanies.value.length)
</script>

<template>
  <div class="comparison-setup">
    <!-- 公司选择区域 -->
    <el-card class="selection-card">
      <template #header>
        <div class="card-header">
          <span class="card-title">选择对比公司（{{ selectedCompanies.length }}/5）</span>
          <div class="quick-actions">
            <el-button size="small" @click="selectAll">全选</el-button>
            <el-button size="small" @click="clearSelection">清空</el-button>
          </div>
        </div>
      </template>

      <div class="company-selection">
        <el-checkbox-group v-model="selectedCompanies">
          <el-row :gutter="16">
            <el-col
              v-for="company in companyStore.companies"
              :key="company.stockCode"
              :xs="12"
              :sm="8"
              :md="6"
            >
              <el-checkbox
                :label="company.stockCode"
                :disabled="!selectedCompanies.includes(company.stockCode) && selectedCompanies.length >= 5"
              >
                <div class="company-option">
                  <span class="company-name">{{ company.companyName }}</span>
                  <el-tag size="small" type="info">{{ company.companyType }}</el-tag>
                </div>
              </el-checkbox>
            </el-col>
          </el-row>
        </el-checkbox-group>
      </div>

      <div class="type-selection">
        <span class="type-label">快速选择：</span>
        <el-button
          v-for="type in ['景点旅游', '旅行社', '文化娱乐', '酒店餐饮']"
          :key="type"
          size="small"
          @click="selectByType(type)"
        >
          {{ type }}
        </el-button>
      </div>

      <el-alert
        v-if="selectedCompanies.length >= 5"
        type="warning"
        :closable="false"
        show-icon
      >
        最多只能对比5家公司
      </el-alert>
    </el-card>

    <!-- 对比维度选择 -->
    <el-card class="dimension-card">
      <template #header>
        <span class="card-title">选择对比维度</span>
      </template>

      <el-radio-group v-model="comparisonTemplate" class="template-options">
        <el-row :gutter="16">
          <el-col
            v-for="option in templateOptions"
            :key="option.value"
            :xs="24"
            :sm="8"
          >
            <el-radio :label="option.value" border>
              <div class="template-option">
                <div class="template-name">{{ option.label }}</div>
                <div class="template-desc">{{ option.desc }}</div>
              </div>
            </el-radio>
          </el-col>
        </el-row>
      </el-radio-group>
    </el-card>

    <!-- 开始对比按钮 -->
    <div class="action-area">
      <el-button
        type="primary"
        size="large"
        :disabled="!canCompare"
        @click="startComparison"
      >
        开始AI智能对比
      </el-button>
      <el-text v-if="!canCompare" type="info" size="small">
        请至少选择2家公司
      </el-text>
    </div>
  </div>
</template>

<style scoped lang="scss">
.comparison-setup {
  .selection-card,
  .dimension-card {
    margin-bottom: var(--spacing-md);

    :deep(.el-card__header) {
      padding: var(--spacing-md) var(--spacing-lg);
      border-bottom: 1px solid var(--border-lighter);
    }

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .card-title {
        font-size: 16px;
        font-weight: 600;
        color: var(--text-primary);
      }

      .quick-actions {
        display: flex;
        gap: var(--spacing-xs);
      }
    }
  }

  .company-selection {
    margin-bottom: var(--spacing-md);

    :deep(.el-checkbox) {
      display: flex;
      align-items: center;
      margin-bottom: var(--spacing-sm);
      padding: var(--spacing-sm);
      border-radius: var(--border-radius-sm);
      transition: background-color 0.2s;

      &:hover {
        background-color: var(--bg-color);
      }

      &.is-disabled {
        opacity: 0.5;
      }
    }

    .company-option {
      display: flex;
      align-items: center;
      gap: var(--spacing-xs);
    }
  }

  .type-selection {
    display: flex;
    align-items: center;
    gap: var(--spacing-sm);
    padding-top: var(--spacing-md);
    border-top: 1px solid var(--border-lighter);

    .type-label {
      font-size: 14px;
      color: var(--text-secondary);
    }
  }

  .template-options {
    width: 100%;

    :deep(.el-radio) {
      display: flex;
      margin-bottom: var(--spacing-sm);
      padding: var(--spacing-md);
      border-radius: var(--border-radius-md);
      border: 1px solid var(--border-lighter);
      transition: all 0.2s;

      &:hover {
        border-color: var(--el-color-primary-light-5);
        background-color: var(--color-tourism-light);
      }

      &.is-checked {
        border-color: var(--el-color-primary);
        background-color: var(--color-tourism-light);
      }
    }

    .template-option {
      .template-name {
        font-size: 14px;
        font-weight: 600;
        color: var(--text-primary);
        margin-bottom: 4px;
      }

      .template-desc {
        font-size: 12px;
        color: var(--text-secondary);
      }
    }
  }

  .action-area {
    text-align: center;
    padding: var(--spacing-lg);
  }
}
</style>
