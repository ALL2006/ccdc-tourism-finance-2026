import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes: RouteRecordRaw[] = [
  // 首页 - 产品介绍
  {
    path: '/',
    name: 'Welcome',
    component: () => import('@/views/WelcomeView.vue'),
    meta: { title: '首页', public: true }
  },
  // 登录页
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginView.vue'),
    meta: { title: '登录', public: true }
  },
  // 投资者模块 - 嵌套路由结构
  {
    path: '/investor',
    component: () => import('@/layouts/InvestorLayout.vue'),
    redirect: '/investor/overview',
    meta: { title: '投资者决策支持', role: 'investor' },
    children: [
      {
        path: 'overview',
        name: 'InvestorOverview',
        component: () => import('@/views/investor/InvestorOverviewView.vue'),
        meta: { title: '投资概览', role: 'investor' }
      },
      {
        path: 'comparison',
        name: 'InvestorComparison',
        component: () => import('@/views/investor/InvestorComparisonView.vue'),
        meta: { title: '公司对比', role: 'investor' }
      },
      {
        path: 'chat',
        name: 'InvestorChat',
        component: () => import('@/views/investor/InvestorChatView.vue'),
        meta: { title: '智能问数', role: 'investor' }
      },
      {
        path: 'news',
        name: 'InvestorNews',
        component: () => import('@/views/investor/InvestorNewsView.vue'),
        meta: { title: '实时资讯', role: 'investor' }
      }
    ]
  },
  // 企业管理者模块 - 嵌套路由结构
  {
    path: '/enterprise',
    component: () => import('@/layouts/EnterpriseLayout.vue'),
    redirect: '/enterprise/overview',
    meta: { title: '企业管理者诊断', role: 'enterprise' },
    children: [
      {
        path: 'overview',
        name: 'EnterpriseOverview',
        component: () => import('@/views/enterprise/EnterpriseOverviewView.vue'),
        meta: { title: '健康概览', role: 'enterprise' }
      },
      {
        path: 'diagnosis',
        name: 'EnterpriseDiagnosis',
        component: () => import('@/views/enterprise/EnterpriseDiagnosisView.vue'),
        meta: { title: '智能诊断', role: 'enterprise' }
      },
      {
        path: 'esg',
        name: 'EnterpriseESG',
        component: () => import('@/views/enterprise/EnterpriseESGView.vue'),
        meta: { title: 'ESG评估', role: 'enterprise' }
      },
      {
        path: 'report',
        name: 'EnterpriseReport',
        component: () => import('@/views/enterprise/EnterpriseReportView.vue'),
        meta: { title: '导出诊断报告', role: 'enterprise' }
      }
    ]
  },
  // 监管机构模块 - 嵌套路由结构
  {
    path: '/regulator',
    component: () => import('@/layouts/RegulatorLayout.vue'),
    redirect: '/regulator/overview',
    meta: { title: '监管机构监控', role: 'regulator' },
    children: [
      {
        path: 'overview',
        name: 'RegulatorOverview',
        component: () => import('@/views/regulator/RegulatorOverviewView.vue'),
        meta: { title: '行业概览', role: 'regulator' }
      },
      {
        path: 'monitor',
        name: 'RegulatorMonitor',
        component: () => import('@/views/regulator/RegulatorMonitorView.vue'),
        meta: { title: '企业监控', role: 'regulator' }
      },
      {
        path: 'compliance',
        name: 'RegulatorCompliance',
        component: () => import('@/views/regulator/RegulatorComplianceView.vue'),
        meta: { title: '合规分析', role: 'regulator' }
      }
    ]
  },
  // 数据资产模块 - 仅开发者可访问
  {
    path: '/data',
    component: () => import('@/layouts/DataLayout.vue'),
    redirect: '/data/overview',
    meta: { title: '数据资产中心', role: 'developer' },
    children: [
      {
        path: 'overview',
        name: 'DataOverview',
        component: () => import('@/views/data/DataOverviewView.vue'),
        meta: { title: '数据概览', role: 'developer' }
      },
      {
        path: 'tables',
        name: 'DataTables',
        component: () => import('@/views/data/DataTablesView.vue'),
        meta: { title: '数据表浏览', role: 'developer' }
      },
      {
        path: 'search',
        name: 'DataSearch',
        component: () => import('@/views/data/DataSearchView.vue'),
        meta: { title: '数据搜索', role: 'developer' }
      },
      {
        path: 'schema',
        name: 'DataSchema',
        component: () => import('@/views/data/DataSchemaView.vue'),
        meta: { title: '表结构说明', role: 'developer' }
      }
    ]
  },
  // 404
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFoundView.vue'),
    meta: { title: '页面不存在', public: true }
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

// 路由守卫
router.beforeEach((to, _from, next) => {
  // 设置页面标题
  document.title = `${to.meta.title || '文旅财报智能体'} - 文旅企业运营数据智能体`

  // 公开页面直接放行
  if (to.meta.public) {
    next()
    return
  }

  // 需要登录的页面
  const authStore = useAuthStore()
  
  // 初始化认证状态（首次访问时）
  if (!authStore.isLoggedIn && localStorage.getItem('auth_token')) {
    authStore.init()
  }

  // 未登录，跳转登录页
  if (!authStore.isLoggedIn) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
    return
  }

  // 检查角色权限
  const requiredRole = to.meta.role as string
  if (requiredRole && !authStore.canAccess(to.path)) {
    // 无权限，跳转到默认页面
    next(authStore.getDefaultRoute())
    return
  }

  next()
})

export default router
