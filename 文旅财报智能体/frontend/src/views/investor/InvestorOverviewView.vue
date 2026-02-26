<script setup lang="ts">
import { onMounted } from 'vue'
import { ElRow, ElCol, ElCard, ElForm, ElFormItem, ElSlider, ElSelect, ElButton, ElEmpty } from 'element-plus'
import CompanyCardEnhanced from '@/components/CompanyCardEnhanced.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import { useInvestorStore } from '@/stores/investor'

const investorStore = useInvestorStore()

onMounted(() => {
  investorStore.loadCompaniesData()
})
</script>

<template>
  <div class="investor-overview">
    <!-- 筛选栏 -->
    <el-card class="filter-card">
      <template #header>
        <span class="card-title">智能筛选</span>
      </template>
      <el-form :inline="true" :model="investorStore.filterForm">
        <el-form-item label="健康度最低分:">
          <el-slider
            v-model="investorStore.filterForm.minHealthScore"
            :min="0"
            :max="100"
            :step="1"
            :marks="{ 0: '0', 25: '25', 50: '50', 75: '75', 100: '100' }"
            :style="{ width: '300px' }"
          />
          <span class="filter-value">{{ investorStore.filterForm.minHealthScore }}分</span>
        </el-form-item>

        <el-form-item label="营收规模:">
          <el-select v-model="investorStore.filterForm.revenueRange" placeholder="全部" style="width: 140px">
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
          <el-select v-model="investorStore.filterForm.growthRateRange" placeholder="全部" style="width: 120px">
            <el-option label="全部" value="" />
            <el-option label="正增长" value="positive" />
            <el-option label="高增长(>20%)" value="high" />
          </el-select>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="investorStore.applyFilter">应用筛选</el-button>
          <el-button @click="investorStore.resetFilter">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 加载状态 -->
    <LoadingSpinner v-if="investorStore.loading" text="正在加载公司数据..." />

    <!-- 公司列表 -->
    <template v-else>
      <div v-if="investorStore.filteredCompanies.length > 0">
        <el-row :gutter="20">
          <el-col
            v-for="(item, index) in investorStore.filteredCompanies"
            :key="item.company.stock_code"
            :xs="24"
            :sm="12"
            :md="8"
            :lg="6"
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
      </div>

      <el-empty
        v-else
        description="没有符合筛选条件的公司，请调整筛选条件"
        :image-size="200"
      />
    </template>
  </div>
</template>

<style scoped lang="scss">
.investor-overview {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;

  .filter-card {
    margin-bottom: 16px;
    border-radius: 8px;
    flex-shrink: 0;

    .card-title {
      font-size: 16px;
      font-weight: 600;
      color: var(--text-primary, #303133);
    }

    .filter-value {
      margin-left: 12px;
      color: var(--el-color-primary, #409eff);
      font-weight: 500;
    }
  }

  .company-col {
    margin-bottom: 16px;
  }
}
</style>
