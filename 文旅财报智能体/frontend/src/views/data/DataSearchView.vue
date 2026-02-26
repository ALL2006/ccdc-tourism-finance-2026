<script setup lang="ts">
import {
  ElCard,
  ElInput,
  ElButton,
  ElTag,
  ElEmpty
} from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import { useDataStore } from '@/stores/data'

const store = useDataStore()
</script>

<template>
  <div class="data-search">
    <el-card>
      <template #header>
        <span class="card-title">搜索数据</span>
      </template>
      <div class="search-container">
        <el-input
          v-model="store.searchKeyword"
          placeholder="输入公司名称或股票代码搜索..."
          size="large"
          clearable
          @keyup.enter="store.handleSearch"
        >
          <template #append>
            <el-button :icon="Search" :loading="store.searching" @click="store.handleSearch">
              搜索
            </el-button>
          </template>
        </el-input>
      </div>

      <div v-if="store.searchResults" class="search-results">
        <div class="results-header">
          <span>找到 {{ store.searchResults.total }} 条结果</span>
        </div>

        <div v-if="store.searchResults.results.length > 0" class="results-list">
          <el-card
            v-for="(result, index) in store.searchResults.results"
            :key="index"
            class="result-item"
            shadow="hover"
          >
            <div class="result-table">
              <el-tag>{{ result.table }}</el-tag>
            </div>
            <div class="result-content">
              <div v-for="(value, key) in result.data" :key="key" class="result-field">
                <span class="field-label">{{ key }}:</span>
                <span class="field-value">{{ value }}</span>
              </div>
            </div>
          </el-card>
        </div>

        <el-empty v-else description="未找到匹配的结果" />
      </div>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.data-search {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;

  .card-title {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
  }

  .search-container {
    max-width: 600px;
    margin: 0 auto var(--spacing-lg);
  }

  .search-results {
    .results-header {
      margin-bottom: var(--spacing-md);
      color: var(--text-secondary);
    }

    .results-list {
      .result-item {
        margin-bottom: var(--spacing-md);

        .result-table {
          margin-bottom: var(--spacing-sm);
        }

        .result-content {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
          gap: var(--spacing-sm);

          .result-field {
            .field-label {
              font-weight: 500;
              color: var(--text-secondary);
              margin-right: var(--spacing-xs);
            }

            .field-value {
              color: var(--text-primary);
            }
          }
        }
      }
    }
  }
}
</style>
