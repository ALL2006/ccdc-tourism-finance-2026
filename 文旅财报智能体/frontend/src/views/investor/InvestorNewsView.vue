<script setup lang="ts">
import { ElCard, ElEmpty } from 'element-plus'
import { Notification } from '@element-plus/icons-vue'
</script>

<template>
  <div class="investor-news">
    <el-card class="coming-soon-card">
      <div class="coming-soon-content">
        <el-icon :size="80" color="#667eea"><Notification /></el-icon>
        <h2>实时资讯</h2>
        <p class="desc">正在开发中，敬请期待...</p>
        <p class="sub-desc">该模块将为您提供文旅行业最新资讯、政策动态、市场分析等实时信息</p>
      </div>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.investor-news {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;

  .coming-soon-card {
    flex: 1;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;

    :deep(.el-card__body) {
      width: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .coming-soon-content {
      text-align: center;
      padding: 60px 20px;

      h2 {
        margin: 24px 0 12px;
        font-size: 28px;
        font-weight: 700;
        color: var(--text-primary);
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
      }

      .desc {
        font-size: 16px;
        color: var(--text-secondary);
        margin: 0 0 8px;
      }

      .sub-desc {
        font-size: 14px;
        color: var(--text-placeholder);
        margin: 0;
        max-width: 400px;
      }
    }
  }
}
</style>
