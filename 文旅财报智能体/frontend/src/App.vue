<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { TrendCharts, OfficeBuilding, Management, DataAnalysis, Fold, Expand, Coin, SwitchButton } from '@element-plus/icons-vue'
import { useAuthStore, ROLE_CONFIG, type UserRole } from '@/stores/auth'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

// 侧边栏收起状态
const isCollapsed = ref(false)

// 是否显示应用布局（登录后）
const showAppLayout = computed(() => authStore.isLoggedIn && !isPublicPage.value)

// 是否为公开页面
const isPublicPage = computed(() => {
  const path = route.path
  return path === '/' || path === '/login'
})

// 计算当前激活的菜单（支持嵌套路由）
const activeMenu = computed(() => {
  const path = route.path
  if (path.startsWith('/investor')) return '/investor'
  if (path.startsWith('/enterprise')) return '/enterprise'
  if (path.startsWith('/regulator')) return '/regulator'
  if (path.startsWith('/data')) return '/data'
  return path
})

// 侧边栏宽度
const sidebarWidth = computed(() => isCollapsed.value ? '64px' : '240px')

// 根据角色过滤菜单
const menuItems = computed(() => {
  const allMenus = [
    {
      path: '/investor',
      icon: TrendCharts,
      title: '投资者',
      subtitle: '投资决策支持',
      role: 'investor'
    },
    {
      path: '/enterprise',
      icon: OfficeBuilding,
      title: '企业管理者',
      subtitle: '企业诊断优化',
      role: 'enterprise'
    },
    {
      path: '/regulator',
      icon: Management,
      title: '监管机构',
      subtitle: '行业监控预警',
      role: 'regulator'
    },
    {
      path: '/data',
      icon: Coin,
      title: '数据资产',
      subtitle: '数据可视化查看',
      role: 'developer' // 只有开发者可见
    }
  ]

  // 根据角色过滤
  const userRole = authStore.userRole
  if (userRole === 'developer') {
    return allMenus // 开发者看全部
  }
  
  // 其他角色只看对应的菜单
  return allMenus.filter(menu => {
    if (menu.path === '/data') return false // 数据资产只有开发者可见
    if (userRole === 'investor' && menu.path === '/investor') return true
    if (userRole === 'enterprise' && menu.path === '/enterprise') return true
    if (userRole === 'regulator' && menu.path === '/regulator') return true
    return false
  })
})

const handleNavigate = (path: string) => {
  router.push(path)
}

// 切换侧边栏
const toggleSidebar = (event: Event) => {
  event.stopPropagation()
  isCollapsed.value = !isCollapsed.value
}

// 退出登录
const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    authStore.logout()
    ElMessage.success('已退出登录')
    router.push('/')
  } catch {
    // 取消退出
  }
}

// 初始化认证状态
onMounted(() => {
  authStore.init()
})

// 监听路由变化，如果不是公开页面且未登录，跳转登录
watch(() => route.path, (path) => {
  if (!isPublicPage.value && !authStore.isLoggedIn) {
    router.push('/login')
  }
}, { immediate: true })
</script>

<template>
  <!-- 公开页面（首页、登录页）直接渲染 -->
  <template v-if="isPublicPage">
    <router-view v-slot="{ Component }">
      <transition name="fade" mode="out-in">
        <component :is="Component" v-if="Component" />
      </transition>
    </router-view>
  </template>

  <!-- 需要登录的应用页面 -->
  <template v-else-if="showAppLayout">
    <el-container class="app-container">
      <!-- 侧边栏 -->
      <el-aside class="app-sidebar" :style="{ width: sidebarWidth }">
        <!-- Logo区域 + 收起按钮 -->
        <div class="sidebar-header" :class="{ collapsed: isCollapsed }">
          <div class="header-logo" @click="handleNavigate(authStore.getDefaultRoute())">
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

        <!-- 用户信息 -->
        <div class="sidebar-footer" :class="{ collapsed: isCollapsed }">
          <el-dropdown trigger="click" placement="right">
            <div class="user-info" :class="{ centered: isCollapsed }">
              <div class="user-avatar">
                <el-icon :size="20"><DataAnalysis /></el-icon>
              </div>
              <transition name="slide-fade">
                <div v-show="!isCollapsed" class="user-details">
                  <span class="user-name">{{ authStore.userName }}</span>
                  <span class="user-role">{{ authStore.roleName }}</span>
                </div>
              </transition>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item disabled>
                  <span style="color: #909399;">当前角色：{{ authStore.roleName }}</span>
                </el-dropdown-item>
                <el-dropdown-item divided @click="handleLogout">
                  <el-icon><SwitchButton /></el-icon>
                  <span>退出登录</span>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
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

  <!-- 未登录时显示加载或空白 -->
  <template v-else>
    <div class="loading-container">
      <el-icon class="loading-icon" :size="48"><DataAnalysis /></el-icon>
      <p>正在验证登录状态...</p>
    </div>
  </template>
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

  .sidebar-footer {
    padding: var(--spacing-md);
    border-top: 1px solid rgba(255, 255, 255, 0.1);

    &.collapsed {
      .user-info {
        justify-content: center;
        padding: var(--spacing-sm);
      }
    }

    .user-info {
      display: flex;
      align-items: center;
      gap: var(--spacing-sm);
      padding: var(--spacing-sm) var(--spacing-md);
      border-radius: var(--border-radius-md);
      cursor: pointer;
      transition: background-color 0.3s;

      &:hover {
        background-color: rgba(255, 255, 255, 0.1);
      }

      &.centered {
        justify-content: center;
        padding: var(--spacing-sm);
      }

      .user-avatar {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        flex-shrink: 0;
      }

      .user-details {
        display: flex;
        flex-direction: column;
        gap: 2px;
        min-width: 0;

        .user-name {
          font-size: 13px;
          font-weight: 600;
          color: #ffffff;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }

        .user-role {
          font-size: 11px;
          color: rgba(255, 255, 255, 0.6);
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

// 加载容器
.loading-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
  color: #94a3b8;

  .loading-icon {
    animation: spin 2s linear infinite;
    color: #3b82f6;
    margin-bottom: 1rem;
  }

  p {
    font-size: 0.875rem;
  }
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
