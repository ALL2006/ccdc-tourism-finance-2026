<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { DataBoard, DocumentChecked, Moon, Document } from '@element-plus/icons-vue'
import { useEnterpriseStore } from '@/stores/enterprise'
import { useCompanyStore } from '@/stores/company'

const route = useRoute()
const store = useEnterpriseStore()
const companyStore = useCompanyStore()

// 导航项配置
const navItems = [
  { path: '/enterprise/overview', title: '健康概览', icon: DataBoard },
  { path: '/enterprise/diagnosis', title: '智能诊断', icon: DocumentChecked },
  { path: '/enterprise/esg', title: 'ESG评估', icon: Moon },
  { path: '/enterprise/report', title: '导出诊断报告', icon: Document }
]

// 判断当前激活的导航项
const activeNav = computed(() => {
  return route.path
})

// 初始化
onMounted(() => {
  if (!store.selectedCompanyCode) {
    store.init()
  }
})
</script>

<template>
  <div class="enterprise-layout">
    <!-- 顶部水平导航 -->
    <nav class="horizontal-nav">
      <div class="nav-container">
        <!-- 左侧企业选择器 -->
        <div class="company-selector-nav">
          <el-select
            :model-value="store.selectedCompanyCode"
            @change="store.selectCompany"
            placeholder="选择企业"
            size="default"
            class="company-select"
          >
            <el-option
              v-for="company in companyStore.companies"
              :key="company.stock_code"
              :label="company.company_name"
              :value="company.stock_code"
            >
              <div class="company-option">
                <span class="company-name">{{ company.company_name }}</span>
                <span class="company-type">{{ company.company_type }}</span>
              </div>
            </el-option>
          </el-select>
        </div>

        <!-- 分隔线 -->
        <div class="nav-divider"></div>

        <!-- 导航项 -->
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
.enterprise-layout {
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
    gap: 8px;
    max-width: 1400px;
    margin: 0 auto;
  }

  // 企业选择器样式
  .company-selector-nav {
    margin-right: 16px;
    flex-shrink: 0;

    .company-select {
      width: 200px;

      :deep(.el-input__wrapper) {
        border-radius: 8px;
        box-shadow: 0 0 0 1px #dcdfe6 inset;
        transition: all 0.3s ease;

        &:hover {
          box-shadow: 0 0 0 1px #11998e inset;
        }

        &.is-focus {
          box-shadow: 0 0 0 1px #11998e inset, 0 0 0 3px rgba(17, 153, 142, 0.1);
        }
      }

      :deep(.el-input__inner) {
        font-weight: 500;
        color: #303133;
      }
    }

    .company-option {
      display: flex;
      justify-content: space-between;
      align-items: center;
      width: 100%;

      .company-name {
        font-weight: 500;
      }

      .company-type {
        font-size: 12px;
        color: #909399;
        margin-left: 8px;
      }
    }
  }

  // 分隔线
  .nav-divider {
    width: 1px;
    height: 32px;
    background: linear-gradient(180deg, transparent, #dcdfe6, transparent);
    margin-right: 16px;
  }

  .nav-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 12px 20px;
    font-size: 14px;
    font-weight: 500;
    color: var(--text-secondary, #606266);
    text-decoration: none;
    border-radius: 8px;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);

    &:hover {
      color: #11998e;
      background: linear-gradient(135deg, rgba(17, 153, 142, 0.08) 0%, rgba(56, 239, 125, 0.08) 100%);
      transform: translateY(-1px);
    }

    &.active {
      color: #ffffff;
      font-weight: 600;
      background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
      box-shadow: 0 4px 12px rgba(17, 153, 142, 0.35);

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
      flex-wrap: wrap;
    }

    .company-selector-nav {
      margin-right: 8px;
      order: -1;
      width: 100%;
      margin-bottom: 8px;

      .company-select {
        width: 100%;
      }
    }

    .nav-divider {
      display: none;
    }

    .nav-item {
      padding: 10px 14px;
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
