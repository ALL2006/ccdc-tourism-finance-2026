<script setup lang="ts">
import { onMounted } from 'vue'
import {
  ElCard,
  ElTable,
  ElTableColumn,
  ElTag,
  ElInput,
  ElButton,
  ElEmpty
} from 'element-plus'
import RiskBadge from '@/components/RiskBadge.vue'
import { useRegulatorStore } from '@/stores/regulator'
import { useRouter } from 'vue-router'

const store = useRegulatorStore()
const router = useRouter()

onMounted(() => {
  if (!store.industryData.length) {
    store.init()
  }
})
</script>

<template>
  <div class="regulator-monitor">
    <template v-if="store.loading">
      <el-empty description="正在加载监控数据..." />
    </template>

    <template v-else>
      <el-card>
        <template #header>
          <div class="card-title-row">
            <span class="card-title">企业监控列表</span>
            <el-input
              v-model="store.searchKeyword"
              placeholder="搜索企业..."
              style="width: 200px"
              clearable
            />
          </div>
        </template>

        <el-table :data="store.filteredIndustryData" stripe>
          <el-table-column prop="company.company_name" label="企业名称" width="180" />
          <el-table-column prop="company.stock_code" label="股票代码" width="100" />
          <el-table-column label="健康度" width="150">
            <template #default="{ row }">
              <el-tag :type="row.healthLevel === 'good' ? 'success' : row.healthLevel === 'warning' ? 'warning' : 'danger'">
                {{ row.healthScore?.toFixed(1) }} 分
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="风险等级" width="120">
            <template #default="{ row }">
              <RiskBadge :level="row.riskLevel" :count="row.riskCount" />
            </template>
          </el-table-column>
          <el-table-column label="营业收入" width="150">
            <template #default="{ row }">
              {{ (row.revenue / 100000000).toFixed(2) }} 亿
            </template>
          </el-table-column>
          <el-table-column label="净利润" width="150">
            <template #default="{ row }">
              {{ (row.netProfit / 100000000).toFixed(2) }} 亿
            </template>
          </el-table-column>
          <el-table-column label="ROE" width="100">
            <template #default="{ row }">
              {{ row.roe?.toFixed(2) }}%
            </template>
          </el-table-column>
          <el-table-column label="操作" fixed="right" width="200">
            <template #default="{ row }">
              <el-button
                type="primary"
                size="small"
                link
                @click="store.goToChat(`分析${row.company.company_name}的财务状况`)"
              >
                智能分析
              </el-button>
              <el-button
                size="small"
                link
                @click="router.push({ path: '/analysis', query: { company: row.company.stock_code } })"
              >
                详情
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </template>
  </div>
</template>

<style scoped lang="scss">
.regulator-monitor {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;

  .card-title-row {
    display: flex;
    justify-content: space-between;
    align-items: center;

    .card-title {
      font-size: 16px;
      font-weight: 600;
      color: var(--text-primary);
    }
  }
}
</style>
