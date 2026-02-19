<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElRow, ElCol, ElCard, ElForm, ElFormItem, ElSlider, ElSelect, ElButton, ElTabs, ElTabPane, ElEmpty, ElMessage, ElAlert } from 'element-plus'
import { useRouter } from 'vue-router'
import CompanyCardEnhanced from '@/components/CompanyCardEnhanced.vue'
import ComparisonView from '@/components/ComparisonView.vue'
import ComparisonTable from '@/components/ComparisonTable.vue'
import ComparisonAIAnalysis from '@/components/ComparisonAIAnalysis.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import { useCompanyStore } from '@/stores/company'
import { analysisApi } from '@/api/analysis'
import { getCompanyDetail } from '@/data/company-details'
import apiClient from '@/api'

const router = useRouter()
const companyStore = useCompanyStore()

// 筛选表单
const filterForm = ref({
  minHealthScore: 0,
  revenueRange: '',
  growthRateRange: ''
})

// 当前激活的标签页
const activeTab = ref('companies')

// 加载状态
const loading = ref(false)

// 公司数据（带健康度）
const companiesData = ref<Array<{
  company: typeof companyStore.companies[number]
  healthScore?: number
  healthLevel?: string
  revenue?: number
  revenueGrowth?: number
  netProfit?: number
  roe?: number
}>>([])

// 过滤后的公司
const filteredCompanies = computed(() => {
  return companiesData.value.filter(item => {
    // 健康度筛选
    if (filterForm.value.minHealthScore > 0 && item.healthScore !== undefined) {
      if (item.healthScore < filterForm.value.minHealthScore) {
        return false
      }
    }
    // 营收规模筛选（单位：亿元）
    if (filterForm.value.revenueRange) {
      const revenue = item.revenue || 0
      const revenueInYi = revenue / 100000000  // 转换为亿元
      if (filterForm.value.revenueRange === '0-5' && (revenueInYi < 0 || revenueInYi > 5)) return false
      if (filterForm.value.revenueRange === '5-10' && (revenueInYi <= 5 || revenueInYi > 10)) return false
      if (filterForm.value.revenueRange === '10-20' && (revenueInYi <= 10 || revenueInYi > 20)) return false
      if (filterForm.value.revenueRange === '20-50' && (revenueInYi <= 20 || revenueInYi > 50)) return false
      if (filterForm.value.revenueRange === '50-100' && (revenueInYi <= 50 || revenueInYi > 100)) return false
      if (filterForm.value.revenueRange === '100+' && revenueInYi <= 100) return false
    }
    // 增长率筛选
    if (filterForm.value.growthRateRange) {
      const growth = item.revenueGrowth || 0
      if (filterForm.value.growthRateRange === 'positive' && growth <= 0) return false
      if (filterForm.value.growthRateRange === 'high' && growth <= 20) return false
    }
    return true
  })
})

// 加载所有公司的健康度数据
const loadCompaniesData = async () => {
  loading.value = true
  try {
    const promises = companyStore.companies.map(async (company) => {
      try {
        const result = await analysisApi.getFullAnalysis({ stock_code: company.stock_code })
        return {
          company,
          healthScore: result.financial.health_score,
          healthLevel: result.financial.health_level,
          revenue: result.financial.profitability?.revenue || 0,
          revenueGrowth: result.financial.growth?.revenue_growth || 0,
          netProfit: result.financial.profitability?.net_margin ? (result.financial.profitability.revenue * result.financial.profitability.net_margin / 100) : 0,
          roe: result.financial.profitability?.roe
        }
      } catch (error) {
        // 如果单个公司加载失败，返回不带健康度数据
        return { company }
      }
    })

    companiesData.value = await Promise.all(promises)
  } catch (error) {
    ElMessage.error('加载公司数据失败')
  } finally {
    loading.value = false
  }
}

// 应用筛选
const applyFilter = () => {
  activeTab.value = 'companies'
}

// 重置筛选
const resetFilter = () => {
  filterForm.value = {
    minHealthScore: 0,
    revenueRange: '',
    growthRateRange: ''
  }
}

// 快速查询示例
const quickQueries = [
  { title: '哪家公司健康度最高？', question: '哪一家文旅公司的健康度评分最高？' },
  { title: '营收增长率对比', question: '对比所有公司的营收增长率' },
  { title: '高风险公司预警', question: '有哪些公司存在较高风险？' },
  { title: '投资价值分析', question: '从投资角度分析哪家公司最有价值' },
  { title: '行业龙头对比', question: '对比行业龙头企业的各项指标' },
  { title: 'ESG评分排名', question: '按ESG评分对公司进行排名' }
]

// 跳转到运营评估页面
const goToAnalysis = (stockCode: string) => {
  router.push({
    path: '/analysis',
    query: { company: stockCode }
  })
}

// 跳转到智能问答
const goToChat = (question: string) => {
  router.push({
    path: '/chat',
    query: { q: question }
  })
}

// 对比功能状态
const comparisonState = ref({
  isActive: false,
  loading: false,
  data: null as any,
  aiAnalysis: null as string | null,
  insights: null as string[] | null,
  error: null as string | null  // 新增：错误状态
})

// 开始对比
const startComparison = async (params: { stockCodes: string[]; template: string }) => {
  comparisonState.value.isActive = true
  comparisonState.value.loading = true
  comparisonState.value.error = null  // 重置错误状态

  try {
    // 先获取对比数据
    const dataResponse = await apiClient.post('/comparison/data', {
      stock_codes: params.stockCodes
    })

    comparisonState.value.data = dataResponse.comparison_table

    // 异步获取AI分析
    if (params.stockCodes.length >= 2) {
      apiClient.post('/comparison/ai-analysis', {
        stock_codes: params.stockCodes,
        template: params.template
      }).then((aiResponse: any) => {
        if (aiResponse.success === false && aiResponse.ai_analysis) {
          // 后端返回了降级分析或错误消息
          const isError = aiResponse.ai_analysis.includes('失败') ||
                         aiResponse.ai_analysis.includes('错误') ||
                         aiResponse.ai_analysis.includes('配置') ||
                         aiResponse.ai_analysis.includes('配额')
          comparisonState.value.aiAnalysis = aiResponse.ai_analysis
          comparisonState.value.error = isError ? aiResponse.ai_analysis : null
        } else {
          comparisonState.value.aiAnalysis = aiResponse.ai_analysis
          comparisonState.value.error = null
        }
        comparisonState.value.insights = aiResponse.insights
      }).catch((err: any) => {
        console.error('AI分析失败:', err)
        comparisonState.value.error = 'AI分析服务暂时不可用，请稍后重试。可以先查看上方对比表格。'
        comparisonState.value.aiAnalysis = null
      }).finally(() => {
        comparisonState.value.loading = false
      })
    } else {
      comparisonState.value.loading = false
    }
  } catch (error: any) {
    ElMessage.error('获取对比数据失败')
    comparisonState.value.loading = false
    comparisonState.value.error = '获取对比数据失败，请稍后重试'
  }
}

// 重置对比
const resetComparison = () => {
  comparisonState.value = {
    isActive: false,
    loading: false,
    data: null,
    aiAnalysis: null,
    insights: null,
    error: null
  }
}

onMounted(() => {
  loadCompaniesData()
})
</script>

<template>
  <div class="investor-view">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2 class="page-title">投资者决策支持平台</h2>
      <p class="page-subtitle">基于数据分析的智能投资决策支持，降低信息获取成本</p>
    </div>

    <!-- 筛选栏 -->
    <el-card class="filter-card">
      <template #header>
        <span class="card-title">智能筛选</span>
      </template>
      <el-form :inline="true" :model="filterForm">
        <el-form-item label="健康度最低分:">
          <el-slider
            v-model="filterForm.minHealthScore"
            :min="0"
            :max="100"
            :step="1"
            :marks="{ 0: '0', 10: '10', 20: '20', 30: '30', 40: '40', 50: '50', 60: '60', 70: '70', 80: '80', 90: '90', 100: '100' }"
            :style="{ width: '400px' }"
          />
          <span class="filter-value">{{ filterForm.minHealthScore }}分</span>
        </el-form-item>

        <el-form-item label="营收规模:">
          <el-select v-model="filterForm.revenueRange" placeholder="全部" style="width: 140px">
            <el-option label="全部" value="" />
            <el-option label="0-5亿" value="0-5" />
            <el-option label="5-10亿" value="5-10" />
            <el-option label="10-20亿" value="10-20" />
            <el-option label="20-50亿" value="20-50" />
            <el-option label="50-100亿" value="50-100" />
            <el-option label="100亿以上" value="100+" />
          </el-select>
        </el-form-item>

        <el-form-item label="营收增长:">
          <el-select v-model="filterForm.growthRateRange" placeholder="全部" style="width: 120px">
            <el-option label="全部" value="" />
            <el-option label="正增长" value="positive" />
            <el-option label="高增长(>20%)" value="high" />
          </el-select>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="applyFilter">应用筛选</el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 加载状态 -->
    <LoadingSpinner v-if="loading" text="正在加载公司数据..." />

    <!-- 主要内容区域 -->
    <template v-else>
      <!-- 标签页切换 -->
      <el-tabs v-model="activeTab" class="content-tabs">
        <!-- 公司概览 -->
        <el-tab-pane label="公司概览" name="companies">
          <div v-if="filteredCompanies.length > 0">
            <el-row :gutter="20">
              <el-col
                v-for="(item, index) in filteredCompanies"
                :key="item.company.stock_code"
                :xs="24"
                :sm="12"
                :md="8"
                class="company-col"
              >
                <CompanyCardEnhanced
                  :company="item.company"
                  :health-score="item.healthScore"
                  :health-level="item.healthLevel"
                  :revenue="item.revenue"
                  :revenue-growth="item.revenueGrowth"
                  :net-profit="item.netProfit"
                  :roe="item.roe"
                  :index="index"
                />
              </el-col>
            </el-row>

            <!-- 空状态提示 -->
            <el-empty
              v-if="filteredCompanies.length === 0"
              description="没有符合筛选条件的公司，请调整筛选条件"
              :image-size="200"
            />
          </div>
        </el-tab-pane>

        <!-- 财务分析详情 -->
        <el-tab-pane label="财务分析" name="financial">
          <div class="financial-guide">
            <el-card class="guide-card">
              <div class="guide-header">
                <div class="guide-icon">📊</div>
                <h2 class="guide-title">深入分析文旅企业财务状况</h2>
                <p class="guide-subtitle">从「公司概览」选择任意公司，开启全面的财务分析之旅</p>
              </div>

              <div class="guide-features">
                <div class="feature-item">
                  <div class="feature-icon-wrapper health">
                    <span class="feature-icon">🏥</span>
                  </div>
                  <div class="feature-content">
                    <h3 class="feature-title">健康度评估</h3>
                    <p class="feature-desc">综合盈利、成长、偿债、运营四维度，智能评估企业健康水平</p>
                  </div>
                </div>

                <div class="feature-item">
                  <div class="feature-icon-wrapper profit">
                    <span class="feature-icon">💰</span>
                  </div>
                  <div class="feature-content">
                    <h3 class="feature-title">盈利能力分析</h3>
                    <p class="feature-desc">ROE、ROA、毛利率、净利率等核心指标深度解析</p>
                  </div>
                </div>

                <div class="feature-item">
                  <div class="feature-icon-wrapper growth">
                    <span class="feature-icon">📈</span>
                  </div>
                  <div class="feature-content">
                    <h3 class="feature-title">成长性分析</h3>
                    <p class="feature-desc">营收与利润增长率追踪，洞察企业发展潜力</p>
                  </div>
                </div>

                <div class="feature-item">
                  <div class="feature-icon-wrapper risk">
                    <span class="feature-icon">⚠️</span>
                  </div>
                  <div class="feature-content">
                    <h3 class="feature-title">风险评估</h3>
                    <p class="feature-desc">财务风险、经营风险、文旅风险多维度预警</p>
                  </div>
                </div>

                <div class="feature-item">
                  <div class="feature-icon-wrapper tourism">
                    <span class="feature-icon">🏔️</span>
                  </div>
                  <div class="feature-content">
                    <h3 class="feature-title">文旅特色分析</h3>
                    <p class="feature-desc">疫情恢复度、淡旺季波动、行业趋势专业分析</p>
                  </div>
                </div>

                <div class="feature-item">
                  <div class="feature-icon-wrapper trend">
                    <span class="feature-icon">📉</span>
                  </div>
                  <div class="feature-content">
                    <h3 class="feature-title">历史趋势</h3>
                    <p class="feature-desc">32年历史数据可视化，追踪企业长期发展轨迹</p>
                  </div>
                </div>
              </div>

              <div class="guide-action">
                <el-button type="primary" size="large" @click="activeTab = 'companies'">
                  <template #icon>
                    <span>👆</span>
                  </template>
                  前往公司概览选择
                </el-button>
              </div>
            </el-card>
          </div>
        </el-tab-pane>

        <!-- 公司对比 -->
        <el-tab-pane label="公司对比" name="comparison">
          <!-- 未开始对比时显示选择界面 -->
          <ComparisonView
            v-if="!comparisonState.isActive"
            @compare="startComparison"
          />

          <!-- 对比结果展示 -->
          <div v-else class="comparison-results">
            <!-- 返回按钮 -->
            <el-button @click="resetComparison" style="margin-bottom: var(--spacing-md);">
              ← 重新选择公司
            </el-button>

            <!-- 数据对比表格 -->
            <ComparisonTable
              :data="comparisonState.data || {}"
              :loading="comparisonState.loading"
            />

            <!-- AI分析结果 -->
            <ComparisonAIAnalysis
              :analysis="comparisonState.aiAnalysis"
              :insights="comparisonState.insights"
              :loading="comparisonState.loading"
              :error="comparisonState.error"
            />
          </div>
        </el-tab-pane>

        <!-- 快速问数 -->
        <el-tab-pane label="快速问数" name="quick-query">
          <el-card>
            <template #header>
              <span class="card-title">快速查询示例</span>
            </template>
            <div class="quick-queries">
              <el-button
                v-for="query in quickQueries"
                :key="query.question"
                link
                @click="goToChat(query.question)"
                class="query-btn"
              >
                {{ query.title }}
              </el-button>
            </div>
          </el-card>
        </el-tab-pane>
      </el-tabs>
    </template>
  </div>
</template>

<style scoped lang="scss">
.investor-view {
  padding: var(--spacing-xl);
  max-width: 1400px;
  margin: 0 auto;
  .page-header {
    text-align: center;
    margin-bottom: var(--spacing-xl);

    .page-title {
      font-size: 28px;
      font-weight: 700;
      color: var(--text-primary);
      margin: 0 0 var(--spacing-sm) 0;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }

    .page-subtitle {
      font-size: 16px;
      color: var(--text-secondary);
      margin: 0;
    }
  }

  .filter-card {
    margin-bottom: var(--spacing-lg);
    border-radius: var(--border-radius-md);
    box-shadow: var(--shadow-sm);

    .card-title {
      font-size: 18px;
      font-weight: 600;
      color: var(--text-primary);
    }

    .filter-value {
      margin-left: var(--spacing-sm);
      color: var(--el-color-primary);
      font-weight: 500;
    }
  }

  .content-tabs {
    .company-col {
      margin-bottom: var(--spacing-md);
    }
  }

  .query-btn {
    margin: var(--spacing-xs);
  }

  // 财务分析引导页样式
  .financial-guide {
    .guide-card {
      border-radius: var(--border-radius-lg);
      overflow: hidden;

      :deep(.el-card__body) {
        padding: var(--spacing-xl);
      }
    }

    .guide-header {
      text-align: center;
      margin-bottom: var(--spacing-xl);

      .guide-icon {
        font-size: 64px;
        margin-bottom: var(--spacing-md);
        animation: float 3s ease-in-out infinite;
      }

      .guide-title {
        font-size: 26px;
        font-weight: 700;
        color: var(--text-primary);
        margin: 0 0 var(--spacing-sm) 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
      }

      .guide-subtitle {
        font-size: 15px;
        color: var(--text-secondary);
        margin: 0;
      }
    }

    .guide-features {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: var(--spacing-md);
      margin-bottom: var(--spacing-xl);

      .feature-item {
        display: flex;
        align-items: flex-start;
        gap: var(--spacing-md);
        padding: var(--spacing-md);
        border-radius: var(--border-radius-md);
        background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
        border: 1px solid var(--border-lighter);
        transition: all 0.3s ease;

        &:hover {
          transform: translateY(-4px);
          box-shadow: var(--shadow-md);
          border-color: var(--el-color-primary-light-5);
        }

        .feature-icon-wrapper {
          flex-shrink: 0;
          width: 48px;
          height: 48px;
          border-radius: var(--border-radius-md);
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 24px;

          &.health {
            background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%);
          }

          &.profit {
            background: linear-gradient(135deg, #f6ffed 0%, #d9f7be 100%);
          }

          &.growth {
            background: linear-gradient(135deg, #fff0f6 0%, #ffd6e7 100%);
          }

          &.risk {
            background: linear-gradient(135deg, #fff2e8 0%, #ffd8bf 100%);
          }

          &.tourism {
            background: linear-gradient(135deg, #f9f0ff 0%, #efdbff 100%);
          }

          &.trend {
            background: linear-gradient(135deg, #e6f7ff 0%, #91d5ff 100%);
          }
        }

        .feature-content {
          flex: 1;

          .feature-title {
            font-size: 16px;
            font-weight: 600;
            color: var(--text-primary);
            margin: 0 0 var(--spacing-xs) 0;
          }

          .feature-desc {
            font-size: 13px;
            color: var(--text-secondary);
            margin: 0;
            line-height: 1.5;
          }
        }
      }
    }

    .guide-action {
      text-align: center;

      .el-button {
        padding: 12px 32px;
        font-size: 16px;
        border-radius: var(--border-radius-lg);

        span {
          margin-right: var(--spacing-xs);
        }
      }
    }
  }
}

// 浮动动画
@keyframes float {
  0%, 100% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(-10px);
  }
}
</style>
