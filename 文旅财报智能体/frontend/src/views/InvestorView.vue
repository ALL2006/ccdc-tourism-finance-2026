<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElRow, ElCol, ElCard, ElForm, ElFormItem, ElSlider, ElSelect, ElButton, ElTabs, ElTabPane, ElEmpty, ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import CompanyCard from '@/components/CompanyCard.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import { useCompanyStore } from '@/stores/company'
import { analysisApi } from '@/api/analysis'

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
    // 营收规模筛选
    if (filterForm.value.revenueRange) {
      const revenue = item.revenue || 0
      if (filterForm.value.revenueRange === '0-10' && revenue > 1000000000) return false
      if (filterForm.value.revenueRange === '10-50' && (revenue <= 1000000000 || revenue > 5000000000)) return false
      if (filterForm.value.revenueRange === '50+' && revenue <= 5000000000) return false
    }
    // 增长率筛选
    if (filterForm.value.growthRateRange) {
      const growth = item.revenueGrowth || 0
      if (filterForm.value.growthRateRange === 'positive' && growth <= 0) return false
      if (filterForm.growthRateRange === 'high' && growth <= 20) return false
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
          revenueGrowth: result.financial.growth?.revenue_growth || 0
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
            :marks="{ 0: '0', 50: '50', 70: '70', 100: '100' }"
            :style="{ width: '200px' }"
          />
          <span class="filter-value">{{ filterForm.minHealthScore }}分</span>
        </el-form-item>

        <el-form-item label="营收规模:">
          <el-select v-model="filterForm.revenueRange" placeholder="全部" style="width: 120px">
            <el-option label="全部" value="" />
            <el-option label="0-10亿" value="0-10" />
            <el-option label="10-50亿" value="10-50" />
            <el-option label="50亿以上" value="50+" />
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
            <el-row :gutter="16">
              <el-col
                v-for="item in filteredCompanies"
                :key="item.company.stock_code"
                :xs="24"
                :sm="12"
                :md="8"
                :lg="6"
                class="company-col"
              >
                <CompanyCard
                  :company="item.company"
                  :health-score="item.healthScore"
                  :health-level="item.healthLevel"
                  @click="goToAnalysis(item.company.stock_code)"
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
          <el-empty description="请在「公司概览」中选择一家公司查看详细财务分析" />
        </el-tab-pane>

        <!-- 公司对比 -->
        <el-tab-pane label="公司对比" name="comparison">
          <el-card>
            <template #header>
              <span class="card-title">多公司横向对比</span>
              <el-button type="primary" size="small" @click="goToChat('对比所有公司的健康度')">AI智能对比</el-button>
            </template>
            <el-empty description="请使用「智能问数」功能进行多公司对比分析" />
          </el-card>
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
}
</style>
