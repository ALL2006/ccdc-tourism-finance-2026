import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: '/investor/overview'
  },
  // 投资者模块 - 嵌套路由结构
  {
    path: '/investor',
    component: () => import('@/layouts/InvestorLayout.vue'),
    redirect: '/investor/overview',
    meta: { title: '投资者决策支持' },
    children: [
      {
        path: 'overview',
        name: 'InvestorOverview',
        component: () => import('@/views/investor/InvestorOverviewView.vue'),
        meta: { title: '公司概览' }
      },
      {
        path: 'financial',
        name: 'InvestorFinancial',
        component: () => import('@/views/investor/InvestorFinancialView.vue'),
        meta: { title: '财务分析' }
      },
      {
        path: 'comparison',
        name: 'InvestorComparison',
        component: () => import('@/views/investor/InvestorComparisonView.vue'),
        meta: { title: '公司对比' }
      },
      {
        path: 'chat',
        name: 'InvestorChat',
        component: () => import('@/views/investor/InvestorChatView.vue'),
        meta: { title: '智能问数' }
      }
    ]
  },
  // 企业管理者模块 - 嵌套路由结构
  {
    path: '/enterprise',
    component: () => import('@/layouts/EnterpriseLayout.vue'),
    redirect: '/enterprise/overview',
    meta: { title: '企业管理者诊断' },
    children: [
      {
        path: 'overview',
        name: 'EnterpriseOverview',
        component: () => import('@/views/enterprise/EnterpriseOverviewView.vue'),
        meta: { title: '健康概览' }
      },
      {
        path: 'diagnosis',
        name: 'EnterpriseDiagnosis',
        component: () => import('@/views/enterprise/EnterpriseDiagnosisView.vue'),
        meta: { title: '智能诊断' }
      },
      {
        path: 'esg',
        name: 'EnterpriseESG',
        component: () => import('@/views/enterprise/EnterpriseESGView.vue'),
        meta: { title: 'ESG评估' }
      },
      {
        path: 'report',
        name: 'EnterpriseReport',
        component: () => import('@/views/enterprise/EnterpriseReportView.vue'),
        meta: { title: '导出诊断报告' }
      }
    ]
  },
  // 监管机构模块 - 嵌套路由结构
  {
    path: '/regulator',
    component: () => import('@/layouts/RegulatorLayout.vue'),
    redirect: '/regulator/overview',
    meta: { title: '监管机构监控' },
    children: [
      {
        path: 'overview',
        name: 'RegulatorOverview',
        component: () => import('@/views/regulator/RegulatorOverviewView.vue'),
        meta: { title: '行业概览' }
      },
      {
        path: 'monitor',
        name: 'RegulatorMonitor',
        component: () => import('@/views/regulator/RegulatorMonitorView.vue'),
        meta: { title: '企业监控' }
      },
      {
        path: 'compliance',
        name: 'RegulatorCompliance',
        component: () => import('@/views/regulator/RegulatorComplianceView.vue'),
        meta: { title: '合规分析' }
      }
    ]
  },
  // 数据资产模块 - 嵌套路由结构
  {
    path: '/data',
    component: () => import('@/layouts/DataLayout.vue'),
    redirect: '/data/overview',
    meta: { title: '数据资产中心' },
    children: [
      {
        path: 'overview',
        name: 'DataOverview',
        component: () => import('@/views/data/DataOverviewView.vue'),
        meta: { title: '数据概览' }
      },
      {
        path: 'tables',
        name: 'DataTables',
        component: () => import('@/views/data/DataTablesView.vue'),
        meta: { title: '数据表浏览' }
      },
      {
        path: 'search',
        name: 'DataSearch',
        component: () => import('@/views/data/DataSearchView.vue'),
        meta: { title: '数据搜索' }
      },
      {
        path: 'schema',
        name: 'DataSchema',
        component: () => import('@/views/data/DataSchemaView.vue'),
        meta: { title: '表结构说明' }
      }
    ]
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
    redirect: '/investor/chat'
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
