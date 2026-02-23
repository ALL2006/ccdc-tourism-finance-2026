<script setup lang="ts">
import { ref, computed } from 'vue'
import { ElCard, ElSkeleton, ElAlert, ElTag, ElButton, ElIcon, ElText } from 'element-plus'
import { Loading, DocumentCopy } from '@element-plus/icons-vue'

interface Props {
  analysis?: string
  insights?: string[]
  loading?: boolean
  error?: string  // 新增：错误消息
}

const props = withDefaults(defineProps<Props>(), {
  loading: false,
  error: undefined  // 新增默认值
})

// 计算属性：是否显示错误
const showErrorAlert = computed(() => {
  return props.error && !props.loading
})

// 复制文本
const copyText = async (text: string) => {
  try {
    await navigator.clipboard.writeText(text)
    // 可以添加一个成功提示
  } catch (err) {
    console.error('复制失败', err)
  }
}
</script>

<template>
  <div class="ai-analysis">
    <el-card class="analysis-card">
      <template #header>
        <div class="card-header">
          <span class="card-title">🤖 AI智能分析</span>
          <el-button
            v-if="analysis && !loading"
            size="small"
            :icon="DocumentCopy"
            @click="copyText(analysis)"
          >
            复制
          </el-button>
        </div>
      </template>

      <!-- 加载状态 -->
      <el-skeleton v-if="loading" animated :rows="6">
        <template #template>
          <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 16px;">
            <el-skeleton-item variant="circle" style="width: 40px; height: 40px;" />
            <el-skeleton-item variant="text" style="width: 60%;" />
          </div>
          <el-skeleton-item variant="p" style="width: 100%;" :rows="6" />
        </template>
      </el-skeleton>

      <!-- 空状态 -->
      <el-empty
        v-else-if="!loading && !analysis && !error"
        description='点击"开始AI智能对比"获取AI分析报告'
        :image-size="120"
      />

      <!-- 错误状态 -->
      <el-alert
        v-else-if="showErrorAlert"
        type="warning"
        :closable="false"
        show-icon
      >
        <template #default>
          <div class="error-content">
            <p>{{ error }}</p>
            <el-text type="info" size="small">
              提示：可以先查看上方的对比表格，或稍后重试
            </el-text>
          </div>
        </template>
      </el-alert>

      <!-- 分析内容 -->
      <div v-else class="analysis-content">
        <!-- AI生成的分析文本 -->
        <div class="analysis-text" v-html="analysis?.replace(/\n/g, '<br>')"></div>
      </div>
    </el-card>

    <!-- 关键洞察 -->
    <el-card v-if="insights && insights.length > 0" class="insights-card">
      <template #header>
        <span class="card-title">💡 关键洞察</span>
      </template>

      <div class="insights-list">
        <div
          v-for="(insight, index) in insights"
          :key="index"
          class="insight-item"
        >
          <span class="insight-bullet">{{ index + 1 }}</span>
          <span class="insight-text">{{ insight }}</span>
        </div>
      </div>
    </el-card>

    <!-- 加载提示 -->
    <el-alert
      v-if="loading"
      type="info"
      :closable="false"
      show-icon
    >
      <template #default>
        <div class="loading-message">
          <el-icon class="is-loading" :size="16">
            <Loading />
          </el-icon>
          <span>AI正在分析数据，生成对比报告...</span>
        </div>
      </template>
    </el-alert>
  </div>
</template>

<style scoped lang="scss">
.ai-analysis {
  .analysis-card,
  .insights-card {
    margin-bottom: var(--spacing-md);

    :deep(.el-card__header) {
      padding: var(--spacing-md) var(--spacing-lg);
      border-bottom: 1px solid var(--border-lighter);
    }

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .card-title {
        font-size: 16px;
        font-weight: 600;
        color: var(--text-primary);
      }
    }
  }

  .analysis-content {
    .analysis-text {
      font-size: 14px;
      line-height: 1.8;
      color: var(--text-primary);
      white-space: pre-wrap;

      :deep(h1),
      :deep(h2),
      :deep(h3) {
        margin: var(--spacing-md) 0 var(--spacing-sm);
        font-weight: 600;
      }

      :deep(h2) {
        font-size: 16px;
        color: var(--text-primary);
        border-bottom: 1px solid var(--border-lighter);
        padding-bottom: var(--spacing-xs);
      }

      :deep(h3) {
        font-size: 15px;
        color: var(--text-regular);
      }

      :deep(p) {
        margin-bottom: var(--spacing-sm);
      }

      :deep(ul),
      :deep(ol) {
        margin: var(--spacing-sm) 0;
        padding-left: var(--spacing-lg);
      }

      :deep(li) {
        margin-bottom: var(--spacing-xs);
      }

      :deep(strong) {
        color: var(--el-color-primary);
        font-weight: 600;
      }
    }
  }

  .insights-list {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-sm);

    .insight-item {
      display: flex;
      align-items: flex-start;
      gap: var(--spacing-sm);
      padding: var(--spacing-sm);
      border-radius: var(--border-radius-sm);
      background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);

      .insight-bullet {
        flex-shrink: 0;
        width: 24px;
        height: 24px;
        border-radius: 50%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: #ffffff;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 12px;
        font-weight: 600;
      }

      .insight-text {
        flex: 1;
        font-size: 14px;
        line-height: 1.6;
        color: var(--text-primary);
      }
    }
  }

  .loading-message {
    display: flex;
    align-items: center;
    gap: var(--spacing-sm);
    font-size: 14px;
  }

  .error-content {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-xs);

    p {
      margin: 0;
      font-size: 14px;
    }
  }
}
</style>
