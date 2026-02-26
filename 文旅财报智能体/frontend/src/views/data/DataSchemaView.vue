<script setup lang="ts">
import { onMounted } from 'vue'
import {
  ElRow,
  ElCol,
  ElCard,
  ElTag,
  ElIcon
} from 'element-plus'
import { Document, TrendCharts, Calendar, Money, Coin, DataAnalysis } from '@element-plus/icons-vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import { useDataStore } from '@/stores/data'

const store = useDataStore()

// 图标映射
const iconMap: Record<string, any> = {
  'document': Document,
  'trend-charts': TrendCharts,
  'data-analysis': DataAnalysis,
  'calendar': Calendar,
  'money': Money,
  'coin': Coin
}

const getIcon = (iconName: string) => {
  return iconMap[iconName] || Document
}

onMounted(() => {
  if (!store.tables.length) {
    store.init()
  }
})
</script>

<template>
  <div class="data-schema">
    <LoadingSpinner v-if="store.loading" text="正在加载表结构..." />

    <template v-else>
      <el-row :gutter="20">
        <el-col v-for="table in store.tables" :key="table.name" :xs="24" :md="12" :lg="8">
          <el-card class="schema-card" shadow="hover">
            <template #header>
              <div class="schema-header">
                <el-icon :size="20">
                  <component :is="getIcon(table.icon)" />
                </el-icon>
                <span>{{ table.display_name }}</span>
              </div>
            </template>
            <div class="schema-content">
              <p class="schema-desc">{{ table.description }}</p>
              <div class="schema-meta">
                <el-tag size="small" type="info">{{ table.record_count.toLocaleString() }} 条记录</el-tag>
                <el-tag size="small" type="success">{{ table.time_range }}</el-tag>
              </div>
              <div class="schema-columns">
                <span class="columns-label">主要字段:</span>
                <div class="columns-list">
                  <el-tag
                    v-for="column in table.columns.slice(0, 6)"
                    :key="column"
                    size="small"
                    style="margin: 2px;"
                  >
                    {{ column }}
                  </el-tag>
                  <el-tag v-if="table.columns.length > 6" size="small" type="info">
                    +{{ table.columns.length - 6 }} 更多
                  </el-tag>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </template>
  </div>
</template>

<style scoped lang="scss">
.data-schema {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;

  .schema-card {
    margin-bottom: var(--spacing-md);

    .schema-header {
      display: flex;
      align-items: center;
      gap: var(--spacing-sm);
      font-weight: 600;
    }

    .schema-content {
      .schema-desc {
        font-size: 14px;
        color: var(--text-regular);
        margin: 0 0 var(--spacing-sm) 0;
      }

      .schema-meta {
        display: flex;
        gap: var(--spacing-xs);
        margin-bottom: var(--spacing-sm);
      }

      .schema-columns {
        .columns-label {
          font-size: 13px;
          color: var(--text-secondary);
          display: block;
          margin-bottom: var(--spacing-xs);
        }

        .columns-list {
          display: flex;
          flex-wrap: wrap;
          gap: 4px;
        }
      }
    }
  }
}
</style>
