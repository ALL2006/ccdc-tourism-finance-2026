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
            <!-- 用户头像 -->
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

            <!-- AI头像 -->
            <div v-if="message.role === 'assistant'" class="avatar ai-avatar"></div>
          </div>

          <!-- 加载中 -->
          <div v-if="investorStore.chatSending" class="message-item message-assistant">
            <div class="message-body">
              <div class="thinking-indicator">
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="thinking-text">正在{{ investorStore.currentAgent === 'finance' ? '财务分析' : investorStore.currentAgent === 'market' ? '行情分析' : '思考' }}...</span>
              </div>
            </div>
            <div class="avatar ai-avatar"></div>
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
      background: #f5f5f5;
      color: #1a1a1a;
      border-bottom-left-radius: 4px;

      :deep(h1), :deep(h2), :deep(h3) {
        margin: 12px 0 8px 0;
        font-weight: 600;
        color: #1a1a1a;
      }

      :deep(h1) { font-size: 18px; }
      :deep(h2) { font-size: 16px; }
      :deep(h3) { font-size: 15px; }

      :deep(p) { margin: 8px 0; }

      :deep(strong) {
        font-weight: 600;
        color: #1890ff;
      }

      :deep(ul), :deep(ol) {
        margin: 8px 0;
        padding-left: 20px;
        li { margin: 4px 0; }
      }

      :deep(table) {
        width: 100%;
        border-collapse: collapse;
        margin: 12px 0;

        th, td {
          border: 1px solid #e8e8e8;
          padding: 8px 12px;
          text-align: left;
        }

        th {
          background: #fafafa;
          font-weight: 600;
        }

        tr:nth-child(even) {
          background: #fafafa;
        }
      }

      :deep(code) {
        background: #f0f0f0;
        padding: 2px 6px;
        border-radius: 4px;
        font-family: monospace;
        font-size: 13px;
      }

      :deep(blockquote) {
        border-left: 3px solid #1890ff;
        padding-left: 12px;
        margin: 8px 0;
        color: #8c8c8c;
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
