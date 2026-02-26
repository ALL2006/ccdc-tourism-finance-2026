<script setup lang="ts">
import { onMounted } from 'vue'
import {
  ElRow,
  ElCol,
  ElCard,
  ElTable,
  ElTableColumn,
  ElSelect,
  ElOption,
  ElPagination,
  ElSkeleton,
  ElTooltip,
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
  <div class="data-tables">
    <LoadingSpinner v-if="store.loading" text="正在加载数据表..." />

    <template v-else>
      <el-row :gutter="20">
        <!-- 表列表 -->
        <el-col :xs="24" :md="6">
          <el-card class="table-list-card">
            <template #header>
              <span class="card-title">数据表 ({{ store.tables.length }})</span>
            </template>
            <div class="table-list">
              <div
                v-for="table in store.tables"
                :key="table.name"
                :class="['table-item', { active: store.selectedTable === table.name }]"
                @click="store.handleTableSelect(table.name)"
              >
                <div class="table-icon">
                  <el-icon :size="20">
                    <component :is="getIcon(table.icon)" />
                  </el-icon>
                </div>
                <div class="table-info">
                  <div class="table-name">{{ table.display_name }}</div>
                  <div class="table-count">{{ table.record_count.toLocaleString() }} 条</div>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>

        <!-- 表数据 -->
        <el-col :xs="24" :md="18">
          <el-card>
            <template #header>
              <div class="table-header">
                <span class="card-title">{{ store.tables.find(t => t.name === store.selectedTable)?.display_name }}</span>
                <div class="table-actions">
                  <el-select
                    v-model="store.stockCodeFilter"
                    placeholder="按公司筛选"
                    clearable
                    style="width: 150px;"
                  >
                    <el-option
                      v-for="company in store.summary?.companies || []"
                      :key="company.stock_code"
                      :label="company.company_name"
                      :value="company.stock_code"
                    />
                  </el-select>
                </div>
              </div>
            </template>

            <el-skeleton :loading="store.tableLoading" :rows="10" animated>
              <el-table
                v-if="store.tableData"
                :data="store.tableData.data"
                stripe
                max-height="500"
                style="width: 100%"
              >
                <!-- 动态序号列 -->
                <el-table-column
                  type="index"
                  label="序号"
                  width="70"
                  :index="(index: number) => (store.tablePage - 1) * store.tablePageSize + index + 1"
                  fixed="left"
                />
                <el-table-column
                  v-for="column in store.tableData.columns.filter((c: string) => c !== 'id').slice(0, 8)"
                  :key="column"
                  :prop="column"
                  :label="store.getColumnLabel(column)"
                  min-width="120"
                >
                  <template #header>
                    <div class="column-header">
                      <span class="column-label">{{ store.getColumnLabel(column) }}</span>
                      <span class="column-name">{{ column }}</span>
                    </div>
                  </template>
                  <template #default="{ row }">
                    <el-tooltip :content="String(row[column])" placement="top" :disabled="!String(row[column]).length">
                      <span class="cell-value">{{ store.formatValue(row[column], column) }}</span>
                    </el-tooltip>
                  </template>
                </el-table-column>
              </el-table>

              <div class="pagination-container" v-if="store.tableData">
                <el-pagination
                  v-model:current-page="store.tablePage"
                  v-model:page-size="store.tablePageSize"
                  :total="store.tableData.total"
                  :page-sizes="[10, 20, 50, 100]"
                  layout="total, sizes, prev, pager, next, jumper"
                  @current-change="store.handlePageChange"
                  @size-change="store.handleSizeChange"
                />
              </div>
            </el-skeleton>
          </el-card>
        </el-col>
      </el-row>
    </template>
  </div>
</template>

<style scoped lang="scss">
.data-tables {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;

  .card-title {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
  }

  .table-list-card {
    .table-list {
      max-height: 600px;
      overflow-y: auto;

      .table-item {
        display: flex;
        align-items: center;
        gap: var(--spacing-sm);
        padding: var(--spacing-sm) var(--spacing-md);
        border-radius: var(--border-radius-md);
        cursor: pointer;
        transition: all 0.3s;
        margin-bottom: var(--spacing-xs);

        &:hover {
          background-color: var(--bg-color);
        }

        &.active {
          background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
          color: white;

          .table-count {
            color: rgba(255, 255, 255, 0.8);
          }
        }

        .table-icon {
          width: 36px;
          height: 36px;
          border-radius: var(--border-radius-md);
          background-color: var(--bg-color);
          display: flex;
          align-items: center;
          justify-content: center;
        }

        .table-info {
          flex: 1;

          .table-name {
            font-size: 14px;
            font-weight: 500;
          }

          .table-count {
            font-size: 12px;
            color: var(--text-secondary);
          }
        }
      }
    }
  }

  .table-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .pagination-container {
    display: flex;
    justify-content: flex-end;
    margin-top: var(--spacing-md);
    padding-top: var(--spacing-md);
    border-top: 1px solid var(--border-lighter);
  }

  .column-header {
    display: flex;
    flex-direction: column;
    gap: 2px;

    .column-label {
      font-weight: 600;
      color: var(--text-primary);
      font-size: 13px;
    }

    .column-name {
      font-size: 11px;
      color: var(--text-placeholder);
      font-weight: 400;
    }
  }

  .cell-value {
    display: inline-block;
    max-width: 150px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
}
</style>
