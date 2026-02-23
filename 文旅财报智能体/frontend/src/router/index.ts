import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: '/investor'
  },
  {
    path: '/investor',
    name: 'Investor',
    component: () => import('@/views/InvestorView.vue'),
    meta: { title: '投资者决策支持' }
  },
  {
    path: '/enterprise',
    name: 'Enterprise',
    component: () => import('@/views/EnterpriseView.vue'),
    meta: { title: '企业管理者诊断' }
  },
  {
    path: '/regulator',
    name: 'Regulator',
    component: () => import('@/views/RegulatorView.vue'),
    meta: { title: '监管机构监控' }
  },
  {
    path: '/data',
    name: 'Data',
    component: () => import('@/views/DataView.vue'),
    meta: { title: '数据资产中心' }
  },
  // 保留原有路由作为子页面访问（不在导航中显示）
  {
    path: '/analysis',
    name: 'Analysis',
    component: () => import('@/views/AnalysisView.vue'),
    meta: { title: '运营评估' }
  },
  {
    path: '/chat',
    name: 'Chat',
    component: () => import('@/views/ChatView.vue'),
    meta: { title: '智能问答' }
  },
  {
    path: '/report',
    name: 'Report',
    component: () => import('@/views/ReportView.vue'),
    meta: { title: '报告生成' }
  },
  {
    path: '/esg',
    name: 'ESG',
    component: () => import('@/views/ESGView.vue'),
    meta: { title: 'ESG分析' }
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

// 设置页面标题
router.beforeEach((to, _from, next) => {
  document.title = `${to.meta.title || '文旅财报智能体'} - 文旅企业运营数据智能体`
  next()
})

export default router
