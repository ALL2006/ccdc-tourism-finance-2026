<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { DataAnalysis, Document, Search, Grid } from '@element-plus/icons-vue'

const route = useRoute()

// 导航项配置
const navItems = [
  { path: '/data/overview', title: '数据概览', icon: DataAnalysis },
  { path: '/data/tables', title: '数据表', icon: Document },
  { path: '/data/search', title: '数据搜索', icon: Search },
  { path: '/data/schema', title: '表结构', icon: Grid }
]

// 判断当前激活的导航项
const activeNav = computed(() => {
  return route.path
})
</script>

<template>
  <div class="data-layout">
    <!-- 顶部水平导航 -->
    <nav class="horizontal-nav">
      <div class="nav-container">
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
      </div>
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
.data-layout {
  height: 100%;
  display: flex;
  flex-direction: column;
  background-color: var(--bg-color, #f5f7fa);
  overflow: hidden;
}

.horizontal-nav {
  background: #ffffff;
  border-bottom: 1px solid var(--border-lighter, #e4e7ed);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  flex-shrink: 0;
  padding: 12px 24px;

  .nav-container {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    max-width: 1200px;
    margin: 0 auto;
  }

  .nav-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 12px 24px;
    font-size: 14px;
    font-weight: 500;
    color: var(--text-secondary, #606266);
    text-decoration: none;
    border-radius: 8px;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);

    &:hover {
      color: #f5576c;
      background: linear-gradient(135deg, rgba(240, 147, 251, 0.08) 0%, rgba(245, 87, 108, 0.08) 100%);
      transform: translateY(-1px);
    }

    &.active {
      color: #ffffff;
      font-weight: 600;
      background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
      box-shadow: 0 4px 12px rgba(245, 87, 108, 0.35);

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
  .horizontal-nav {
    padding: 10px 16px;

    .nav-container {
      gap: 4px;
    }

    .nav-item {
      padding: 10px 16px;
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
