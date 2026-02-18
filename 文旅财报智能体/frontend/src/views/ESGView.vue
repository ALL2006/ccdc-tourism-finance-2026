<template>
  <div class="esg-view">
    <el-card class="header-card">
      <div class="header-content">
        <h2>
          <el-icon><TrendCharts /></el-icon>
          ESG分析
        </h2>
        <p class="subtitle">环境(Environment) · 社会(Social) · 治理(Governance)</p>
      </div>
    </el-card>

    <!-- 公司选择 -->
    <el-card class="control-card">
      <el-row :gutter="20" align="middle">
        <el-col :span="8">
          <el-select
            v-model="selectedStockCode"
            placeholder="选择公司"
            @change="handleCompanyChange"
            style="width: 100%"
          >
            <el-option
              v-for="company in companies"
              :key="company.stock_code"
              :label="`${company.company_name}（${company.stock_code}）`"
              :value="company.stock_code"
            />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select v-model="selectedYear" placeholder="选择年份" style="width: 100%">
            <el-option v-for="year in years" :key="year" :label="year" :value="year" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-button type="primary" @click="analyzeESG" :loading="loading" style="width: 100%">
            <el-icon><Search /></el-icon>
            开始分析
          </el-button>
        </el-col>
        <el-col :span="4">
          <el-button @click="compareCompanies" :disabled="selectedStockCodes.length < 2">
            <el-icon><DataLine /></el-icon>
            对比分析
          </el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- ESG总览卡片 -->
    <el-row :gutter="20" v-if="esgData.stock_code">
      <el-col :span="8">
        <!-- ESG总分和等级 -->
        <el-card class="score-card">
          <template #header>
            <div class="card-header">
              <span>ESG评级</span>
              <el-tag :type="getRatingTagType(esgData.esg_rating)" size="large">
                {{ esgData.esg_rating }}
              </el-tag>
            </div>
          </template>
          <div class="score-content">
            <div class="score-display">
              <div class="score-value">{{ esgData.esg_score }}</div>
              <div class="score-label">ESG总分</div>
            </div>
            <div class="level-indicator" :class="`level-${esgData.esg_rating.toLowerCase()}`">
              <div class="level-bar" :style="{ width: esgData.esg_score + '%' }"></div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <!-- 三维度评分 -->
        <el-card>
          <template #header>
            <div class="card-header">
              <span>三维度评分</span>
            </div>
          </template>
          <div class="dimensions-content">
            <div class="dimension-item">
              <div class="dimension-label">
                <el-icon color="#67C23A"><Location /></el-icon>
                环境(E)
              </div>
              <el-progress
                :percentage="esgData.environmental_score"
                :color="getDimensionColor('environmental')"
              />
              <span class="dimension-score">{{ esgData.environmental_score }}</span>
            </div>
            <div class="dimension-item">
              <div class="dimension-label">
                <el-icon color="#409EFF"><User /></el-icon>
                社会(S)
              </div>
              <el-progress
                :percentage="esgData.social_score"
                :color="getDimensionColor('social')"
              />
              <span class="dimension-score">{{ esgData.social_score }}</span>
            </div>
            <div class="dimension-item">
              <div class="dimension-label">
                <el-icon color="#E6A23C"><OfficeBuilding /></el-icon>
                治理(G)
              </div>
              <el-progress
                :percentage="esgData.governance_score"
                :color="getDimensionColor('governance')"
              />
              <span class="dimension-score">{{ esgData.governance_score }}</span>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <!-- 行业对比 -->
        <el-card>
          <template #header>
            <div class="card-header">
              <span>行业对比</span>
            </div>
          </template>
          <div class="comparison-content">
            <div class="percentile-info">
              <div class="percentile-label">行业分位</div>
              <div class="percentile-value">{{ esgData.industry_percentile }}</div>
            </div>
            <el-divider />
            <div class="rank-info">
              <div class="rank-label">行业排名</div>
              <div class="rank-value">{{ esgData.industry_rank || 'N/A' }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 详细指标卡片 -->
    <el-row :gutter="20" v-if="esgData.stock_code">
      <!-- 环境维度详情 -->
      <el-col :span="8">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>环境维度详情</span>
            </div>
          </template>
          <el-table :data="getEnvironmentalMetrics()" size="small">
            <el-table-column prop="name" label="指标" width="120" />
            <el-table-column prop="value" label="值" />
            <el-table-column prop="unit" label="单位" width="80" />
            <el-table-column prop="score" label="得分" width="80">
              <template #default="scope">
                <td :style="{ color: getScoreColor(row.score) }">
                  {{ row.value }}{{ row.unit }}
                </td>
                <td>{{ row.score }}分</td>
              </template>
          </el-table>
        </el-card>
      </el-col>

      <!-- 社会维度详情 -->
      <el-col :span="8">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>社会维度详情</span>
            </div>
          </template>
          <el-table :data="getSocialMetrics()" size="small">
            <el-table-column prop="name" label="指标" width="120" />
            <el-table-column prop="value" label="值" />
            <el-table-column prop="unit" label="单位" width="80" />
            <el-table-column prop="score" label="得分" width="80">
              <template #default="scope">
                <td :style="{ color: getScoreColor(row.score) }">
                  {{ row.value }}{{ row.unit }}
                </td>
                <td>{{ row.score }}分</td>
              </template>
          </el-table>
        </el-card>
      </el-col>

      <!-- 治理维度详情 -->
      <el-col :span="8">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>治理维度详情</span>
            </div>
          </template>
          <el-table :data="getGovernanceMetrics()" size="small">
            <el-table-column prop="name" label="指标" width="120" />
            <el-table-column prop="value" label="值" />
            <el-table-column prop="unit" label="单位" width="80" />
            <el-table-column prop="score" label="得分" width="80">
              <template #default="scope">
                <td :style="{ color: getScoreColor(row.score) }">
                  {{ row.value }}{{ row.unit }}
                </td>
                <td>{{ row.score }}分</td>
              </template>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <!-- ESG风险 -->
    <el-row v-if="esgData.risks && esgData.risks.length > 0">
      <el-col :span="24">
        <el-card class="risk-card">
          <template #header>
            <div class="card-header">
              <el-icon><Warning /></el-icon>
              <span>ESG风险识别</span>
            </div>
          </template>
          <el-alert
            v-for="risk in esgData.risks"
            :key="risk.type"
            :type="getRiskAlertType(risk.level)"
            :title="`${risk.type}（${risk.level}）`"
            :closable="false"
          >
            {{ risk.description }}
          </el-alert>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Refresh, Search, TrendCharts, Warning } from '@element-plus/icons-vue'
import { useCompanyStore } from '@/stores/company'
import { esgApi } from '@/api/esg'

const route = useRoute()
const router = useRouter()
const companyStore = useCompanyStore()

// 状态
const loading = ref(false)
const selectedStockCode = ref('')
const selectedStockCodes = ref<string[]>([])
const selectedYear = ref(new Date().getFullYear())
const years = ref([2025, 2024, 2023, 2022, 2021])

const esgData = ref<any>({
  stock_code: '',
  company_name: '',
  esg_score: 0,
  esg_rating: '',
  environmental_score: 0,
  social_score: 0,
  governance_score: 0,
  industry_percentile: 0,
  industry_rank: null,
  environmental_metrics: {},
  social_metrics: {},
  governance_metrics: {},
  risks: []
})

const companies = computed(() => companyStore.companies)

// 方法
const handleCompanyChange = () => {
  selectedStockCodes.value = []
}

const analyzeESG = async () => {
  if (!selectedStockCode.value) {
    ElMessage.warning('请先选择公司')
    return
  }

  loading.value = true
  try {
    const response = await esgApi.analyze({
      stock_code: selectedStockCode.value,
      year: selectedYear.value
    })

    if (response.success) {
      esgData.value = response
      ElMessage.success('ESG分析完成')
    } else {
      ElMessage.error(response.message || 'ESG分析失败')
    }
  } catch (error) {
    ElMessage.error('网络错误，请稍后重试')
  } finally {
    loading.value = false
  }
}

const compareCompanies = () => {
  router.push({
    path: '/esg-compare',
    query: { codes: selectedStockCodes.value.join(',') }
  })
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

const getRiskAlertType = (level: string) => {
  const types: Record<string, string> = {
    '高': 'error',
    '中': 'warning',
    '低': 'info'
  }
  return types[level] || 'info'
}

const getEnvironmentalMetrics = () => {
  return Object.entries(esgData.value.environmental_metrics || {}).map(([key, value]) => ({
    name: getMetricName(key),
    value: value.value || 0,
    unit: value.unit || '',
    score: value.score || 0
  }))
}

const getSocialMetrics = () => {
  return Object.entries(esgData.value.social_metrics || {}).map(([key, value]) => ({
    name: getMetricName(key),
    value: value.value || 0,
    unit: value.unit || '',
    score: value.score || 0
  }))
}

const getGovernanceMetrics = () => {
  return Object.entries(esgData.value.governance_metrics || {}).map(([key, value]) => ({
    name: getMetricName(key),
    value: value.value || 0,
    unit: value.unit || '',
    score: value.score || 0
  }))
}

const getMetricName = (key: string) => {
  const names: Record<string, string> = {
    'carbon_emissions': '碳排放量',
    'environmental_investment': '环保投资额',
    'penalty_count': '环保处罚次数',
    'green_patents': '绿色专利数',
    'social_security_ratio': '社保缴纳率',
    'customer_satisfaction': '客户满意度',
    'independent_directors': '独立董事数',
    'audit_opinion': '审计意见'
  }
  return names[key] || key
}

// 生命周期
onMounted(() => {
  const code = route.query.code as string
  if (code) {
    selectedStockCode.value = code
    analyzeESG()
  }
})
</script>

<style scoped lang="scss">
.esg-view {
  padding: 20px;

  .header-card {
    margin-bottom: 20px;

    .header-content {
      h2 {
        margin: 0 0 10px 0;
        font-size: 24px;
        font-weight: 600;
      }

      .subtitle {
        margin: 0;
        color: #909399;
        font-size: 14px;
      }
    }
  }

  .control-card {
    margin-bottom: 20px;
  }

  .score-card {
    .score-content {
      padding: 20px;
    }

    .score-display {
      display: flex;
      align-items: baseline;
      margin-bottom: 15px;

      .score-value {
        font-size: 48px;
        font-weight: bold;
        color: #409EFF;
        line-height: 1;
      }

      .score-label {
        margin-left: 15px;
        font-size: 16px;
        color: #606266;
      }
    }

    .level-indicator {
      height: 8px;
      background: #f0f0f0;
      border-radius: 4px;
      overflow: hidden;
      position: relative;

      .level-bar {
        height: 100%;
        background: linear-gradient(90deg, #67C23A 0%, #409EFF 50%, #E6A23C 100%);
        transition: width 1s ease-out;
      }
    }
  }

  .dimensions-content {
    padding: 15px;

    .dimension-item {
      display: flex;
      align-items: center;
      margin-bottom: 15px;

      &:last-child {
        margin-bottom: 0;
      }

      .dimension-label {
        display: flex;
        align-items: center;
        flex: 1;
        font-size: 14px;
        color: #303133;

        .el-icon {
          margin-right: 8px;
        font-size: 18px;
        }
      }

      .el-progress {
        flex: 2;
        margin: 0 15px;
      }

      .dimension-score {
        width: 60px;
        text-align: right;
        font-weight: bold;
        color: #409EFF;
      }
    }
  }

  .comparison-content {
    padding: 15px;

    .percentile-info,
    .rank-info {
      display: flex;
      justify-content: space-between;
      margin-bottom: 10px;
      font-size: 14px;
    }

    .percentile-value,
    .rank-value {
      font-size: 20px;
      font-weight: bold;
      color: #409EFF;
    }
  }

  .risk-card {
    .el-alert {
      margin-bottom: 10px;

      &:last-child {
        margin-bottom: 0;
      }
    }
  }
}
</style>
