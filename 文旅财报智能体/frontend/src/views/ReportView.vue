<script setup lang="ts">
import { ref, computed } from 'vue'
import {
  ElRow,
  ElCol,
  ElSelect,
  ElOption,
  ElButton,
  ElCard,
  ElEmpty,
  ElMessage,
  ElSkeleton,
  ElRadioGroup,
  ElRadioButton,
  ElCheckbox,
  ElCheckboxGroup,
  ElDivider,
  ElIcon
} from 'element-plus'
import { ArrowLeft, Download, Document, Files, Loading as LoadingIcon } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import { useCompanyStore } from '@/stores/company'
import { reportApi } from '@/api/report'

const router = useRouter()
const companyStore = useCompanyStore()

const selectedStockCode = ref<string>('')
const selectedReportType = ref<'financial' | 'esg'>('financial')
const loading = ref(false)
const reportData = ref<{ report: string; company?: any } | null>(null)
const exporting = ref(false)

// 导出选项
const exportFormats = ref({
  pdf: true,
  excel: true
})

// 当前选中的公司信息
const selectedCompany = computed(() => {
  if (!selectedStockCode.value) return null
  return companyStore.getCompanyByCode(selectedStockCode.value)
})

// 生成报告
const generateReport = async () => {
  if (!selectedStockCode.value) {
    ElMessage.warning('请先选择公司')
    return
  }

  loading.value = true
  reportData.value = null

  try {
    const result = await reportApi.generateReport({ stock_code: selectedStockCode.value })
    reportData.value = result
    ElMessage.success('报告生成成功')
  } catch (error: any) {
    const errorMsg = error?.response?.data?.detail || error?.message || '生成报告失败'
    ElMessage.error(errorMsg)
  } finally {
    loading.value = false
  }
}

// 导出为PDF
const exportPDF = async () => {
  if (!selectedStockCode.value) {
    ElMessage.warning('请先选择公司')
    return
  }

  exporting.value = true

  try {
    if (selectedReportType.value === 'esg') {
      await reportApi.exportESGPDF(selectedStockCode.value)
    } else {
      await reportApi.exportFinancialPDF(selectedStockCode.value)
    }
    ElMessage.success('PDF导出成功')
  } catch (error: any) {
    const errorMsg = error?.response?.data?.detail || error?.message || '导出PDF失败'
    ElMessage.error(errorMsg)
  } finally {
    exporting.value = false
  }
}

// 导出为Excel
const exportExcel = async () => {
  if (!selectedStockCode.value) {
    ElMessage.warning('请先选择公司')
    return
  }

  exporting.value = true

  try {
    if (selectedReportType.value === 'esg') {
      await reportApi.exportESGExcel(selectedStockCode.value)
    } else {
      await reportApi.exportFinancialExcel(selectedStockCode.value)
    }
    ElMessage.success('Excel导出成功')
  } catch (error: any) {
    const errorMsg = error?.response?.data?.detail || error?.message || '导出Excel失败'
    ElMessage.error(errorMsg)
  } finally {
    exporting.value = false
  }
}

// 快速导出（生成后直接导出）
const quickExport = async (format: 'pdf' | 'excel') => {
  if (!selectedStockCode.value) {
    ElMessage.warning('请先选择公司')
    return
  }

  exporting.value = true

  try {
    if (format === 'pdf') {
      await exportPDF()
    } else {
      await exportExcel()
    }
  } finally {
    exporting.value = false
  }
}

// 复制报告内容
const copyReport = async () => {
  if (!reportData.value?.report) return

  try {
    await navigator.clipboard.writeText(reportData.value.report)
    ElMessage.success('已复制到剪贴板')
  } catch (error) {
    ElMessage.error('复制失败')
  }
}

// 打印报告
const printReport = () => {
  window.print()
}

// 返回首页
const goBack = () => {
  router.push('/')
}
</script>

<template>
  <div class="report-view fade-in">
    <!-- 页面头部 -->
    <div class="page-header">
      <ElButton :icon="ArrowLeft" @click="goBack">返回</ElButton>
      <h2 class="page-title">报告生成与导出</h2>
    </div>

    <ElRow :gutter="24">
      <!-- 左侧：控制面板 -->
      <ElCol :xs="24" :md="8" class="control-col">
        <ElCard class="control-card shadow-sm">
          <template #header>
            <div class="card-header">
              <ElIcon><Document /></ElIcon>
              <span class="card-title">报告设置</span>
            </div>
          </template>

          <!-- 报告类型选择 -->
          <div class="form-section">
            <label class="form-label">报告类型</label>
            <ElRadioGroup v-model="selectedReportType" size="large">
              <ElRadioButton value="financial">
                <span class="radio-content">
                  <span class="radio-icon">📊</span>
                  <span class="radio-text">财务分析报告</span>
                </span>
              </ElRadioButton>
              <ElRadioButton value="esg">
                <span class="radio-content">
                  <span class="radio-icon">🌱</span>
                  <span class="radio-text">ESG分析报告</span>
                </span>
              </ElRadioButton>
            </ElRadioGroup>
          </div>

          <!-- 公司选择 -->
          <div class="form-section">
            <label class="form-label">选择公司</label>
            <ElSelect
              v-model="selectedStockCode"
              placeholder="请选择公司"
              style="width: 100%"
              size="large"
            >
              <ElOption
                v-for="company in companyStore.companies"
                :key="company.stock_code"
                :label="company.company_name"
                :value="company.stock_code"
              >
                <span>{{ company.company_name }}</span>
                <span style="color: #909399; font-size: 12px; margin-left: 8px">
                  {{ company.stock_code.toUpperCase() }}
                </span>
              </ElOption>
            </ElSelect>
          </div>

          <!-- 导出选项 -->
          <div class="form-section">
            <label class="form-label">导出格式</label>
            <ElCheckboxGroup v-model="exportFormats">
              <ElCheckbox value="pdf" border>PDF 文档</ElCheckbox>
              <ElCheckbox value="excel" border>Excel 表格</ElCheckbox>
            </ElCheckboxGroup>
          </div>

          <!-- 快速导出按钮 -->
          <div class="form-section">
            <ElButton
              type="primary"
              :icon="Download"
              :loading="exporting"
              :disabled="!selectedStockCode"
              @click="generateReport"
              style="width: 100%"
              size="large"
            >
              生成报告预览
            </ElButton>
          </div>
        </ElCard>

        <!-- 导出操作卡片 -->
        <ElCard class="export-card shadow-sm" v-if="reportData">
          <template #header>
            <div class="card-header">
              <ElIcon><Files /></ElIcon>
              <span class="card-title">导出操作</span>
            </div>
          </template>

          <div class="export-actions">
            <div class="action-description">
              选择要导出的格式，或直接下载
            </div>

            <div class="export-buttons">
              <ElButton
                :icon="Download"
                :loading="exporting"
                :disabled="!exportFormats.pdf"
                @click="exportPDF"
                class="export-button pdf-button"
              >
                <span class="button-icon">📄</span>
                <span class="button-text">导出 PDF</span>
                <span class="button-hint">专业格式，适合打印和存档</span>
              </ElButton>

              <ElButton
                :icon="Download"
                :loading="exporting"
                :disabled="!exportFormats.excel"
                @click="exportExcel"
                class="export-button excel-button"
              >
                <span class="button-icon">📊</span>
                <span class="button-text">导出 Excel</span>
                <span class="button-hint">可编辑，便于数据分析</span>
              </ElButton>
            </div>

          </div>

          <!-- 其他操作 -->
          <ElDivider />

          <div class="other-actions">
            <ElButton
              @click="printReport"
              class="other-button"
            >
              <span class="button-icon">🖨️</span>
              打印报告
            </ElButton>
            <ElButton
              @click="copyReport"
              class="other-button"
            >
              <span class="button-icon">📋</span>
              复制内容
            </ElButton>
          </div>
        </ElCard>

        <!-- 使用说明 -->
        <ElCard class="tips-card shadow-sm">
          <template #header>
            <div class="card-header">
              <span class="card-title">💡 使用说明</span>
            </div>
          </template>

          <div class="tips-content">
            <p><strong>步骤1：</strong>选择报告类型（财务/ESG）和公司</p>
            <p><strong>步骤2：</strong>点击"生成报告预览"查看报告内容</p>
            <p><strong>步骤3：</strong>选择导出格式（PDF/Excel）下载报告</p>
            <p><strong>提示：</strong>PDF格式适合正式场合和打印，Excel格式便于数据分析</p>
          </div>
        </ElCard>
      </ElCol>

      <!-- 右侧：报告预览 -->
      <ElCol :xs="24" :md="16" class="preview-col">
        <ElCard class="preview-card shadow-sm">
          <template #header>
            <div class="card-header">
              <ElIcon><Document /></ElIcon>
              <span class="card-title">报告预览</span>
              <span v-if="reportData" class="report-badge">{{ selectedReportType === 'financial' ? '财务' : 'ESG' }}报告</span>
            </div>
          </template>

          <!-- 加载状态 -->
          <LoadingSpinner v-if="loading" text="正在生成报告..." />

          <!-- 报告内容 -->
          <div v-else-if="reportData" class="report-content-wrapper">
            <div class="report-content">
              <!-- 报告头部 -->
              <div class="report-header">
                <h3 class="report-title">
                  {{ reportData.company?.company_name || '公司' }}
                  {{ selectedReportType === 'financial' ? '财务' : 'ESG' }}分析报告
                </h3>
                <p class="report-subtitle">
                  股票代码：{{ reportData.company?.stock_code?.toUpperCase() || '-' }}
                </p>
                <p class="report-date">
                  生成时间：{{ new Date().toLocaleString('zh-CN') }}
                </p>
              </div>

              <!-- 报告正文 -->
              <div class="report-body">
                <pre class="report-text">{{ reportData.report }}</pre>
              </div>

              <!-- 报告底部 -->
              <div class="report-footer">
                <p class="footer-text">
                  本报告由文旅财报智能体自动生成
                </p>
                <p class="footer-text">
                  数据来源：公开信息披露、交易所公告、企业社会责任报告等
                </p>
                <p class="footer-disclaimer">
                  免责声明：本报告仅供参考，不构成投资建议
                </p>
              </div>
            </div>
          </div>

          <!-- 空状态 -->
          <ElEmpty
            v-else
            description="请选择公司并生成报告"
            :image-size="120"
          >
            <template #description>
              <p style="color: #909399; font-size: 14px;">
                选择左侧公司，点击"生成报告预览"按钮
              </p>
            </template>
          </ElEmpty>
        </ElCard>
      </ElCol>
    </ElRow>
  </div>
</template>

<style scoped lang="scss">
.report-view {
  padding: var(--spacing-xl);

  .page-header {
    display: flex;
    align-items: center;
    margin-bottom: var(--spacing-xl);

    .page-title {
      font-size: 24px;
      font-weight: 600;
      color: var(--text-primary);
      margin: 0 0 0 var(--spacing-md);
    }
  }

  .control-col,
  .preview-col {
    margin-bottom: var(--spacing-md);
  }

  .control-card,
  .export-card,
  .tips-card,
  .preview-card {
    height: 100%;
    transition: box-shadow 0.3s ease;

    &:hover {
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }

    .card-header {
      display: flex;
      align-items: center;
      gap: var(--spacing-xs);

      .card-title {
        font-size: 16px;
        font-weight: 600;
        color: var(--text-primary);
      }

      .report-badge {
        padding: 2px 8px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 500;
      }
    }
  }

  .form-section {
    margin-bottom: var(--spacing-lg);

    .form-label {
      display: block;
      font-size: 14px;
      font-weight: 500;
      color: var(--text-primary);
      margin-bottom: var(--spacing-sm);
    }

    .radio-content {
      display: flex;
      align-items: center;
      gap: var(--spacing-sm);

      .radio-icon {
        font-size: 20px;
      }

      .radio-text {
        font-size: 14px;
        color: var(--text-regular);
      }
    }
  }

  .export-actions {
    .action-description {
      font-size: 14px;
      color: var(--text-secondary);
      margin-bottom: var(--spacing-md);
    }

    .export-buttons {
      display: flex;
      flex-direction: column;
      gap: var(--spacing-sm);

      .export-button {
        height: auto;
        padding: var(--spacing-md);
        display: flex;
        flex-direction: column;
        align-items: flex-start;
        gap: var(--spacing-xs);

        &.pdf-button {
          background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);
          border: none;

          &:hover:not(:disabled) {
            background: linear-gradient(135deg, #d62d2d 0%, #b02424 100%);
          }
        }

        &.excel-button {
          background: linear-gradient(135deg, #27ae60 0%, #229954 100%);
          border: none;

          &:hover:not(:disabled) {
            background: linear-gradient(135deg, #229954 0%, #1e8449 100%);
          }
        }

        .button-icon {
          font-size: 20px;
        }

        .button-text {
          font-size: 14px;
          font-weight: 600;
        }

        .button-hint {
          font-size: 12px;
          color: rgba(255, 255, 255, 0.8);
        }
      }
    }
  }

  .other-actions {
    display: flex;
    gap: var(--spacing-sm);

    .other-button {
      flex: 1;
      height: auto;
      padding: var(--spacing-sm) var(--spacing-md);

      .button-icon {
        margin-right: var(--spacing-xs);
      }
    }
  }

  .tips-content {
    p {
      font-size: 14px;
      color: var(--text-regular);
      line-height: 1.8;
      margin: 0 0 var(--spacing-sm) 0;

      strong {
        color: var(--text-primary);
      }
    }
  }

  .report-content-wrapper {
    background: #fafbfc;
    border-radius: var(--border-radius-lg);
    padding: var(--spacing-lg);
  }

  .report-content {
    background: white;
    border-radius: var(--border-radius-md);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    overflow: hidden;

    .report-header {
      text-align: center;
      padding: var(--spacing-xl) var(--spacing-lg) var(--spacing-md);
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: white;

      .report-title {
        font-size: 20px;
        font-weight: 700;
        margin: 0 0 var(--spacing-xs) 0;
      }

      .report-subtitle {
        font-size: 14px;
        opacity: 0.9;
        margin: 0 0 var(--spacing-xs) 0;
      }

      .report-date {
        font-size: 12px;
        opacity: 0.8;
        margin: 0;
      }
    }

    .report-body {
      padding: var(--spacing-lg);

      .report-text {
        font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
        font-size: 14px;
        line-height: 2;
        color: var(--text-regular);
        white-space: pre-wrap;
        word-break: break-word;
        margin: 0;
      }
    }

    .report-footer {
      padding: var(--spacing-md) var(--spacing-lg);
      background: #f8f9fa;
      border-top: 1px solid var(--border-lighter);

      .footer-text {
        font-size: 12px;
        color: var(--text-secondary);
        margin: 0 0 var(--spacing-xs) 0;
      }

      .footer-disclaimer {
        font-size: 11px;
        color: var(--text-placeholder);
        margin: 0;
        font-style: italic;
      }
    }
  }
}

// 打印样式
@media print {
  .page-header,
  .control-col,
  .el-card__header,
  .export-card,
  .tips-card {
    display: none !important;
  }

  .preview-card {
    box-shadow: none !important;
    border: none !important;
    margin: 0 !important;
  }

  .report-content {
    box-shadow: none !important;
    border: 1px solid #ddd !important;
  }
}
</style>
