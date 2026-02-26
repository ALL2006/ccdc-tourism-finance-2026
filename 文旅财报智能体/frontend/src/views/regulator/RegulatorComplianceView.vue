<script setup lang="ts">
import {
  ElCard,
  ElEmpty,
  ElButton
} from 'element-plus'
import { useRegulatorStore } from '@/stores/regulator'

const store = useRegulatorStore()
</script>

<template>
  <div class="regulator-compliance">
    <el-card>
      <template #header>
        <span class="card-title">行业合规分析报告</span>
      </template>

      <el-empty description="合规分析功能开发中，敬请期待...">
        <el-button type="primary" @click="store.goToChat('文旅行业合规性分析')">
          使用AI智能分析
        </el-button>
      </el-empty>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.regulator-compliance {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;

  .card-title {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
  }
}
</style>
