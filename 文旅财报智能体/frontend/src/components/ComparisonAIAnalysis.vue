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
          <span class="card-title"><span class="title-icon">🤖</span><span class="title-text">AI智能分析</span></span>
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
        <span class="card-title"><span class="title-icon">💡</span><span class="title-text">关键洞察</span></span>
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
    border-radius: var(--border-radius-lg);
    overflow: hidden;

    :deep(.el-card__header) {
      padding: 14px 20px;
      background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
      border-bottom: 1px solid var(--border-lighter);
      display: flex;
      align-items: center;
      height: 46px; // 固定header高度
    }

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .card-title {
        font-size: 18px;
        font-weight: 700;
        color: var(--text-primary);
        display: flex;
        align-items: center;
        gap: 8px;

        &::before {
          content: '';
          width: 4px;
          height: 18px;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          border-radius: 2px;
        }
      }
    }

    // 直接在header中的card-title样式
    .card-title {
      font-size: 18px;
      font-weight: 700;
      color: var(--text-primary);
      display: inline-flex;
      align-items: center;
      gap: 8px;
      line-height: 1;
      height: 18px; // 固定高度确保对齐

      .title-icon {
        font-size: 18px;
        line-height: 1;
        height: 18px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
      }

      .title-text {
        font-size: 18px;
        line-height: 1;
        height: 18px;
        display: inline-flex;
        align-items: center;
        flex-shrink: 0;
      }

      &::before {
        content: '';
        width: 4px;
        height: 18px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 2px;
        flex-shrink: 0;
      }
    }
  }

  // AI分析卡片特殊样式
  .analysis-card {
    .card-title::before {
      background: linear-gradient(135deg, #00c6fb 0%, #005bea 100%) !important;
    }
  }

  // 关键洞察卡片特殊样式
  .insights-card {
    .card-title::before {
      background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%) !important;
    }
  }

  .analysis-content {
    .analysis-text {
      font-size: 14px;
      line-height: 1.9;
      color: var(--text-regular);
      white-space: pre-wrap;

      :deep(h1) {
        margin: 20px 0 12px 0;
        padding: 10px 16px;
        font-size: 17px;
        font-weight: 700;
        color: #fff;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 8px;

        &:first-child {
          margin-top: 0;
        }
      }

      :deep(h2) {
        margin: 16px 0 10px 0;
        padding: 8px 14px;
        font-size: 15px;
        font-weight: 600;
        color: #1890ff;
        background: linear-gradient(90deg, rgba(24, 144, 255, 0.1) 0%, transparent 100%);
        border-left: 3px solid #1890ff;
        border-radius: 0 6px 6px 0;
      }

      :deep(h3) {
        margin: 12px 0 8px 0;
        padding: 4px 10px;
        font-size: 14px;
        font-weight: 600;
        color: #52c41a;
        background: rgba(82, 196, 26, 0.08);
        border-radius: 4px;
        display: inline-block;
      }

      :deep(p) {
        margin-bottom: 10px;
        color: #4a5568;
      }

      :deep(ul),
      :deep(ol) {
        margin: 10px 0;
        padding-left: 24px;

        li {
          margin: 6px 0;
          color: #4a5568;
          line-height: 1.7;

          &::marker {
            color: #1890ff;
          }
        }
      }

      :deep(strong) {
        color: #e74c3c;
        font-weight: 600;
        background: linear-gradient(90deg, rgba(231, 76, 60, 0.1) 0%, transparent 100%);
        padding: 0 4px;
        border-radius: 2px;
      }

      :deep(table) {
        width: 100%;
        border-collapse: collapse;
        margin: 14px 0;
        font-size: 12px;
        border-radius: 8px;
        overflow: hidden;

        th {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: #fff;
          font-weight: 600;
          padding: 10px 14px;
          text-align: left;
        }

        td {
          padding: 10px 14px;
          border-bottom: 1px solid #eee;

          &:first-child {
            font-weight: 500;
            color: #2c3e50;
          }
        }

        tr:nth-child(even) td {
          background: #f8f9fa;
        }
      }
    }
  }

  .insights-list {
    display: flex;
    flex-direction: column;
    gap: 12px;

    .insight-item {
      display: flex;
      align-items: flex-start;
      gap: 12px;
      padding: 14px;
      border-radius: var(--border-radius-md);
      background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
      border: 1px solid #eee;
      transition: all 0.3s ease;

      &:hover {
        border-color: rgba(240, 147, 251, 0.3);
        box-shadow: 0 4px 12px rgba(240, 147, 251, 0.1);
        transform: translateX(4px);
      }

      .insight-bullet {
        flex-shrink: 0;
        width: 28px;
        height: 28px;
        border-radius: 50%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: #ffffff;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 13px;
        font-weight: 700;
        box-shadow: 0 3px 8px rgba(102, 126, 234, 0.3);
      }

      .insight-text {
        flex: 1;
        font-size: 14px;
        line-height: 1.7;
        color: var(--text-primary);
        font-weight: 500;
      }
    }
  }

  .loading-message {
    display: flex;
    align-items: center;
    gap: var(--spacing-sm);
    font-size: 14px;
    font-weight: 500;
    color: var(--el-color-primary);
  }

  .error-content {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-xs);

    p {
      margin: 0;
      font-size: 14px;
      font-weight: 500;
    }
  }
}
</style>
