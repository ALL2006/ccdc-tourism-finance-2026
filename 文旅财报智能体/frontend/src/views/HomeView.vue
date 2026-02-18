<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElRow, ElCol, ElEmpty, ElMessage } from 'element-plus'
import CompanyCard from '@/components/CompanyCard.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import { useCompanyStore } from '@/stores/company'
import { analysisApi } from '@/api/analysis'

const companyStore = useCompanyStore()

// 获取所有公司并加载健康度
const companiesData = ref<Array<{ company: typeof companyStore.companies[number]; healthScore?: number; healthLevel?: string }>>([])
const loading = ref(true)

// 加载所有公司的健康度
const loadCompaniesHealth = async () => {
  loading.value = true
  try {
    const promises = companyStore.companies.map(async (company) => {
      try {
        const result = await analysisApi.getFullAnalysis({ stock_code: company.stock_code })
        return {
          company,
          healthScore: result.financial.health_score,
          healthLevel: result.financial.health_level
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

onMounted(() => {
  loadCompaniesHealth()
})
</script>

<template>
  <div class="home-view fade-in">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2 class="page-title">文旅企业运营数据智能体</h2>
      <p class="page-subtitle">选择一家公司开始分析</p>
    </div>

    <!-- 加载状态 -->
    <LoadingSpinner v-if="loading" text="正在加载公司数据..." />

    <!-- 公司列表 -->
    <template v-else>
      <ElRow :gutter="16" v-if="companiesData.length > 0">
        <ElCol
          v-for="item in companiesData"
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
          />
        </ElCol>
      </ElRow>

      <ElEmpty v-else description="暂无公司数据" />
    </template>

    <!-- 功能说明 -->
    <div class="feature-section">
      <h3 class="section-title">核心功能</h3>
      <ElRow :gutter="16">
        <ElCol :xs="24" :sm="8">
          <div class="feature-card">
            <div class="feature-icon">
              <span class="icon-text">📊</span>
            </div>
            <h4 class="feature-title">运营评估</h4>
            <p class="feature-desc">多维度分析企业财务状况，提供健康度评分和行业对标</p>
          </div>
        </ElCol>
        <ElCol :xs="24" :sm="8">
          <div class="feature-card">
            <div class="feature-icon">
              <span class="icon-text">🤖</span>
            </div>
            <h4 class="feature-title">智能问数</h4>
            <p class="feature-desc">通过自然语言提问，快速获取财务分析结果</p>
          </div>
        </ElCol>
        <ElCol :xs="24" :sm="8">
          <div class="feature-card">
            <div class="feature-icon">
              <span class="icon-text">📄</span>
            </div>
            <h4 class="feature-title">报告生成</h4>
            <p class="feature-desc">自动生成专业分析报告，支持导出和分享</p>
          </div>
        </ElCol>
      </ElRow>
    </div>
  </div>
</template>

<style scoped lang="scss">
.home-view {
  .page-header {
    text-align: center;
    margin-bottom: var(--spacing-xl);

    .page-title {
      font-size: 28px;
      font-weight: 700;
      color: var(--text-primary);
      margin: 0 0 var(--spacing-sm) 0;
      background: var(--color-tourism-gradient);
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

  .company-col {
    margin-bottom: var(--spacing-md);
  }

  .feature-section {
    margin-top: var(--spacing-xl);
    padding-top: var(--spacing-xl);
    border-top: 1px solid var(--border-lighter);

    .section-title {
      font-size: 20px;
      font-weight: 600;
      color: var(--text-primary);
      text-align: center;
      margin: 0 0 var(--spacing-lg) 0;
    }

    .feature-card {
      background-color: var(--card-bg);
      border-radius: var(--border-radius-md);
      padding: var(--spacing-lg);
      text-align: center;
      box-shadow: var(--shadow-sm);
      transition: all 0.3s ease;
      height: 100%;

      &:hover {
        box-shadow: var(--shadow-md);
        transform: translateY(-4px);
      }

      .feature-icon {
        margin-bottom: var(--spacing-md);

        .icon-text {
          font-size: 48px;
          display: block;
        }
      }

      .feature-title {
        font-size: 18px;
        font-weight: 600;
        color: var(--text-primary);
        margin: 0 0 var(--spacing-sm) 0;
      }

      .feature-desc {
        font-size: 14px;
        color: var(--text-secondary);
        line-height: 1.6;
        margin: 0;
      }
    }
  }
}
</style>
