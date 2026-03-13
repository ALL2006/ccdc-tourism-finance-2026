<script setup lang="ts">
import { useRouter } from 'vue-router'
import { Back, HomeFilled } from '@element-plus/icons-vue'

const router = useRouter()

const goBack = () => {
  router.back()
}

const goHome = () => {
  router.push('/')
}
</script>

<template>
  <div class="not-found-page">
    <div class="content">
      <div class="error-code">404</div>
      <h1 class="error-title">页面不存在</h1>
      <p class="error-desc">抱歉，您访问的页面不存在或已被移除</p>
      <div class="actions">
        <el-button @click="goBack" :icon="Back">返回上一页</el-button>
        <el-button type="primary" @click="goHome" :icon="HomeFilled">返回首页</el-button>
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.not-found-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);

  .content {
    text-align: center;
    padding: 2rem;
  }

  .error-code {
    font-size: 10rem;
    font-weight: 800;
    background: linear-gradient(135deg, #3b82f6, #8b5cf6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1;
    margin-bottom: 1rem;
  }

  .error-title {
    font-size: 2rem;
    font-weight: 600;
    color: #e2e8f0;
    margin: 0 0 0.5rem;
  }

  .error-desc {
    font-size: 1rem;
    color: #94a3b8;
    margin: 0 0 2rem;
  }

  .actions {
    display: flex;
    gap: 1rem;
    justify-content: center;
  }
}
</style>
