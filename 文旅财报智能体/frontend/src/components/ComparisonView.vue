<script setup lang="ts">
import { ref, computed } from 'vue'
import { ElCard, ElCheckbox, ElButton, ElTag, ElAlert, ElMessage } from 'element-plus'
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

// 对比模板选项 - 包含详细说明
const templateOptions = [
  {
    value: 'financial',
    label: '财务对比',
    desc: '营收、利润、增长率、ROE',
    icon: '💰',
    detail: '对比公司的核心财务指标',
    output: '• 营收规模对比（亿元）\n• 净利润对比\n• 营收增长率对比\n• ROE（净资产收益率）对比\n• 毛利率对比\n• AI智能财务分析报告'
  },
  {
    value: 'comprehensive',
    label: '综合对比',
    desc: '健康度、财务、风险、ESG',
    icon: '📊',
    detail: '全方位多维度综合评估',
    output: '• 健康度评分对比（0-100分）\n• 健康度等级排名\n• 盈利能力、偿债能力、成长性对比\n• 风险等级评估对比\n• ESG评分对比\n• AI综合投资建议'
  },
  {
    value: 'tourism',
    label: '文旅特色对比',
    desc: '恢复率、波动性、增长趋势',
    icon: '🏔️',
    detail: '文旅行业专属指标分析',
    output: '• 疫情恢复度对比（2024 vs 2019）\n• 营收波动系数分析\n• 近3年复合增长率（CAGR）\n• 文旅特色评分\n• 淡旺季影响分析\n• AI文旅行业洞察'
  }
]

// 计算属性：当前选中的模板详情
const selectedTemplate = computed(() => {
  return templateOptions.find(t => t.value === comparisonTemplate.value)
})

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
  ElMessage.success(`已选择${type}类型的公司`)
}

// 全选（最多5家）
const selectAll = () => {
  selectedCompanies.value = companyStore.companies.slice(0, 5).map(c => c.stock_code)
  ElMessage.success('已选择前5家公司')
}

// 清空选择
const clearSelection = () => {
  selectedCompanies.value = []
  ElMessage.info('已清空选择')
}

// 开始对比
const startComparison = () => {
  if (selectedCompanies.value.length < 2) {
    ElMessage.warning('请至少选择2家公司进行对比')
    return
  }
  emit('compare', {
    stockCodes: selectedCompanies.value,
    template: comparisonTemplate.value
  })
}

// 计算属性：是否可以开始对比
const canCompare = computed(() => selectedCompanies.value.length >= 2)

// 计算属性：已选公司的详细信息
const selectedCompaniesDetails = computed(() => {
  return selectedCompanies.value.map(code => companyStore.getCompanyByCode(code)).filter(Boolean)
})

// 切换公司选中状态
const toggleCompany = (stockCode: string) => {
  const index = selectedCompanies.value.indexOf(stockCode)
  if (index > -1) {
    // 已选中，取消选择
    selectedCompanies.value.splice(index, 1)
  } else {
    // 未选中，检查是否达到上限
    if (selectedCompanies.value.length >= 5) {
      ElMessage.warning('最多只能对比5家公司')
      return
    }
    selectedCompanies.value.push(stockCode)
  }
}

// 检查公司是否被选中
const isSelected = (stockCode: string) => {
  return selectedCompanies.value.includes(stockCode)
}

// 检查公司是否可选（未达到上限或已选中）
const isSelectable = (stockCode: string) => {
  return isSelected(stockCode) || selectedCompanies.value.length < 5
}
</script>

<template>
  <div class="comparison-setup">
    <!-- 顶部提示 -->
    <el-alert
      type="info"
      :closable="false"
      show-icon
      class="top-alert"
    >
      <template #default>
        <span>请选择 <strong>2-5家</strong> 公司进行智能对比分析，当前已选择 <strong>{{ selectedCompanies.length }}</strong> 家</span>
      </template>
    </el-alert>

    <!-- 已选择的公司卡片 -->
    <el-card v-if="selectedCompanies.length > 0" class="selected-card">
      <template #header>
        <div class="card-header">
          <span class="card-title">已选择的公司</span>
          <el-button size="small" type="danger" link @click="clearSelection">清空</el-button>
        </div>
      </template>
      <div class="selected-list">
        <el-tag
          v-for="company in selectedCompaniesDetails"
          :key="company!.stock_code"
          closable
          size="large"
          @close="toggleCompany(company!.stock_code)"
          class="company-tag"
          :class="'tag-' + company!.company_type"
        >
          {{ company!.company_name }}
        </el-tag>
      </div>
    </el-card>

    <!-- 公司选择区域 -->
    <el-card class="selection-card">
      <template #header>
        <div class="card-header">
          <span class="card-title">选择对比公司</span>
          <div class="quick-actions">
            <el-button-group>
              <el-button size="small" @click="selectAll">全选</el-button>
            </el-button-group>
          </div>
        </div>
      </template>

      <!-- 快速类型选择 -->
      <div class="type-selection">
        <span class="type-label">快速选择：</span>
        <el-button
          v-for="type in ['景点旅游', '旅行社', '文化娱乐', '酒店餐饮']"
          :key="type"
          size="small"
          plain
          @click="selectByType(type)"
          class="type-btn"
        >
          {{ type }}
        </el-button>
      </div>

      <!-- 公司网格 -->
      <div class="company-grid">
        <div
          v-for="company in companyStore.companies"
          :key="company.stock_code"
          class="company-item"
          :class="{
            'is-selected': isSelected(company.stock_code),
            'is-disabled': !isSelectable(company.stock_code)
          }"
          @click="toggleCompany(company.stock_code)"
        >
          <div class="company-checkbox">
            <el-checkbox
              :model-value="isSelected(company.stock_code)"
              :disabled="!isSelectable(company.stock_code)"
              @click.stop
              @change="toggleCompany(company.stock_code)"
            />
          </div>
          <div class="company-info">
            <div class="company-name">{{ company.company_name }}</div>
            <el-tag
              size="small"
              class="company-type"
              :class="'type-' + company.company_type"
            >
              {{ company.company_type }}
            </el-tag>
          </div>
        </div>
      </div>

      <el-alert
        v-if="selectedCompanies.length >= 5"
        type="warning"
        :closable="false"
        show-icon
        class="limit-alert"
      >
        已达到最大对比数量（5家）
      </el-alert>
    </el-card>

    <!-- 对比维度选择 -->
    <el-card class="dimension-card">
      <template #header>
        <span class="card-title">选择对比维度</span>
      </template>

      <div class="template-options">
        <div
          v-for="option in templateOptions"
          :key="option.value"
          class="template-option"
          :class="{ 'is-active': comparisonTemplate === option.value }"
          @click="comparisonTemplate = option.value"
        >
          <div class="template-icon">{{ option.icon }}</div>
          <div class="template-content">
            <div class="template-name">{{ option.label }}</div>
            <div class="template-desc">{{ option.desc }}</div>
          </div>
          <div v-if="comparisonTemplate === option.value" class="template-check">✓</div>
        </div>
      </div>

      <!-- 当前选中选项的详细说明 -->
      <div v-if="selectedTemplate" class="template-detail">
        <div class="detail-header">
          <span class="detail-icon">{{ selectedTemplate.icon }}</span>
          <span class="detail-title">{{ selectedTemplate.detail }}</span>
        </div>
        <div class="detail-content">
          <div class="detail-label">📋 将输出以下内容：</div>
          <div class="detail-output">{{ selectedTemplate.output }}</div>
        </div>
      </div>
    </el-card>

    <!-- 开始对比按钮 -->
    <div class="action-area">
      <el-button
        type="primary"
        size="large"
        :disabled="!canCompare"
        @click="startComparison"
        class="compare-btn"
      >
        <template #icon>
          <span class="btn-icon">🚀</span>
        </template>
        开始AI智能对比
      </el-button>
      <el-text v-if="!canCompare" type="info" size="small" class="hint-text">
        请至少选择2家公司
      </el-text>
    </div>
  </div>
</template>

<style scoped lang="scss">
.comparison-setup {
  padding: var(--spacing-md);

  .top-alert {
    margin-bottom: var(--spacing-md);
    border-radius: var(--border-radius-md);

    :deep(.el-alert__content) {
      span {
        font-size: 14px;
      }
    }
  }

  .selected-card {
    margin-bottom: var(--spacing-md);
    border-radius: var(--border-radius-md);
    border: 1px solid var(--el-color-primary-light-7);
    background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);

    :deep(.el-card__header) {
      padding: var(--spacing-sm) var(--spacing-md);
      background: transparent;
      border-bottom: 1px solid var(--el-color-primary-light-8);
    }

    :deep(.el-card__body) {
      padding: var(--spacing-md);
    }

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .card-title {
        font-size: 15px;
        font-weight: 600;
        color: var(--el-color-primary);
      }
    }

    .selected-list {
      display: flex;
      flex-wrap: wrap;
      gap: var(--spacing-sm);

      .company-tag {
        font-size: 14px;
        padding: 8px 12px;
        height: auto;
        border-radius: var(--border-radius-md);
        font-weight: 500;
        border: none;
        color: white !important;

        // 景点旅游 - 绿色
        &.tag-景点旅游 {
          background: linear-gradient(135deg, #67c23a 0%, #5daf34 100%);
        }

        // 旅行社 - 蓝色
        &.tag-旅行社 {
          background: linear-gradient(135deg, #409eff 0%, #337ecc 100%);
        }

        // 文化娱乐 - 橙色
        &.tag-文化娱乐 {
          background: linear-gradient(135deg, #e6a23c 0%, #cf8f2b 100%);
        }

        // 酒店餐饮 - 红色
        &.tag-酒店餐饮 {
          background: linear-gradient(135deg, #f56c6c 0%, #dd4c4c 100%);
        }

        // 关闭按钮图标颜色
        :deep(.el-tag__close) {
          color: white;
        }
      }
    }
  }

  .selection-card {
    margin-bottom: var(--spacing-md);
    border-radius: var(--border-radius-lg);
    overflow: hidden;

    :deep(.el-card__header) {
      padding: 14px 20px;
      background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
      border-bottom: 1px solid var(--border-lighter);
    }

    :deep(.el-card__body) {
      padding: var(--spacing-md) var(--spacing-lg);
    }

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .card-title {
        font-size: 18px;
        font-weight: 700;
        color: var(--text-primary);
        display: flex;
        align-items: center;
        gap: 8px;

        &::before {
          content: '';
          width: 4px;
          height: 18px;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          border-radius: 2px;
        }
      }

      .quick-actions {
        display: flex;
        gap: var(--spacing-xs);
      }
    }

    .type-selection {
      display: flex;
      align-items: center;
      gap: var(--spacing-sm);
      margin-bottom: var(--spacing-md);
      padding-bottom: var(--spacing-md);
      border-bottom: 1px dashed var(--border-lighter);

      .type-label {
        font-size: 14px;
        color: var(--text-secondary);
        font-weight: 500;
      }

      .type-btn {
        transition: all 0.2s;

        &:hover {
          transform: translateY(-2px);
        }
      }
    }

    .company-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
      gap: var(--spacing-sm);
      margin-bottom: var(--spacing-md);

      .company-item {
        display: flex;
        align-items: center;
        gap: var(--spacing-sm);
        padding: var(--spacing-md);
        border: 2px solid var(--border-lighter);
        border-radius: var(--border-radius-md);
        cursor: pointer;
        transition: all 0.2s ease;
        background: white;
        position: relative;
        overflow: hidden;

        &::before {
          content: '';
          position: absolute;
          left: 0;
          top: 0;
          bottom: 0;
          width: 4px;
          background: var(--border-lighter);
          transition: background 0.2s ease;
        }

        &:hover {
          border-color: var(--el-color-primary-light-5);
          background: var(--el-color-primary-light-9);
          transform: translateY(-2px);
          box-shadow: var(--shadow-sm);

          &::before {
            background: var(--el-color-primary-light-5);
          }
        }

        &.is-selected {
          border-color: var(--el-color-primary);
          background: var(--el-color-primary-light-9);
          box-shadow: 0 0 0 2px var(--el-color-primary-light-7);

          &::before {
            background: var(--el-color-primary);
          }
        }

        &.is-disabled {
          opacity: 0.5;
          cursor: not-allowed;

          &:hover {
            transform: none;
            border-color: var(--border-lighter);
            background: white;
          }
        }

        .company-checkbox {
          flex-shrink: 0;
          pointer-events: none;

          :deep(.el-checkbox__input.is-disabled .el-checkbox__inner) {
            background-color: var(--border-lighter);
            border-color: var(--border-lighter);
          }
        }

        .company-info {
          flex: 1;
          min-width: 0;
          pointer-events: none;

          .company-name {
            font-size: 14px;
            font-weight: 500;
            color: var(--text-primary);
            margin-bottom: 4px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
          }

          .company-type {
            font-size: 12px;
            font-weight: 500;
            border: none;
            padding: 2px 8px;

            // 景点旅游 - 绿色
            &.type-景点旅游 {
              background: linear-gradient(135deg, #67c23a 0%, #5daf34 100%);
              color: white;
            }

            // 旅行社 - 蓝色
            &.type-旅行社 {
              background: linear-gradient(135deg, #409eff 0%, #337ecc 100%);
              color: white;
            }

            // 文化娱乐 - 橙色
            &.type-文化娱乐 {
              background: linear-gradient(135deg, #e6a23c 0%, #cf8f2b 100%);
              color: white;
            }

            // 酒店餐饮 - 红色
            &.type-酒店餐饮 {
              background: linear-gradient(135deg, #f56c6c 0%, #dd4c4c 100%);
              color: white;
            }

            // 确保标签内文字清晰
            :deep(.el-tag__content) {
              color: white !important;
            }
          }
        }
      }

      .limit-alert {
        margin-top: var(--spacing-md);
      }
    }
  }

  .dimension-card {
    margin-bottom: var(--spacing-md);
    border-radius: var(--border-radius-lg);
    overflow: hidden;

    :deep(.el-card__header) {
      padding: 14px 20px;
      background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
      border-bottom: 1px solid var(--border-lighter);
    }

    :deep(.el-card__body) {
      padding: var(--spacing-md) var(--spacing-lg);
    }

    .card-title {
      font-size: 18px;
      font-weight: 700;
      color: var(--text-primary);
      display: flex;
      align-items: center;
      gap: 8px;

      &::before {
        content: '';
        width: 4px;
        height: 18px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 2px;
      }
    }

    .template-options {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
      gap: var(--spacing-md);

      .template-option {
        display: flex;
        align-items: center;
        gap: var(--spacing-md);
        padding: var(--spacing-md);
        border: 2px solid var(--border-lighter);
        border-radius: var(--border-radius-md);
        cursor: pointer;
        transition: all 0.2s ease;
        position: relative;

        &:hover {
          border-color: var(--el-color-primary-light-5);
          background: var(--el-color-primary-light-9);
          transform: translateY(-2px);
          box-shadow: var(--shadow-sm);
        }

        &.is-active {
          border-color: var(--el-color-primary);
          background: var(--el-color-primary-light-9);
          box-shadow: 0 0 0 2px var(--el-color-primary-light-7);
        }

        .template-icon {
          font-size: 28px;
          flex-shrink: 0;
        }

        .template-content {
          flex: 1;

          .template-name {
            font-size: 15px;
            font-weight: 600;
            color: var(--text-primary);
            margin-bottom: 4px;
          }

          .template-desc {
            font-size: 12px;
            color: var(--text-secondary);
            line-height: 1.4;
          }
        }

        .template-check {
          font-size: 20px;
          color: var(--el-color-primary);
          font-weight: bold;
        }
      }
    }

    // 选中选项的详细说明
    .template-detail {
      margin-top: var(--spacing-lg);
      padding: var(--spacing-md);
      background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
      border: 1px solid var(--el-color-primary-light-7);
      border-radius: var(--border-radius-md);
      animation: slideDown 0.3s ease;

      .detail-header {
        display: flex;
        align-items: center;
        gap: var(--spacing-sm);
        margin-bottom: var(--spacing-md);

        .detail-icon {
          font-size: 24px;
        }

        .detail-title {
          font-size: 16px;
          font-weight: 600;
          color: var(--el-color-primary);
        }
      }

      .detail-content {
        .detail-label {
          font-size: 13px;
          font-weight: 600;
          color: var(--text-secondary);
          margin-bottom: var(--spacing-sm);
        }

        .detail-output {
          font-size: 13px;
          color: var(--text-primary);
          line-height: 1.8;
          white-space: pre-line;
          padding-left: var(--spacing-md);
        }
      }
    }
  }

  .action-area {
    text-align: center;
    padding: var(--spacing-lg) 0;

    .compare-btn {
      padding: 14px 40px;
      font-size: 16px;
      font-weight: 600;
      border-radius: var(--border-radius-lg);
      min-width: 200px;

      .btn-icon {
        font-size: 18px;
      }
    }

    .hint-text {
      display: block;
      margin-top: var(--spacing-sm);
    }
  }
}

// 滑入动画
@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
