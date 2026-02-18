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
  ElSkeleton
} from 'element-plus'
import { ArrowLeft, Download, Document } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import { useCompanyStore } from '@/stores/company'
import { reportApi } from '@/api/report'

const router = useRouter()
const companyStore = useCompanyStore()

const selectedStockCode = ref<string>('')
const loading = ref(false)
const reportData = ref<{ report: string; company?: any } | null>(null)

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
  } catch (error) {
    ElMessage.error('生成报告失败')
  } finally {
    loading.value = false
  }
}

// 导出PDF（简化实现：使用打印功能）
const exportPDF = () => {
  window.print()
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
      <h2 class="page-title">报告生成</h2>
    </div>

    <ElRow :gutter="16">
      <!-- 左侧：选择和操作 -->
      <ElCol :xs="24" :md="8" class="control-col">
        <ElCard class="control-card">
          <template #header>
            <span class="card-title">报告设置</span>
          </template>

          <!-- 公司选择 -->
          <div class="form-item">
            <label class="form-label">选择公司</label>
            <ElSelect
              v-model="selectedStockCode"
              placeholder="请选择公司"
              style="width: 100%"
            >
              <ElOption
                v-for="company in companyStore.companies"
                :key="company.stock_code"
                :label="company.company_name"
                :value="company.stock_code"
              />
            </ElSelect>
          </div>

          <!-- 生成按钮 -->
          <ElButton
            type="primary"
            :icon="Document"
            :loading="loading"
            :disabled="!selectedStockCode"
            @click="generateReport"
            style="width: 100%; margin-top: 16px"
          >
            生成报告
          </ElButton>

          <!-- 导出操作 -->
          <template v-if="reportData">
            <ElDivider />
            <div class="export-actions">
              <div class="action-label">导出操作</div>
              <ElButton
                :icon="Download"
                @click="exportPDF"
                style="width: 100%; margin-bottom: 8px"
              >
                导出 PDF
              </ElButton>
              <ElButton
                @click="copyReport"
                style="width: 100%"
              >
                复制内容
              </ElButton>
            </div>
          </template>
        </ElCard>

        <!-- 使用说明 -->
        <ElCard class="tips-card">
          <template #header>
            <span class="card-title">使用说明</span>
          </template>
          <div class="tips-content">
            <p>1. 选择要生成报告的公司</p>
            <p>2. 点击"生成报告"按钮</p>
            <p>3. 预览报告内容</p>
            <p>4. 导出PDF或复制内容</p>
          </div>
        </ElCard>
      </ElCol>

      <!-- 右侧：报告预览 -->
      <ElCol :xs="24" :md="16" class="preview-col">
        <ElCard class="preview-card">
          <template #header>
            <span class="card-title">报告预览</span>
          </template>

          <!-- 加载状态 -->
          <LoadingSpinner v-if="loading" text="正在生成报告..." />

          <!-- 报告内容 -->
          <div v-else-if="reportData" class="report-content">
            <div class="report-header">
              <h3 class="report-title">
                {{ reportData.company?.company_name || '公司' }}财务分析报告
              </h3>
              <p class="report-subtitle">
                股票代码：{{ reportData.company?.stock_code?.toUpperCase() || '-' }}
              </p>
              <p class="report-date">
                生成时间：{{ new Date().toLocaleString('zh-CN') }}
              </p>
            </div>

            <div class="report-body">
              <pre class="report-text">{{ reportData.report }}</pre>
            </div>
          </div>

          <!-- 空状态 -->
          <ElEmpty
            v-else
            description="请选择公司并生成报告"
            :image-size="120"
          />
        </ElCard>
      </ElCol>
    </ElRow>
  </div>
</template>

<style scoped lang="scss">
.report-view {
  .page-header {
    display: flex;
    align-items: center;
    margin-bottom: var(--spacing-lg);

    .page-title {
      font-size: 20px;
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
  .tips-card,
  .preview-card {
    height: 100%;

    .card-title {
      font-size: 16px;
      font-weight: 600;
      color: var(--text-primary);
    }
  }

  .form-item {
    margin-bottom: var(--spacing-md);

    .form-label {
      display: block;
      font-size: 14px;
      color: var(--text-regular);
      margin-bottom: var(--spacing-sm);
    }
  }

  .export-actions {
    .action-label {
      font-size: 14px;
      color: var(--text-regular);
      margin-bottom: var(--spacing-sm);
    }
  }

  .tips-content {
    p {
      font-size: 14px;
      color: var(--text-regular);
      line-height: 1.8;
      margin: 0 0 8px 0;
    }
  }

  .report-content {
    .report-header {
      text-align: center;
      padding: var(--spacing-lg) 0;
      border-bottom: 2px solid var(--border-lighter);
      margin-bottom: var(--spacing-lg);

      .report-title {
        font-size: 24px;
        font-weight: 700;
        color: var(--text-primary);
        margin: 0 0 var(--spacing-sm) 0;
      }

      .report-subtitle {
        font-size: 16px;
        color: var(--text-regular);
        margin: 0 0 var(--spacing-xs) 0;
      }

      .report-date {
        font-size: 14px;
        color: var(--text-secondary);
        margin: 0;
      }
    }

    .report-body {
      .report-text {
        font-family: 'Microsoft YaHei', sans-serif;
        font-size: 14px;
        line-height: 2;
        color: var(--text-regular);
        white-space: pre-wrap;
        word-break: break-word;
        margin: 0;
      }
    }
  }
}

// 打印样式
@media print {
  .page-header,
  .control-col,
  .el-card__header {
    display: none !important;
  }

  .preview-card {
    box-shadow: none !important;
    border: none !important;
  }

  .report-content {
    .report-header {
      page-break-after: avoid;
    }

    .report-text {
      font-size: 12pt;
    }
  }
}
</style>
