<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { TrendCharts, OfficeBuilding, Management, DataAnalysis, Fold, Expand, Coin } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()

// 侧边栏收起状态
const isCollapsed = ref(false)

// 计算当前激活的菜单（支持嵌套路由）
const activeMenu = computed(() => {
  const path = route.path
  // 如果是投资者子路由，高亮 /investor
  if (path.startsWith('/investor')) {
    return '/investor'
  }
  // 如果是企业管理者子路由，高亮 /enterprise
  if (path.startsWith('/enterprise')) {
    return '/enterprise'
  }
  // 如果是监管机构子路由，高亮 /regulator
  if (path.startsWith('/regulator')) {
    return '/regulator'
  }
  // 如果是数据资产子路由，高亮 /data
  if (path.startsWith('/data')) {
    return '/data'
  }
  return path
})

// 侧边栏宽度
const sidebarWidth = computed(() => isCollapsed.value ? '64px' : '240px')

const menuItems = [
  {
    path: '/investor',
    icon: TrendCharts,
    title: '投资者',
    subtitle: '投资决策支持'
  },
  {
    path: '/enterprise',
    icon: OfficeBuilding,
    title: '企业管理者',
    subtitle: '企业诊断优化'
  },
  {
    path: '/regulator',
    icon: Management,
    title: '监管机构',
    subtitle: '行业监控预警'
  },
  {
    path: '/data',
    icon: Coin,
    title: '数据资产',
    subtitle: '数据可视化查看'
  }
]

const handleNavigate = (path: string) => {
  router.push(path)
}

// 切换侧边栏
const toggleSidebar = (event: Event) => {
  event.stopPropagation() // 防止触发导航
  isCollapsed.value = !isCollapsed.value
}
</script>

<template>
  <el-container class="app-container">
    <!-- 侧边栏 -->
    <el-aside class="app-sidebar" :style="{ width: sidebarWidth }">
      <!-- Logo区域 + 收起按钮 -->
      <div class="sidebar-header" :class="{ collapsed: isCollapsed }">
        <div class="header-logo" @click="handleNavigate('/investor')">
          <el-icon :size="isCollapsed ? 28 : 28" color="#409eff">
            <DataAnalysis />
          </el-icon>
          <transition name="slide-fade">
            <div v-show="!isCollapsed" class="header-text">
              <h1 class="app-title">文旅企业</h1>
              <p class="app-subtitle">运营数据智能体</p>
            </div>
          </transition>
        </div>
        <!-- 收起/展开按钮 -->
        <el-icon
          :size="18"
          class="toggle-btn"
          :class="{ centered: isCollapsed }"
          @click="toggleSidebar"
        >
          <Fold v-if="!isCollapsed" />
          <Expand v-else />
        </el-icon>
      </div>

      <!-- 导航菜单 -->
      <nav class="sidebar-nav" :class="{ collapsed: isCollapsed }">
        <el-tooltip
          v-for="item in menuItems"
          :key="item.path"
          :content="item.title + ' - ' + item.subtitle"
          :disabled="!isCollapsed"
          placement="right"
          :show-after="300"
        >
          <div
            :class="['nav-item', { active: activeMenu === item.path }]"
            @click="handleNavigate(item.path)"
          >
            <el-icon :size="24">
              <component :is="item.icon" />
            </el-icon>
            <transition name="slide-fade">
              <div v-show="!isCollapsed" class="nav-text">
                <span class="nav-title">{{ item.title }}</span>
                <span class="nav-subtitle">{{ item.subtitle }}</span>
              </div>
            </transition>
          </div>
        </el-tooltip>
      </nav>
    </el-aside>

    <!-- 主内容区 -->
    <el-main class="app-main">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" v-if="Component" />
        </transition>
      </router-view>
    </el-main>
  </el-container>
</template>

<style scoped lang="scss">
.app-container {
  width: 100%;
  height: 100vh;
  display: flex;
  overflow: hidden;
}

.app-sidebar {
  background: linear-gradient(180deg, #1a1f3a 0%, #2d3561 100%);
  border-right: 1px solid var(--border-lighter);
  display: flex;
  flex-direction: column;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.1);
  z-index: 100;
  transition: width 0.3s ease;
  overflow: hidden;

  .sidebar-header {
    padding: var(--spacing-lg) var(--spacing-md);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: var(--spacing-sm);
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    min-height: 70px;
    transition: all 0.3s ease;

    &.collapsed {
      flex-direction: column;
      justify-content: center;
      gap: var(--spacing-md);
      padding: var(--spacing-md);

      .header-logo {
        justify-content: center;
        width: 100%;
      }
    }

    .header-logo {
      display: flex;
      align-items: center;
      gap: var(--spacing-sm);
      cursor: pointer;
      flex: 1;
      transition: background-color 0.3s;
      padding: var(--spacing-xs);
      border-radius: var(--border-radius-sm);

      &:hover {
        background-color: rgba(255, 255, 255, 0.05);
      }

      .header-text {
        .app-title {
          font-size: 16px;
          font-weight: 700;
          color: #ffffff;
          margin: 0;
          line-height: 1.2;
        }

        .app-subtitle {
          font-size: 11px;
          color: rgba(255, 255, 255, 0.6);
          margin: 0;
          line-height: 1.2;
        }
      }
    }

    .toggle-btn {
      color: rgba(255, 255, 255, 0.6);
      cursor: pointer;
      transition: all 0.3s;
      padding: var(--spacing-xs);
      border-radius: var(--border-radius-sm);
      flex-shrink: 0;

      &:hover {
        color: #ffffff;
        background-color: rgba(255, 255, 255, 0.1);
      }

      &.centered {
        width: 100%;
        display: flex;
        justify-content: center;
      }
    }
  }

  .sidebar-nav {
    flex: 1;
    padding: var(--spacing-lg);
    display: flex;
    flex-direction: column;
    gap: var(--spacing-sm);

    &.collapsed {
      padding: var(--spacing-md);
      align-items: center;

      .nav-item {
        justify-content: center;
        padding: var(--spacing-md);
        width: 48px;
        height: 48px;
      }
    }

    .nav-item {
      display: flex;
      align-items: center;
      gap: var(--spacing-md);
      padding: var(--spacing-md) var(--spacing-lg);
      border-radius: var(--border-radius-lg);
      cursor: pointer;
      transition: all 0.3s;
      color: rgba(255, 255, 255, 0.7);
      white-space: nowrap;

      &:hover {
        background-color: rgba(255, 255, 255, 0.1);
        color: #ffffff;
      }

      &.active {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: #ffffff;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
      }

      .nav-text {
        display: flex;
        flex-direction: column;
        gap: 2px;

        .nav-title {
          font-size: 15px;
          font-weight: 600;
          line-height: 1.2;
        }

        .nav-subtitle {
          font-size: 11px;
          opacity: 0.7;
          line-height: 1.2;
        }
      }
    }
  }
}

.app-main {
  flex: 1;
  overflow-y: auto;
  padding: 0;
  background-color: var(--bg-color);
}

// 路由切换动画
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.fade-enter-from {
  opacity: 0;
  transform: translateX(20px);
}

.fade-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}

// 侧边栏文字显示/隐藏动画
.slide-fade-enter-active,
.slide-fade-leave-active {
  transition: all 0.3s ease;
}

.slide-fade-enter-from,
.slide-fade-leave-to {
  opacity: 0;
  transform: translateX(-10px);
}
</style>
