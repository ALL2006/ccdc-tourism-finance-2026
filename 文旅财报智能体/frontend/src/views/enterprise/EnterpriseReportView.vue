<script setup lang="ts">
import { ref, onMounted, watch, computed } from 'vue'
import {
  ElRow,
  ElCol,
  ElCard,
  ElCheckbox,
  ElCheckboxGroup,
  ElButton,
  ElEmpty,
  ElLoading,
  ElMessage,
  ElDivider,
  ElTag,
  ElProgress,
  ElCollapse,
  ElCollapseItem,
  ElDescriptions,
  ElDescriptionsItem,
  ElAlert
} from 'element-plus'
import {
  Document,
  Download,
  Printer,
  DataAnalysis,
  TrendCharts,
  Warning,
  CircleCheck,
  Timer,
  Coin,
  Tickets
} from '@element-plus/icons-vue'
import { useEnterpriseStore } from '@/stores/enterprise'
import { useCompanyStore } from '@/stores/company'
import { reportApi } from '@/api/report'
import apiClient from '@/api'
import { renderMarkdown, getMarkdownStyles } from '@/utils/markdown'

const store = useEnterpriseStore()
const companyStore = useCompanyStore()

// 报告模块选项
const reportModules = ref([
  { id: 'company_info', label: '企业基本信息', description: '包含公司名称、股票代码、行业分类等基础信息', required: true },
  { id: 'health_overview', label: '健康度评估', description: '财务健康度评分、评级及历史趋势' },
  { id: 'financial_analysis', label: '财务深度分析', description: '盈利能力、偿债能力、运营能力、成长能力四维度分析' },
  { id: 'risk_assessment', label: '风险评估报告', description: '风险等级、风险点详情及风险预警' },
  { id: 'esg_evaluation', label: 'ESG可持续发展', description: '环境、社会、治理三维度评估' },
  { id: 'industry_comparison', label: '行业对标分析', description: '与行业平均水平的对比分析' },
  { id: 'ai_insights', label: 'AI智能洞察', description: '基于AI的深度分析和战略建议' },
  { id: 'development_suggestions', label: '发展建议', description: '针对企业的定制化发展建议' }
])

// 选中的模块
const selectedModules = ref<string[]>(['company_info', 'health_overview', 'financial_analysis', 'risk_assessment', 'ai_insights'])

// AI分析内容
const aiAnalysis = ref<string>('')
const aiLoading = ref(false)

// 导出状态
const exporting = ref({
  pdf: false,
  excel: false,
  html: false
})

// 加载AI分析
const loadAIAnalysis = async () => {
  if (!store.selectedCompanyCode || !selectedModules.value.includes('ai_insights')) return

  aiLoading.value = true
  try {
    const response = await apiClient.post('/report/ai-insights', {
      stock_code: store.selectedCompanyCode,
      modules: selectedModules.value
    }) as any
    aiAnalysis.value = response.insights || ''
  } catch (error: any) {
    console.error('加载AI分析失败:', error)
    // 优雅处理错误，不影响页面显示
    if (error.response?.status === 404) {
      aiAnalysis.value = generateLocalInsights()
    } else {
      aiAnalysis.value = 'AI分析服务暂时不可用，请稍后再试。'
    }
  } finally {
    aiLoading.value = false
  }
}

// 生成本地分析内容（当API不可用时的降级方案）
const generateLocalInsights = () => {
  const companyName = companyStore.getCompanyByCode(store.selectedCompanyCode)?.company_name || '该企业'
  const stats = store.companyStats

  if (!stats) return '请先选择企业以获取分析报告。'

  let insights = `## ${companyName} 智能分析报告\n\n`

  // 健康度分析
  insights += `### 一、财务健康评估\n`
  if (stats.healthScore >= 80) {
    insights += `企业当前财务状况健康，健康度评分 ${stats.healthScore.toFixed(1)} 分，属于优秀水平。各项财务指标表现良好，具备较强的抗风险能力。\n\n`
  } else if (stats.healthScore >= 60) {
    insights += `企业财务状况一般，健康度评分 ${stats.healthScore.toFixed(1)} 分。部分指标需要关注，建议加强财务管理。\n\n`
  } else {
    insights += `企业财务状况需要重点关注，健康度评分 ${stats.healthScore.toFixed(1)} 分。存在多项风险指标，建议尽快采取改善措施。\n\n`
  }

  // 风险分析
  insights += `### 二、风险预警\n`
  if (stats.riskLevel === 'high') {
    insights += `当前风险等级为**高风险**，识别到 ${stats.riskCount} 项风险指标。建议重点关注现金流管理和债务结构优化。\n\n`
  } else if (stats.riskLevel === 'medium') {
    insights += `当前风险等级为**中等风险**，识别到 ${stats.riskCount} 项风险指标。建议持续监控相关指标变化。\n\n`
  } else {
    insights += `当前风险等级为**低风险**，各项风险指标处于较低水平，整体风险可控。\n\n`
  }

  // 发展建议
  insights += `### 三、战略建议\n`
  insights += `1. 持续优化主营业务结构，提升核心盈利能力\n`
  insights += `2. 加强成本管控，提高运营效率\n`
  insights += `3. 关注行业政策变化，把握发展机遇\n`
  insights += `4. 完善风险管理体系，建立预警机制\n`

  return insights
}

// 监听企业变化和模块变化
watch([() => store.selectedCompanyCode, selectedModules], () => {
  if (store.selectedCompanyCode && selectedModules.value.includes('ai_insights')) {
    loadAIAnalysis()
  }
}, { deep: true })

onMounted(() => {
  if (!store.selectedCompanyCode) {
    store.init()
  } else if (selectedModules.value.includes('ai_insights')) {
    loadAIAnalysis()
  }
})

// 全选/取消全选
const selectAll = () => {
  selectedModules.value = reportModules.value.map(m => m.id)
}

const deselectAll = () => {
  selectedModules.value = ['company_info']
}

// 渲染后的AI分析内容（Markdown转HTML）
const renderedAIAnalysis = computed(() => {
  return renderMarkdown(aiAnalysis.value)
})

// Markdown样式
const markdownStyles = getMarkdownStyles()

// 导出PDF报告
const exportPDF = async () => {
  if (!store.selectedCompanyCode) {
    ElMessage.warning('请先选择企业')
    return
  }

  exporting.value.pdf = true
  const loading = ElLoading.service({
    lock: true,
    text: '正在生成PDF报告...',
    background: 'rgba(255, 255, 255, 0.7)'
  })

  try {
    const companyName = companyStore.getCompanyByCode(store.selectedCompanyCode)?.company_name || '公司'
    const date = new Date().toISOString().split('T')[0]

    await reportApi.exportFinancialPDF(
      store.selectedCompanyCode,
      `${companyName}_诊断报告_${date}.pdf`
    )

    ElMessage.success({
      message: `${companyName}诊断报告已生成`,
      duration: 2000,
      showClose: true
    })
  } catch (error: any) {
    console.error('导出PDF失败:', error)
    ElMessage.error(error.response?.data?.detail || '报告生成失败，请稍后重试')
  } finally {
    loading.close()
    exporting.value.pdf = false
  }
}

// 导出Excel报告
const exportExcel = async () => {
  if (!store.selectedCompanyCode) {
    ElMessage.warning('请先选择企业')
    return
  }

  exporting.value.excel = true
  const loading = ElLoading.service({
    lock: true,
    text: '正在生成Excel报告...',
    background: 'rgba(255, 255, 255, 0.7)'
  })

  try {
    const companyName = companyStore.getCompanyByCode(store.selectedCompanyCode)?.company_name || '公司'
    const date = new Date().toISOString().split('T')[0]

    await reportApi.exportFinancialExcel(
      store.selectedCompanyCode,
      `${companyName}_财务数据_${date}.xlsx`
    )

    ElMessage.success(`${companyName}财务数据已导出`)
  } catch (error: any) {
    console.error('导出Excel失败:', error)
    ElMessage.error(error.response?.data?.detail || '导出失败，请稍后重试')
  } finally {
    loading.close()
    exporting.value.excel = false
  }
}

// 导出完整诊断报告（包含AI分析）
const exportFullReport = async () => {
  if (!store.selectedCompanyCode) {
    ElMessage.warning('请先选择企业')
    return
  }

  if (selectedModules.value.length < 2) {
    ElMessage.warning('请至少选择一个分析模块')
    return
  }

  exporting.value.html = true
  const loading = ElLoading.service({
    lock: true,
    text: '正在生成完整诊断报告...',
    background: 'rgba(255, 255, 255, 0.7)'
  })

  try {
    const companyName = companyStore.getCompanyByCode(store.selectedCompanyCode)?.company_name || '公司'
    const date = new Date().toISOString().split('T')[0]

    // 调用新的完整报告导出API
    const response = await apiClient.post('/report/export/full', {
      stock_code: store.selectedCompanyCode,
      modules: selectedModules.value,
      include_ai: selectedModules.value.includes('ai_insights')
    }, { responseType: 'blob' }) as any

    // 下载文件
    const url = window.URL.createObjectURL(response)
    const link = document.createElement('a')
    link.href = url
    link.download = `${companyName}_完整诊断报告_${date}.pdf`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)

    ElMessage.success({
      message: `${companyName}完整诊断报告已生成`,
      duration: 2000,
      showClose: true
    })
  } catch (error: any) {
    console.error('导出完整报告失败:', error)
    ElMessage.error(error.response?.data?.detail || '报告生成失败，请稍后重试')
  } finally {
    loading.close()
    exporting.value.html = false
  }
}

// 打印报告
const printReport = () => {
  window.print()
}
</script>

<template>
  <div class="enterprise-report">
    <template v-if="!store.selectedCompanyCode">
      <el-empty description="请先在导航栏选择要分析的企业">
        <el-button type="primary" @click="store.init()">开始分析</el-button>
      </el-empty>
    </template>

    <template v-else-if="store.loading">
      <div class="loading-container">
        <el-progress type="circle" :percentage="75" :indeterminate="true" />
        <p>正在加载企业数据...</p>
      </div>
    </template>

    <template v-else>
      <!-- 页面标题 -->
      <div class="report-header">
        <div class="header-content">
          <h2 class="page-title">
            <el-icon><Document /></el-icon>
            导出诊断报告
          </h2>
          <p class="page-subtitle">自定义报告内容，一键生成专业企业诊断报告</p>
        </div>
        <div class="header-actions">
          <el-tag type="info" size="large">
            {{ companyStore.getCompanyByCode(store.selectedCompanyCode)?.company_name }}
          </el-tag>
        </div>
      </div>

      <el-row :gutter="20">
        <!-- 左侧：模块选择 -->
        <el-col :xs="24" :md="8">
          <el-card class="module-card">
            <template #header>
              <div class="card-header">
                <span>选择报告内容</span>
                <div class="header-buttons">
                  <el-button link type="primary" @click="selectAll">全选</el-button>
                  <el-button link @click="deselectAll">清空</el-button>
                </div>
              </div>
            </template>

            <el-checkbox-group v-model="selectedModules" class="module-list">
              <div
                v-for="module in reportModules"
                :key="module.id"
                class="module-item"
                :class="{ required: module.required, selected: selectedModules.includes(module.id) }"
              >
                <el-checkbox
                  :label="module.id"
                  :disabled="!!module.required"
                >
                  <div class="module-info">
                    <span class="module-label">
                      {{ module.label }}
                      <el-tag v-if="module.required" size="small" type="info">必选</el-tag>
                    </span>
                    <span class="module-desc">{{ module.description }}</span>
                  </div>
                </el-checkbox>
              </div>
            </el-checkbox-group>

            <el-divider />

            <div class="selected-count">
              已选择 <strong>{{ selectedModules.length }}</strong> 个模块
            </div>
          </el-card>

          <!-- 导出按钮 -->
          <el-card class="export-card">
            <div class="export-buttons">
              <el-button
                type="primary"
                size="large"
                @click="exportFullReport"
                :loading="exporting.html"
                :disabled="selectedModules.length < 2"
                class="export-btn primary"
              >
                <el-icon><Download /></el-icon>
                <span>生成完整报告</span>
              </el-button>

              <div class="export-row">
                <el-button
                  size="default"
                  @click="exportPDF"
                  :loading="exporting.pdf"
                >
                  <el-icon><Document /></el-icon>
                  快速PDF
                </el-button>

                <el-button
                  size="default"
                  @click="exportExcel"
                  :loading="exporting.excel"
                >
                  <el-icon><Tickets /></el-icon>
                  财务Excel
                </el-button>
              </div>
            </div>

            <div class="export-tips">
              <el-alert
                title="报告说明"
                type="info"
                :closable="false"
                show-icon
              >
                <template #default>
                  完整报告包含AI智能分析，生成时间约30秒。快速PDF仅包含基础财务分析。
                </template>
              </el-alert>
            </div>
          </el-card>
        </el-col>

        <!-- 右侧：报告预览 -->
        <el-col :xs="24" :md="16">
          <el-card class="preview-card">
            <template #header>
              <div class="card-header">
                <span>报告内容预览</span>
                <el-button link @click="printReport" :icon="Printer">打印</el-button>
              </div>
            </template>

            <div class="report-preview">
              <!-- 企业基本信息 -->
              <div class="preview-section" v-if="selectedModules.includes('company_info')">
                <h3 class="section-title">
                  <el-icon><CircleCheck /></el-icon>
                  企业基本信息
                </h3>
                <el-descriptions :column="2" border>
                  <el-descriptions-item label="公司名称">
                    {{ store.companyData?.company?.company_name || '-' }}
                  </el-descriptions-item>
                  <el-descriptions-item label="股票代码">
                    {{ store.selectedCompanyCode }}
                  </el-descriptions-item>
                  <el-descriptions-item label="行业分类">
                    {{ store.companyData?.company?.industry || '景点旅游' }}
                  </el-descriptions-item>
                  <el-descriptions-item label="报告日期">
                    {{ new Date().toLocaleDateString('zh-CN') }}
                  </el-descriptions-item>
                </el-descriptions>
              </div>

              <!-- 健康度评估 -->
              <div class="preview-section" v-if="selectedModules.includes('health_overview')">
                <h3 class="section-title">
                  <el-icon><TrendCharts /></el-icon>
                  健康度评估
                </h3>
                <div class="health-overview">
                  <div class="health-score">
                    <span class="score-label">健康度评分</span>
                    <span class="score-value" :class="store.companyStats?.healthLevel">
                      {{ (store.companyStats?.healthScore || 0).toFixed(1) }}
                    </span>
                    <el-tag
                      :type="store.companyStats?.healthLevel === 'good' ? 'success' : store.companyStats?.healthLevel === 'warning' ? 'warning' : 'danger'"
                      size="large"
                    >
                      {{ store.companyStats?.healthLevel === 'good' ? '健康' : store.companyStats?.healthLevel === 'warning' ? '一般' : '需关注' }}
                    </el-tag>
                  </div>
                  <div class="health-desc">
                    基于盈利能力、偿债能力、运营能力、成长能力四大维度综合评估
                  </div>
                </div>
              </div>

              <!-- 财务深度分析 -->
              <div class="preview-section" v-if="selectedModules.includes('financial_analysis')">
                <h3 class="section-title">
                  <el-icon><Coin /></el-icon>
                  财务深度分析
                </h3>
                <el-collapse accordion>
                  <el-collapse-item title="盈利能力分析" name="profit">
                    <div class="analysis-content">
                      <el-descriptions :column="2" size="small" border>
                        <el-descriptions-item label="ROE（净资产收益率）">
                          {{ (store.companyStats?.roe || 0).toFixed(2) }}%
                        </el-descriptions-item>
                        <el-descriptions-item label="ROA（总资产收益率）">
                          {{ (store.companyStats?.roa || 0).toFixed(2) }}%
                        </el-descriptions-item>
                        <el-descriptions-item label="营业收入">
                          {{ (store.companyStats?.revenue || 0).toFixed(2) }} 元
                        </el-descriptions-item>
                        <el-descriptions-item label="净利润">
                          {{ (store.companyStats?.netProfit || 0).toFixed(2) }} 元
                        </el-descriptions-item>
                      </el-descriptions>
                    </div>
                  </el-collapse-item>
                  <el-collapse-item title="偿债能力分析" name="solvency">
                    <div class="analysis-content">
                      <el-descriptions :column="2" size="small" border>
                        <el-descriptions-item label="资产负债率">
                          {{ (store.companyStats?.debtRatio || 0).toFixed(2) }}%
                        </el-descriptions-item>
                        <el-descriptions-item label="流动比率">
                          {{ (store.companyStats?.currentRatio || 0).toFixed(2) }}
                        </el-descriptions-item>
                      </el-descriptions>
                    </div>
                  </el-collapse-item>
                  <el-collapse-item title="成长能力分析" name="growth">
                    <div class="analysis-content">
                      <el-descriptions :column="2" size="small" border>
                        <el-descriptions-item label="营收增长率">
                          <el-tag :type="(store.companyStats?.revenueGrowth || 0) > 0 ? 'success' : 'danger'" size="small">
                            {{ (store.companyStats?.revenueGrowth || 0).toFixed(2) }}%
                          </el-tag>
                        </el-descriptions-item>
                      </el-descriptions>
                    </div>
                  </el-collapse-item>
                </el-collapse>
              </div>

              <!-- 风险评估 -->
              <div class="preview-section" v-if="selectedModules.includes('risk_assessment')">
                <h3 class="section-title warning">
                  <el-icon><Warning /></el-icon>
                  风险评估报告
                </h3>
                <div class="risk-overview">
                  <div class="risk-level">
                    <span class="risk-label">风险等级</span>
                    <el-tag
                      :type="store.companyStats?.riskLevel === 'high' ? 'danger' : store.companyStats?.riskLevel === 'medium' ? 'warning' : 'success'"
                      size="large"
                    >
                      {{ store.companyStats?.riskLevel === 'high' ? '高风险' : store.companyStats?.riskLevel === 'medium' ? '中风险' : '低风险' }}
                    </el-tag>
                  </div>
                  <div class="risk-count">
                    识别到 <strong>{{ store.companyStats?.riskCount || 0 }}</strong> 项风险指标
                  </div>
                </div>
              </div>

              <!-- ESG评估 -->
              <div class="preview-section" v-if="selectedModules.includes('esg_evaluation') && store.esgData">
                <h3 class="section-title">
                  <el-icon><DataAnalysis /></el-icon>
                  ESG可持续发展评估
                </h3>
                <div class="esg-overview">
                  <div class="esg-score">
                    <span class="score-label">ESG总分</span>
                    <span class="score-value">{{ store.esgData.total_score?.toFixed(1) || '-' }}</span>
                  </div>
                  <el-row :gutter="16" class="esg-details">
                    <el-col :span="8">
                      <div class="esg-item environmental">
                        <span class="label">环境(E)</span>
                        <span class="value">{{ store.esgData.environmental_score?.toFixed(1) || '-' }}</span>
                      </div>
                    </el-col>
                    <el-col :span="8">
                      <div class="esg-item social">
                        <span class="label">社会(S)</span>
                        <span class="value">{{ store.esgData.social_score?.toFixed(1) || '-' }}</span>
                      </div>
                    </el-col>
                    <el-col :span="8">
                      <div class="esg-item governance">
                        <span class="label">治理(G)</span>
                        <span class="value">{{ store.esgData.governance_score?.toFixed(1) || '-' }}</span>
                      </div>
                    </el-col>
                  </el-row>
                </div>
              </div>

              <!-- AI智能洞察 -->
              <div class="preview-section ai-section" v-if="selectedModules.includes('ai_insights')">
                <h3 class="section-title ai">
                  <el-icon><Timer /></el-icon>
                  AI智能洞察
                  <el-tag v-if="aiLoading" type="info" size="small">分析中...</el-tag>
                </h3>
                <div class="ai-content" v-loading="aiLoading">
                  <template v-if="aiAnalysis">
                    <div class="ai-analysis-text markdown-body" v-html="renderedAIAnalysis"></div>
                  </template>
                  <template v-else-if="!aiLoading">
                    <el-empty description="AI分析内容将在选择模块后自动生成" :image-size="60" />
                  </template>
                </div>
              </div>

              <!-- 发展建议 -->
              <div class="preview-section" v-if="selectedModules.includes('development_suggestions')">
                <h3 class="section-title">
                  <el-icon><TrendCharts /></el-icon>
                  发展建议
                </h3>
                <div class="suggestions-content">
                  <el-alert
                    v-if="store.companyStats?.healthScore >= 80"
                    title="维持优势，持续增长"
                    type="success"
                    :closable="false"
                    show-icon
                    class="suggestion-alert"
                  >
                    企业财务状况健康，建议保持现有战略方向，同时探索新的增长点。
                  </el-alert>
                  <el-alert
                    v-if="store.companyStats?.riskLevel === 'high'"
                    title="风险管控优先"
                    type="warning"
                    :closable="false"
                    show-icon
                    class="suggestion-alert"
                  >
                    当前风险较高，建议优先进行风险评估和控制，优化债务结构。
                  </el-alert>
                  <el-alert
                    v-if="(store.companyStats?.revenueGrowth || 0) < 10"
                    title="寻求增长突破"
                    type="info"
                    :closable="false"
                    show-icon
                    class="suggestion-alert"
                  >
                    营收增长放缓，建议开拓新市场、优化产品结构或寻求战略合作。
                  </el-alert>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </template>
  </div>
</template>

<style scoped lang="scss">
.enterprise-report {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-height: 0;
}

.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 400px;
  gap: 16px;

  p {
    color: #909399;
    margin: 0;
  }
}

.report-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 16px 0;

  .page-title {
    margin: 0;
    font-size: 24px;
    font-weight: 600;
    color: #303133;
    display: flex;
    align-items: center;
    gap: 8px;

    .el-icon {
      color: #11998e;
    }
  }

  .page-subtitle {
    margin: 4px 0 0;
    font-size: 14px;
    color: #909399;
  }
}

.module-card {
  margin-bottom: 16px;

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 16px;
    font-weight: 600;
  }

  .module-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .module-item {
    padding: 12px;
    border-radius: 8px;
    border: 1px solid #ebeef5;
    transition: all 0.3s ease;

    &:hover {
      border-color: #11998e;
      background: rgba(17, 153, 142, 0.02);
    }

    &.selected {
      border-color: #11998e;
      background: rgba(17, 153, 142, 0.05);
    }

    &.required {
      background: #f5f7fa;
    }

    .module-info {
      display: flex;
      flex-direction: column;
      gap: 4px;

      .module-label {
        font-weight: 500;
        color: #303133;
        display: flex;
        align-items: center;
        gap: 8px;
      }

      .module-desc {
        font-size: 12px;
        color: #909399;
      }
    }
  }

  .selected-count {
    text-align: center;
    color: #606266;
    font-size: 14px;
  }
}

.export-card {
  .export-buttons {
    display: flex;
    flex-direction: column;
    gap: 12px;

    .export-btn.primary {
      height: 56px;
      font-size: 16px;
      font-weight: 600;
      border-radius: 12px;
      background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
      border: none;

      &:hover:not(:disabled) {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(17, 153, 142, 0.35);
      }
    }

    .export-row {
      display: flex;
      gap: 12px;

      .el-button {
        flex: 1;
      }
    }
  }

  .export-tips {
    margin-top: 16px;
  }
}

.preview-card {
  height: calc(100% - 32px);

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 16px;
    font-weight: 600;
  }
}

.report-preview {
  .preview-section {
    margin-bottom: 24px;
    padding: 20px;
    background: #f9fafc;
    border-radius: 12px;
    border: 1px solid #ebeef5;

    .section-title {
      display: flex;
      align-items: center;
      gap: 8px;
      margin: 0 0 16px;
      font-size: 18px;
      font-weight: 600;
      color: #303133;

      .el-icon {
        color: #11998e;
      }

      &.warning .el-icon {
        color: #e6a23c;
      }

      &.ai .el-icon {
        color: #409eff;
      }
    }
  }

  .health-overview {
    .health-score {
      display: flex;
      align-items: center;
      gap: 16px;
      margin-bottom: 12px;

      .score-label {
        font-size: 14px;
        color: #606266;
      }

      .score-value {
        font-size: 36px;
        font-weight: 700;

        &.good { color: #67c23a; }
        &.warning { color: #e6a23c; }
        &.danger, &.unknown { color: #f56c6c; }
      }
    }

    .health-desc {
      font-size: 13px;
      color: #909399;
    }
  }

  .risk-overview {
    .risk-level {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 12px;

      .risk-label {
        font-size: 14px;
        color: #606266;
      }
    }

    .risk-count {
      font-size: 14px;
      color: #606266;
    }
  }

  .esg-overview {
    .esg-score {
      display: flex;
      align-items: center;
      gap: 16px;
      margin-bottom: 16px;

      .score-label {
        font-size: 14px;
        color: #606266;
      }

      .score-value {
        font-size: 32px;
        font-weight: 700;
        color: #11998e;
      }
    }

    .esg-details {
      .esg-item {
        text-align: center;
        padding: 12px;
        border-radius: 8px;
        background: #fff;

        &.environmental { border-left: 3px solid #67c23a; }
        &.social { border-left: 3px solid #409eff; }
        &.governance { border-left: 3px solid #e6a23c; }

        .label {
          display: block;
          font-size: 13px;
          color: #909399;
          margin-bottom: 4px;
        }

        .value {
          font-size: 20px;
          font-weight: 600;
          color: #303133;
        }
      }
    }
  }

  .ai-section {
    background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
    border-color: #bae6fd;

    .ai-content {
      min-height: 100px;

      .ai-analysis-text {
        line-height: 1.8;
        color: #303133;

        /* Markdown 样式 */
        :deep(.md-h1) {
          font-size: 22px;
          font-weight: 700;
          color: #1a1a1a;
          margin: 16px 0 12px 0;
          padding-bottom: 8px;
          border-bottom: 2px solid #409eff;
        }

        :deep(.md-h2) {
          font-size: 18px;
          font-weight: 600;
          color: #303133;
          margin: 14px 0 10px 0;
          padding-left: 10px;
          border-left: 4px solid #67c23a;
        }

        :deep(.md-h3) {
          font-size: 16px;
          font-weight: 600;
          color: #303133;
          margin: 12px 0 8px 0;
        }

        :deep(.md-h4) {
          font-size: 15px;
          font-weight: 500;
          color: #606266;
          margin: 10px 0 6px 0;
        }

        :deep(.md-p) {
          font-size: 14px;
          line-height: 1.8;
          color: #303133;
          margin: 8px 0;
        }

        :deep(.md-strong) {
          font-weight: 600;
          color: #1a1a1a;
        }

        :deep(.md-em) {
          font-style: italic;
          color: #606266;
        }

        :deep(.md-ul),
        :deep(.md-ol) {
          margin: 10px 0;
          padding-left: 24px;
        }

        :deep(.md-li),
        :deep(.md-li-ol) {
          font-size: 14px;
          line-height: 1.8;
          color: #303133;
          margin: 4px 0;
        }
      }
    }
  }

  .suggestions-content {
    display: flex;
    flex-direction: column;
    gap: 12px;

    .suggestion-alert {
      border-radius: 8px;
    }
  }
}

@media print {
  .export-card,
  .module-card,
  .report-header .header-actions {
    display: none !important;
  }

  .preview-card {
    box-shadow: none !important;
    border: none !important;
  }
}

@media (max-width: 768px) {
  .report-header {
    flex-direction: column;
    gap: 12px;
  }

  .module-card .module-item {
    padding: 8px;
  }
}
</style>
