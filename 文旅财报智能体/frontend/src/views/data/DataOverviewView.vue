<script setup lang="ts">
import { onMounted } from 'vue'
import {
  ElRow,
  ElCol,
  ElCard,
  ElTag,
  ElTable,
  ElTableColumn,
  ElDescriptions,
  ElDescriptionsItem,
  ElIcon
} from 'element-plus'
import { DataAnalysis, Document, TrendCharts, Calendar, Refresh } from '@element-plus/icons-vue'
import EChartComponent from '@/components/EChartComponent.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import { useDataStore } from '@/stores/data'

const store = useDataStore()

onMounted(() => {
  if (!store.summary) {
    store.init()
  }
})
</script>

<template>
  <div class="data-overview">
    <LoadingSpinner v-if="store.loading" text="正在加载数据资产..." />

    <template v-else>
      <!-- 数据概览卡片 -->
      <el-row :gutter="20" class="summary-cards">
        <el-col :xs="24" :sm="12" :md="6">
          <el-card class="summary-card" shadow="hover">
            <div class="summary-icon total">
              <el-icon :size="32"><DataAnalysis /></el-icon>
            </div>
            <div class="summary-content">
              <div class="summary-value">{{ store.summary?.total_records?.toLocaleString() || 0 }}</div>
              <div class="summary-label">总记录数</div>
              <div class="summary-desc">所有数据表记录总和</div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6">
          <el-card class="summary-card" shadow="hover">
            <div class="summary-icon tables">
              <el-icon :size="32"><Document /></el-icon>
            </div>
            <div class="summary-content">
              <div class="summary-value">{{ store.tables?.length || Object.keys(store.summary?.tables || {}).length || 0 }}</div>
              <div class="summary-label">数据表</div>
              <div class="summary-desc">财务、行情、ESG等表</div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6">
          <el-card class="summary-card" shadow="hover">
            <div class="summary-icon companies">
              <el-icon :size="32"><TrendCharts /></el-icon>
            </div>
            <div class="summary-content">
              <div class="summary-value">{{ store.summary?.companies?.length || store.statistics?.company_stats?.length || 0 }}</div>
              <div class="summary-label">覆盖公司</div>
              <div class="summary-desc">文旅上市公司</div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6">
          <el-card class="summary-card" shadow="hover">
            <div class="summary-icon years">
              <el-icon :size="32"><Calendar /></el-icon>
            </div>
            <div class="summary-content">
              <div class="summary-value">{{ store.statistics?.year_distribution?.length || 0 }}</div>
              <div class="summary-label">年份数据</div>
              <div class="summary-desc">{{ store.summary?.data_range?.description || '历史数据' }}</div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <el-row :gutter="20">
        <!-- 数据来源 -->
        <el-col :xs="24" :lg="12">
          <el-card class="info-card">
            <template #header>
              <span class="card-title">数据来源</span>
            </template>
            <div class="data-sources">
              <div v-for="(source, index) in store.summary?.data_sources" :key="index" class="source-item">
                <el-tag :type="index === 0 ? 'primary' : index === 1 ? 'success' : 'warning'">
                  {{ source.split(' ')[0] }}
                </el-tag>
                <span class="source-desc">{{ source.split(' ').slice(1).join(' ') }}</span>
              </div>
            </div>
          </el-card>
        </el-col>

        <!-- 数据时间范围 -->
        <el-col :xs="24" :lg="12">
          <el-card class="info-card">
            <template #header>
              <span class="card-title">数据时间范围</span>
            </template>
            <el-descriptions :column="1" border>
              <el-descriptions-item label="起始年份">{{ store.summary?.data_range?.start }}</el-descriptions-item>
              <el-descriptions-item label="截止年份">{{ store.summary?.data_range?.end }}</el-descriptions-item>
              <el-descriptions-item label="数据跨度">{{ store.summary?.data_range?.description }}</el-descriptions-item>
            </el-descriptions>
          </el-card>
        </el-col>
      </el-row>

      <!-- 统计图表 -->
      <el-row :gutter="20" style="margin-top: 20px;">
        <el-col :xs="24" :lg="8">
          <el-card>
            <EChartComponent
              v-if="store.statistics"
              :option="store.companyChartOptions"
              style="height: 300px;"
            />
          </el-card>
        </el-col>
        <el-col :xs="24" :lg="8">
          <el-card>
            <EChartComponent
              v-if="store.statistics"
              :option="store.yearChartOptions"
              style="height: 300px;"
            />
          </el-card>
        </el-col>
        <el-col :xs="24" :lg="8">
          <el-card>
            <EChartComponent
              v-if="store.statistics"
              :option="store.dataTypeChartOptions"
              style="height: 300px;"
            />
          </el-card>
        </el-col>
      </el-row>

      <!-- 公司列表 -->
      <el-card style="margin-top: 20px;">
        <template #header>
          <span class="card-title">覆盖公司列表</span>
        </template>
        <el-table :data="store.summary?.companies || []" stripe>
          <el-table-column prop="stock_code" label="股票代码" width="120" />
          <el-table-column prop="company_name" label="公司名称" />
          <el-table-column prop="company_type" label="公司类型" width="120">
            <template #default="{ row }">
              <el-tag size="small">{{ row.company_type }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="listing_date" label="上市日期" width="120" />
        </el-table>
      </el-card>
    </template>
  </div>
</template>

<style scoped lang="scss">
.data-overview {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;

  .card-title {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
  }

  .summary-cards {
    margin-bottom: var(--spacing-xl);

    .summary-card {
      display: flex;
      align-items: center;
      padding: var(--spacing-md);

      .summary-icon {
        width: 64px;
        height: 64px;
        border-radius: var(--border-radius-lg);
        display: flex;
        align-items: center;
        justify-content: center;
        margin-right: var(--spacing-md);

        &.total {
          background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
          color: white;
        }

        &.tables {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
        }

        &.companies {
          background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
          color: white;
        }

        &.years {
          background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
          color: white;
        }
      }

      .summary-content {
        .summary-value {
          font-size: 28px;
          font-weight: 700;
          color: var(--text-primary);
        }

        .summary-label {
          font-size: 14px;
          color: var(--text-secondary);
        }
      }
    }
  }

  .info-card {
    height: 100%;
    margin-bottom: var(--spacing-md);
  }

  .data-sources {
    .source-item {
      display: flex;
      align-items: center;
      gap: var(--spacing-sm);
      margin-bottom: var(--spacing-md);

      .source-desc {
        font-size: 14px;
        color: var(--text-regular);
      }
    }
  }
}
</style>
