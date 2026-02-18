<template>
  <div class="esg-compare-view">
    <el-card class="header-card">
      <div class="header-content">
        <h2>
          <el-icon><DataLine /></el-icon>
          ESG对比分析
        </h2>
        <p class="subtitle">多公司ESG表现横向对比</p>
      </div>
    </el-card>

    <!-- 公司选择器 -->
    <el-card class="control-card">
      <el-row :gutter="20" align="middle">
        <el-col :span="18">
          <span class="label-text">选择公司进行对比（最多5家）：</span>
        </el-col>
        <el-col :span="6">
          <el-select
            v-model="selectedCompanies"
            placeholder="添加公司"
            multiple
            collapse-tags
            collapse-tags-tooltip
            style="width: 100%"
            @change="handleCompanyChange"
          >
            <el-option
              v-for="company in companies"
              :key="company.stock_code"
              :label="`${company.company_name}（${company.stock_code}）`"
              :value="company"
            />
          </el-select>
        </el-col>
      </el-row>

      <el-row :gutter="20" align="middle" style="margin-top: 15px">
        <el-col :span="18">
          <span class="label-text">选择分析年份：</span>
        </el-col>
        <el-col :span="6">
          <el-select v-model="selectedYear" placeholder="选择年份" style="width: 100%">
            <el-option v-for="year in years" :key="year" :label="year" :value="year" />
          </el-select>
        </el-col>
      </el-row>

      <el-row :gutter="20" align="middle" style="margin-top: 15px">
        <el-col :span="6">
          <el-button
            type="primary"
            @click="compareESG"
            :loading="loading"
            :disabled="selectedCompanies.length < 2"
            style="width: 100%"
          >
            <el-icon><TrendCharts /></el-icon>
            开始对比分析
          </el-button>
        </el-col>
        <el-col :span="6">
          <el-button
            @click="exportComparison"
            :disabled="!hasComparisonData"
          >
            <el-icon><Download /></el-icon>
            导出对比报告
          </el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- 对比结果表格 -->
    <el-card v-if="hasComparisonData" class="result-card">
      <template #header>
        <div class="card-header">
          <span>ESG对比结果</span>
          <el-tag type="info">{{ comparisonData.length }}家公司</el-tag>
        </div>
      </template>

      <el-table :data="comparisonData" border stripe>
        <el-table-column prop="company_name" label="公司" width="200" fixed />
        <el-table-column prop="stock_code" label="代码" width="120" fixed />
        <el-table-column label="ESG评级" width="120" align="center">
          <template #default="{row}">
            <el-tag :type="getRatingTagType(row.esg_rating)" size="large">
              {{ row.esg_rating }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="esg_score" label="ESG总分" width="100" align="center" sortable>
          <template #default="{row}">
            <span :style="{ color: getScoreColor(row.esg_score), fontWeight: 'bold' }">
              {{ row.esg_score }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="environmental_score" label="环境(E)" width="100" align="center" sortable>
          <template #default="{row}">
            <span :style="{ color: getDimensionColor('environmental') }">
              {{ row.environmental_score }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="social_score" label="社会(S)" width="100" align="center" sortable>
          <template #default="{row}">
            <span :style="{ color: getDimensionColor('social') }">
              {{ row.social_score }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="governance_score" label="治理(G)" width="100" align="center" sortable>
          <template #default="{row}">
            <span :style="{ color: getDimensionColor('governance') }">
              {{ row.governance_score }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="industry_percentile" label="行业分位" width="100" align="center" sortable>
          <template #default="{row}">
            {{ row.industry_percentile }}%
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 雷达图对比 -->
    <el-row :gutter="20" v-if="hasComparisonData">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>ESG雷达图对比</span>
            </div>
          </template>
          <div class="chart-container">
            <ESGRadarChart
              :esg-score="radarData.esg_score || 0"
              :environmental-score="radarData.environmental_score || 0"
              :social-score="radarData.social_score || 0"
              :governance-score="radarData.governance_score || 0"
              :companies="selectedCompanies"
              :loading="loading"
            />
          </div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>维度评分对比</span>
            </div>
          </template>
          <div class="chart-container">
            <ECharts :option="barChartOption" :style="{ width: '100%', height: '350px' }" />
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 对比摘要 -->
    <el-row v-if="comparisonSummary" style="margin-top: 20px">
      <el-col :span="24">
        <el-card class="summary-card">
          <template #header>
            <div class="card-header">
              <span>对比摘要</span>
            </div>
          </template>
          <div class="summary-content">
            <el-descriptions :column="1" border>
              <el-descriptions-item label="最高ESG得分">
                <el-tag type="success">{{ comparisonSummary.highest?.esg_score }}</el-tag>
                {{ comparisonSummary.highest?.company_name }}（{{ comparisonSummary.highest?.stock_code }}）
              </el-descriptions-item>
              <el-descriptions-item label="最低ESG得分">
                <el-tag type="warning">{{ comparisonSummary.lowest?.esg_score }}</el-tag>
                {{ comparisonSummary.lowest?.company_name }}（{{ comparisonSummary.lowest?.stock_code }}）
              </el-descriptions-item>
              <el-descriptions-item label="平均分">
                <el-tag type="info">{{ comparisonSummary.average?.toFixed(1) }}</el-tag>
                共{{ comparisonSummary.count }}家公司
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </el-card>
      </el-col>

      <el-col :span="24">
        <el-card class="summary-card">
          <template #header>
            <div class="card-header">
              <span>最佳表现维度</span>
            </div>
          </template>
          <div class="summary-content">
            <el-descriptions :column="1" border>
              <el-descriptions-item label="最佳环境(E)">
                {{ selectedCompanies.find(c => c.stock_code === bestDimensions.environmental)?.company_name || '-' }}
              </el-descriptions-item>
              <el-descriptions-item label="最佳社会(S)">
                {{ selectedCompanies.find(c => c.stock_code === bestDimensions.social)?.company_name || '-' }}
              </el-descriptions-item>
              <el-descriptions-item label="最佳治理(G)">
                {{ selectedCompanies.find(c => c.stock_code === bestDimensions.governance)?.company_name || '-' }}
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { DataLine, Download, TrendCharts } from '@element-plus/icons-vue'
import { useCompanyStore } from '@/stores/company'
import { esgApi } from '@/api/esg'
import ESGRadarChart from '@/components/ESGRadarChart.vue'

const route = useRoute()
const router = useRouter()
const companyStore = useCompanyStore()

// 状态
const loading = ref(false)
const selectedCompanies = ref<any[]>([])
const selectedYear = ref(new Date().getFullYear())
const years = ref([2025, 2024, 2023, 2022, 2021])

const comparisonData = ref<any[]>([])
const comparisonSummary = ref<any>(null)
const hasComparisonData = computed(() => comparisonData.value.length > 0)

const companies = computed(() => companyStore.companies)
const radarData = computed(() => {
  if (!hasComparisonData.value) return {}

  // 使用第一家公司的数据作为雷达图参考
  const first = comparisonData.value[0]
  return {
    esg_score: first.esg_score,
    environmental_score: first.environmental_score,
    social_score: first.social_score,
    governance_score: first.governance_score
  }
})

const bestDimensions = computed(() => {
  if (!hasComparisonData.value) return {}

  const getScore = (field: string) => {
    let best = comparisonData.value[0]
    comparisonData.value.forEach(c => {
      if (c[field] > best[field]) best = c
    })
    return best
  }

  return {
    environmental: getScore('environmental_score').stock_code,
    social: getScore('social_score').stock_code,
    governance: getScore('governance_score').stock_code
  }
})

const barChartOption = computed(() => ({
  title: { text: 'ESG三维度对比', left: 'center' },
  tooltip: { trigger: 'axis' },
  legend: { bottom: 10 },
  grid: { left: 60, right: 40, bottom: 60, containLabel: true },
  xAxis: { type: 'category', data: comparisonData.value.map(c => c.company_name) },
  yAxis: { type: 'value', name: '得分', max: 100 },
  series: [
    {
      name: '环境(E)',
      type: 'bar',
      data: comparisonData.value.map(c => c.environmental_score),
      itemStyle: { color: '#67C23A' }
    },
    {
      name: '社会(S)',
      type: 'bar',
      data: comparisonData.value.map(c => c.social_score),
      itemStyle: { color: '#409EFF' }
    },
    {
      name: '治理(G)',
      type: 'bar',
      data: comparisonData.value.map(c => c.governance_score),
      itemStyle: { color: '#E6A23C' }
    }
  ]
}))

// 方法
const handleCompanyChange = () => {
  selectedCompanies.value = []
}

const compareESG = async () => {
  if (selectedCompanies.value.length < 2) {
    ElMessage.warning('请至少选择2家公司进行对比')
    return
  }

  loading.value = true
  try {
    const stockCodes = selectedCompanies.value.map((c: any) => c.stock_code)
    const response = await esgApi.compareESG({
      stock_codes: stockCodes,
      year: selectedYear.value
    })

    if (response.success) {
      comparisonData.value = response.comparison || []

      // 计算摘要统计
      if (comparisonData.value.length > 0) {
        const scores = comparisonData.value.map(c => c.esg_score)
        comparisonSummary.value = {
          highest: comparisonData.value.find(c => c.esg_score === Math.max(...scores)),
          lowest: comparisonData.value.find(c => c.esg_score === Math.min(...scores)),
          average: scores.reduce((a, b) => a + b, 0) / scores.length,
          count: comparisonData.value.length
        }
      }

      ElMessage.success(`ESG对比分析完成，共${comparisonData.value.length}家公司`)
    } else {
      ElMessage.error(response.message || 'ESG对比分析失败')
    }
  } catch (error) {
    ElMessage.error('网络错误，请稍后重试')
  } finally {
    loading.value = false
  }
}

const exportComparison = () => {
  ElMessage.info('导出功能开发中...')
}

// 辅助函数
const getRatingTagType = (rating: string) => {
  const types: Record<string, string> = {
    'AAA': 'success',
    'AA': 'primary',
    'A': 'warning',
    'BBB': 'info',
    'BB': 'danger'
  }
  return types[rating] || 'info'
}

const getDimensionColor = (dimension: string) => {
  const colors: Record<string, string> = {
    'environmental': '#67C23A',
    'social': '#409EFF',
    'governance': '#E6A23C'
  }
  return colors[dimension] || '#409EFF'
}

const getScoreColor = (score: number) => {
  if (score >= 80) return '#67C23A'
  if (score >= 60) return '#409EFF'
  if (score >= 40) return '#E6A23C'
  return '#F56C6C'
}

// 生命周期
onMounted(() => {
  const codes = route.query.codes?.toString().split(',') || []
  if (codes.length > 0) {
    // 预选公司
    codes.forEach(code => {
      const company = companies.value.find(c => c.stock_code === code)
      if (company) selectedCompanies.value.push(company)
    })
    compareESG()
  }
})
</script>

<style scoped lang="scss">
.esg-compare-view {
  padding: 20px;

  .label-text {
    font-weight: 500;
    color: #606266;
  }

  .control-card {
    margin-bottom: 20px;
  }

  .result-card {
    margin-bottom: 20px;
  }

  .summary-card {
    .summary-content {
    padding: 15px;
  }
  }

  .chart-container {
    width: 100%;
    height: 400px;
  }
}
</style>
