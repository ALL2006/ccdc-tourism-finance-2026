<script setup lang="ts">
import { onMounted, nextTick } from 'vue'
import {
  ElScrollbar, ElInput, ElButton, ElEmpty, ElTag, ElIcon
} from 'element-plus'
import { Position, Plus, ChatDotRound } from '@element-plus/icons-vue'
import { useInvestorStore } from '@/stores/investor'
import MarkdownIt from 'markdown-it'

const investorStore = useInvestorStore()

// 输入消息
const inputMessage = defineModel<string>('inputMessage', { default: '' })

// 滚动容器引用
const chatScrollRef = defineModel<InstanceType<typeof ElScrollbar> | null>('chatScrollRef', { default: null })

// Markdown渲染器
const md = new MarkdownIt({
  html: false,
  linkify: true,
  typographer: true,
  breaks: true
})

// 渲染Markdown
const renderMarkdown = (content: string) => {
  return md.render(content)
}

// 滚动到底部
const scrollToBottom = async () => {
  await nextTick()
  const scrollWrap = (chatScrollRef.value as any)?.$el?.querySelector('.el-scrollbar__wrap')
  if (scrollWrap) {
    scrollWrap.scrollTop = scrollWrap.scrollHeight
  }
}

// 发送消息
const sendMessage = async (message?: string | Event) => {
  let msg = ''
  if (typeof message === 'string') {
    msg = message.trim()
  } else if (!message) {
    msg = inputMessage.value.trim()
  }

  if (!msg || investorStore.chatSending) return

  inputMessage.value = ''
  await investorStore.sendMessage(msg)
  scrollToBottom()
}

// 处理回车发送
const handleKeyPress = (e: KeyboardEvent) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    sendMessage(inputMessage.value)
  }
}

// 获取问题类型颜色
const getQuestionTypeColor = (type: string) => {
  return type === 'market' ? '#1890ff' : '#52c41a'
}

// 初始化
onMounted(() => {
  investorStore.initChat()
})
</script>

<template>
  <div class="investor-chat">
    <div class="chat-container">
      <!-- 顶部工具栏 -->
      <div class="chat-toolbar">
        <div class="toolbar-left">
          <el-icon class="chat-icon"><ChatDotRound /></el-icon>
          <span class="toolbar-title">智能问数</span>
          <el-tag v-if="investorStore.currentAgent && investorStore.chatSending" size="small" effect="light">
            {{ investorStore.currentAgent === 'finance' ? '财务分析中...' : investorStore.currentAgent === 'market' ? '行情分析中...' : '分析中...' }}
          </el-tag>
        </div>
        <el-button type="primary" plain size="small" @click="investorStore.newChat">
          <el-icon><Plus /></el-icon>
          新对话
        </el-button>
      </div>

      <!-- 快捷问题区域 -->
      <transition name="slide-down">
        <div v-if="investorStore.showQuickQuestions && investorStore.chatMessages.length <= 1" class="quick-questions-bar">
          <span class="quick-title">试试这些问题：</span>
          <div class="quick-tags">
            <el-tag
              v-for="(q, index) in investorStore.quickQuestions"
              :key="index"
              :color="getQuestionTypeColor(q.type)"
              effect="plain"
              class="quick-tag"
              @click="sendMessage(q.text)"
            >
              {{ q.text }}
            </el-tag>
          </div>
        </div>
      </transition>

      <!-- 消息列表 -->
      <el-scrollbar ref="chatScrollRef" class="messages-container">
        <div v-if="investorStore.chatMessages.length === 0" class="empty-state">
          <el-empty description="开始对话吧！" :image-size="100" />
        </div>
        <div v-else class="messages-list">
          <div
            v-for="message in investorStore.chatMessages"
            :key="message.id"
            :class="['message-item', `message-${message.role}`]"
          >
            <!-- AI头像（左边） -->
            <div v-if="message.role === 'assistant'" class="avatar ai-avatar"></div>

            <!-- 用户头像（右边，通过flex-order控制） -->
            <div v-if="message.role === 'user'" class="avatar user-avatar"></div>

            <!-- 消息内容 -->
            <div class="message-body">
              <!-- Agent标签 -->
              <div v-if="message.role === 'assistant' && message.agent && message.agent !== 'unknown'" class="agent-badge">
                <span class="agent-dot" :style="{ background: message.agent === 'market' ? '#1890ff' : '#52c41a' }"></span>
                {{ message.agent === 'market' ? '行情分析' : '财务分析' }}
              </div>

              <!-- 内容 -->
              <div
                v-if="message.role === 'assistant'"
                class="message-content assistant-content"
                v-html="renderMarkdown(message.content)"
              ></div>
              <div v-else class="message-content user-content">
                {{ message.content }}
              </div>

              <!-- 时间 -->
              <div class="message-time">
                {{ new Date(message.timestamp).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) }}
              </div>
            </div>
          </div>

          <!-- 加载中 -->
          <div v-if="investorStore.chatSending" class="message-item message-assistant">
            <div class="avatar ai-avatar"></div>
            <div class="message-body">
              <div class="thinking-indicator">
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="thinking-text">正在{{ investorStore.currentAgent === 'finance' ? '财务分析' : investorStore.currentAgent === 'market' ? '行情分析' : '思考' }}...</span>
              </div>
            </div>
          </div>
        </div>
      </el-scrollbar>

      <!-- 输入区域 -->
      <div class="input-area">
        <div class="input-wrapper">
          <el-input
            v-model="inputMessage"
            type="textarea"
            :rows="1"
            :autosize="{ minRows: 1, maxRows: 4 }"
            placeholder="输入您的问题，按Enter发送..."
            :disabled="investorStore.chatSending"
            @keydown="handleKeyPress"
            class="chat-input"
          />
          <el-button
            type="primary"
            :icon="Position"
            circle
            :loading="investorStore.chatSending"
            :disabled="!inputMessage.trim()"
            @click="sendMessage(inputMessage)"
            class="send-btn"
          />
        </div>
        <div class="input-hint">
          支持：财务分析 · 行情查询 · 公司对比 · ESG评分
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.investor-chat {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;

  .chat-container {
    flex: 1;
    display: flex;
    flex-direction: column;
    background: #fff;
    border-radius: 12px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
    overflow: hidden;
    min-height: 0;
  }

  .chat-toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 20px;
    border-bottom: 1px solid #f0f0f0;
    background: #fafafa;

    .toolbar-left {
      display: flex;
      align-items: center;
      gap: 8px;

      .chat-icon {
        font-size: 20px;
        color: #1890ff;
      }

      .toolbar-title {
        font-size: 16px;
        font-weight: 600;
        color: #1a1a1a;
      }
    }
  }

  .quick-questions-bar {
    padding: 12px 20px;
    border-bottom: 1px solid #f0f0f0;
    background: #fafafa;

    .quick-title {
      font-size: 12px;
      color: #8c8c8c;
      margin-right: 12px;
    }

    .quick-tags {
      display: inline-flex;
      flex-wrap: wrap;
      gap: 8px;

      .quick-tag {
        cursor: pointer;
        transition: all 0.2s;
        border: none;
        color: #fff;
        font-size: 12px;

        &:hover {
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        }
      }
    }
  }

  .messages-container {
    flex: 1;
    padding: 20px;
    overflow-y: auto;
  }

  .messages-list {
    .message-item {
      display: flex;
      gap: 12px;
      margin-bottom: 20px;

      &.message-user {
        flex-direction: row-reverse;

        .message-body {
          align-items: flex-end;
        }
      }

      &.message-assistant {
        .message-body {
          align-items: flex-start;
        }
      }
    }
  }

  .avatar {
    width: 40px;
    height: 40px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    font-weight: 600;
    flex-shrink: 0;
    box-shadow: 0 3px 10px rgba(0, 0, 0, 0.12);
    position: relative;

    &.user-avatar {
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

      &::before {
        content: '';
        width: 16px;
        height: 16px;
        background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='white'%3E%3Cpath d='M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z'/%3E%3C/svg%3E") center/contain no-repeat;
      }
    }

    &.ai-avatar {
      background: linear-gradient(135deg, #00c6fb 0%, #005bea 100%);

      &::before {
        content: '';
        width: 20px;
        height: 20px;
        background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='white'%3E%3Cpath d='M12 2a2 2 0 012 2c0 .74-.4 1.39-1 1.73V7h1a7 7 0 017 7h1a1 1 0 011 1v3a1 1 0 01-1 1h-1v1a2 2 0 01-2 2H5a2 2 0 01-2-2v-1H2a1 1 0 01-1-1v-3a1 1 0 011-1h1a7 7 0 017-7h1V5.73c-.6-.34-1-.99-1-1.73a2 2 0 012-2zm-4 9a1 1 0 100 2 1 1 0 000-2zm8 0a1 1 0 100 2 1 1 0 000-2zm-4 4a4 4 0 01-4-4h8a4 4 0 01-4 4z'/%3E%3C/svg%3E") center/contain no-repeat;
      }
    }
  }

  .message-body {
    display: flex;
    flex-direction: column;
    gap: 4px;
    max-width: 70%;
  }

  .agent-badge {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 11px;
    color: #8c8c8c;
    padding: 2px 8px;
    background: #f5f5f5;
    border-radius: 10px;
    width: fit-content;

    .agent-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
    }
  }

  .message-content {
    padding: 12px 16px;
    border-radius: 12px;
    font-size: 14px;
    line-height: 1.7;

    &.user-content {
      background: linear-gradient(135deg, #1890ff 0%, #36cfc9 100%);
      color: #fff;
      border-bottom-right-radius: 4px;
    }

    &.assistant-content {
      background: #f8f9fa;
      color: #2c3e50;
      border-bottom-left-radius: 4px;
      font-size: 13px;
      line-height: 1.8;

      // 一级标题 - 主要分析维度（如：财务分析、行情分析）
      :deep(h1) {
        margin: 16px 0 12px 0;
        padding: 8px 16px;
        font-size: 17px;
        font-weight: 700;
        color: #fff;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 8px;
        letter-spacing: 1px;

        &:first-child {
          margin-top: 0;
        }
      }

      // 二级标题 - 分析模块（如：关键洞察、AI智能分析）
      :deep(h2) {
        margin: 14px 0 10px 0;
        padding: 6px 12px;
        font-size: 15px;
        font-weight: 600;
        color: #1890ff;
        background: linear-gradient(90deg, rgba(24, 144, 255, 0.1) 0%, transparent 100%);
        border-left: 3px solid #1890ff;
        border-radius: 0 6px 6px 0;
      }

      // 三级标题 - 子项标题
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

      :deep(h4) {
        margin: 10px 0 6px 0;
        font-size: 13px;
        font-weight: 600;
        color: #fa8c16;
      }

      :deep(p) {
        margin: 8px 0;
        color: #4a5568;
      }

      // 重点强调文字
      :deep(strong) {
        font-weight: 600;
        color: #e74c3c;
        background: linear-gradient(90deg, rgba(231, 76, 60, 0.1) 0%, transparent 100%);
        padding: 0 4px;
        border-radius: 2px;
      }

      // 数值高亮
      :deep(em) {
        font-style: normal;
        color: #9b59b6;
        font-weight: 500;
      }

      // 列表样式
      :deep(ul), :deep(ol) {
        margin: 10px 0;
        padding-left: 24px;

        li {
          margin: 6px 0;
          color: #4a5568;
          line-height: 1.7;

          &::marker {
            color: #1890ff;
            font-weight: 600;
          }
        }
      }

      // 美化表格
      :deep(table) {
        width: 100%;
        border-collapse: collapse;
        margin: 14px 0;
        font-size: 12px;
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

        thead {
          th {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #fff;
            font-weight: 600;
            padding: 10px 14px;
            text-align: left;
            font-size: 12px;
            letter-spacing: 0.5px;
            border: none;
          }
        }

        tbody {
          tr {
            transition: background 0.2s;

            &:nth-child(even) {
              background: #f8f9fa;
            }

            &:nth-child(odd) {
              background: #fff;
            }

            &:hover {
              background: rgba(102, 126, 234, 0.05);
            }
          }

          td {
            padding: 10px 14px;
            border: none;
            border-bottom: 1px solid #eee;
            color: #4a5568;

            // 数值列右对齐
            &:not(:first-child) {
              text-align: right;
              font-family: 'SF Mono', 'Monaco', 'Inconsolata', monospace;
              font-size: 12px;
            }

            // 第一列（通常是名称/指标）加粗
            &:first-child {
              font-weight: 500;
              color: #2c3e50;
            }
          }
        }
      }

      // 代码块
      :deep(code) {
        background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
        color: #1abc9c;
        padding: 2px 8px;
        border-radius: 4px;
        font-family: 'SF Mono', 'Monaco', 'Inconsolata', monospace;
        font-size: 12px;
      }

      :deep(pre) {
        background: #2c3e50;
        padding: 14px 16px;
        border-radius: 8px;
        overflow-x: auto;
        margin: 12px 0;

        code {
          background: transparent;
          color: #ecf0f1;
          padding: 0;
          font-size: 12px;
          line-height: 1.6;
        }
      }

      // 引用块
      :deep(blockquote) {
        border-left: 4px solid #3498db;
        padding: 10px 16px;
        margin: 12px 0;
        background: linear-gradient(90deg, rgba(52, 152, 219, 0.08) 0%, transparent 100%);
        border-radius: 0 8px 8px 0;
        color: #34495e;
        font-style: italic;

        p {
          margin: 0;
        }
      }

      // 分割线
      :deep(hr) {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent 0%, #ddd 50%, transparent 100%);
        margin: 16px 0;
      }
    }
  }

  .message-time {
    font-size: 11px;
    color: #bfbfbf;
  }

  .thinking-indicator {
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 12px 16px;
    background: #f5f5f5;
    border-radius: 12px;

    .dot {
      width: 8px;
      height: 8px;
      background: #1890ff;
      border-radius: 50%;
      animation: bounce 1.4s ease-in-out infinite both;

      &:nth-child(1) { animation-delay: -0.32s; }
      &:nth-child(2) { animation-delay: -0.16s; }
      &:nth-child(3) { animation-delay: 0s; }
    }

    .thinking-text {
      margin-left: 8px;
      color: #8c8c8c;
      font-size: 13px;
    }
  }

  @keyframes bounce {
    0%, 80%, 100% { transform: scale(0.6); opacity: 0.5; }
    40% { transform: scale(1); opacity: 1; }
  }

  .input-area {
    padding: 16px 20px;
    border-top: 1px solid #f0f0f0;
    background: #fff;

    .input-wrapper {
      display: flex;
      align-items: flex-end;
      gap: 12px;

      .chat-input {
        flex: 1;

        :deep(.el-textarea__inner) {
          border-radius: 20px;
          padding: 10px 16px;
          font-size: 14px;
          resize: none;
          border: 1px solid #e8e8e8;

          &:focus {
            border-color: #1890ff;
            box-shadow: 0 0 0 2px rgba(24, 144, 255, 0.1);
          }
        }
      }

      .send-btn {
        flex-shrink: 0;
        width: 40px;
        height: 40px;
      }
    }

    .input-hint {
      margin-top: 8px;
      font-size: 12px;
      color: #bfbfbf;
      text-align: center;
    }
  }

  .empty-state {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 100%;
  }
}

.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.3s ease;
}

.slide-down-enter-from,
.slide-down-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}
</style>
