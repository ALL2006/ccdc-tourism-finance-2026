<script setup lang="ts">
import { ElButton } from 'element-plus'
import ComparisonView from '@/components/ComparisonView.vue'
import ComparisonTable from '@/components/ComparisonTable.vue'
import ComparisonAIAnalysis from '@/components/ComparisonAIAnalysis.vue'
import { useInvestorStore } from '@/stores/investor'

const investorStore = useInvestorStore()
</script>

<template>
  <div class="investor-comparison">
    <!-- 对比选择界面 -->
    <ComparisonView
      v-if="!investorStore.comparisonState.isActive"
      @compare="investorStore.startComparison"
    />

    <!-- 对比结果界面 -->
    <div v-else class="comparison-results">
      <el-button @click="investorStore.resetComparison" style="margin-bottom: var(--spacing-md, 16px);">
        ← 重新选择公司
      </el-button>

      <ComparisonTable
        :data="investorStore.comparisonState.data || {}"
        :loading="investorStore.comparisonState.loading"
      />

      <ComparisonAIAnalysis
        :analysis="investorStore.comparisonState.aiAnalysis"
        :insights="investorStore.comparisonState.insights"
        :loading="investorStore.comparisonState.loading"
        :error="investorStore.comparisonState.error"
      />
    </div>
  </div>
</template>

<style scoped lang="scss">
.investor-comparison {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;

  .comparison-results {
    flex: 1;
    overflow-y: auto;
  }
}
</style>
