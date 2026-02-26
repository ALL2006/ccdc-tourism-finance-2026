<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { OfficeBuilding, DataAnalysis, TrendCharts, ChatDotRound } from '@element-plus/icons-vue'

const route = useRoute()

// 导航项配置
const navItems = [
  { path: '/investor/overview', title: '公司概览', icon: OfficeBuilding },
  { path: '/investor/financial', title: '财务分析', icon: DataAnalysis },
  { path: '/investor/comparison', title: '公司对比', icon: TrendCharts },
  { path: '/investor/chat', title: '智能问数', icon: ChatDotRound }
]

// 判断当前激活的导航项
const activeNav = computed(() => {
  return route.path
})
</script>

<template>
  <div class="investor-layout">
    <!-- 页面标题区域 -->
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">投资者决策支持平台</h1>
        <p class="page-subtitle">基于数据分析的智能投资决策支持，降低信息获取成本</p>
      </div>
    </div>

    <!-- 顶部水平导航 -->
    <nav class="horizontal-nav">
      <router-link
        v-for="item in navItems"
        :key="item.path"
        :to="item.path"
        :class="['nav-item', { active: activeNav === item.path }]"
      >
        <el-icon :size="18">
          <component :is="item.icon" />
        </el-icon>
        <span class="nav-text">{{ item.title }}</span>
      </router-link>
    </nav>

    <!-- 子页面内容区域 -->
    <div class="page-content">
      <router-view v-slot="{ Component }">
        <transition name="fade-slide" mode="out-in">
          <component :is="Component" v-if="Component" />
        </transition>
      </router-view>
    </div>
  </div>
</template>

<style scoped lang="scss">
.investor-layout {
  height: 100%;
  display: flex;
  flex-direction: column;
  background-color: var(--bg-color, #f5f7fa);
  overflow: hidden;
}

.page-header {
  padding: 16px 24px 12px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
  flex-shrink: 0;

  &::after {
    content: '';
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 1px;
    background: rgba(255, 255, 255, 0.1);
  }

  .header-content {
    max-width: 1400px;
    margin: 0 auto;
  }

  .page-title {
    font-size: 28px;
    font-weight: 700;
    color: #ffffff;
    margin: 0 0 var(--spacing-xs, 8px) 0;
    letter-spacing: 1px;
  }

  .page-subtitle {
    font-size: 14px;
    color: rgba(255, 255, 255, 0.85);
    margin: 0;
  }
}

.horizontal-nav {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 0 24px;
  background: #ffffff;
  border-bottom: 1px solid var(--border-lighter, #e4e7ed);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  flex-shrink: 0;

  .nav-item {
    display: flex;
    align-items: center;
    gap: var(--spacing-xs, 8px);
    padding: 16px 20px;
    font-size: 14px;
    font-weight: 500;
    color: var(--text-secondary, #606266);
    text-decoration: none;
    position: relative;
    transition: all 0.3s ease;
    border-bottom: 2px solid transparent;

    &:hover {
      color: var(--el-color-primary, #409eff);
      background-color: rgba(64, 158, 255, 0.05);
    }

    &.active {
      color: var(--el-color-primary, #409eff);
      font-weight: 600;
      border-bottom-color: var(--el-color-primary, #409eff);

      .el-icon {
        transform: scale(1.1);
      }
    }

    .el-icon {
      transition: transform 0.3s ease;
    }

    .nav-text {
      white-space: nowrap;
    }
  }
}

.page-content {
  flex: 1;
  overflow-y: auto;
  padding: 16px 24px;
  display: flex;
  flex-direction: column;
  min-height: 0;

  // 路由切换动画
  .fade-slide-enter-active,
  .fade-slide-leave-active {
    transition: all 0.3s ease;
  }

  .fade-slide-enter-from {
    opacity: 0;
    transform: translateY(10px);
  }

  .fade-slide-leave-to {
    opacity: 0;
    transform: translateY(-10px);
  }
}

// 响应式适配
@media (max-width: 768px) {
  .page-header {
    padding: var(--spacing-md, 16px);

    .page-title {
      font-size: 22px;
    }

    .page-subtitle {
      font-size: 12px;
    }
  }

  .horizontal-nav {
    padding: 0 var(--spacing-md, 16px);
    overflow-x: auto;

    .nav-item {
      padding: 12px 16px;
      font-size: 13px;

      .nav-text {
        display: none;
      }
    }
  }

  .page-content {
    padding: var(--spacing-md, 16px);
  }
}
</style>
