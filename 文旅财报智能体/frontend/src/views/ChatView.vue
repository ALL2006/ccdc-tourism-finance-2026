<script setup lang="ts">
import { ref, nextTick, onMounted, computed } from 'vue'
import {
  ElInput,
  ElButton,
  ElCard,
  ElTag,
  ElEmpty,
  ElMessage,
  ElScrollbar,
  ElIcon
} from 'element-plus'
import { ArrowLeft, Plus, Position, Loading, ChatDotRound } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import { chatApi, type ChatMessage } from '@/api/chat'
import MarkdownIt from 'markdown-it'

const router = useRouter()
const messages = ref<ChatMessage[]>([])
const inputMessage = ref('')
const sending = ref(false)
const chatScrollRef = ref<InstanceType<typeof ElScrollbar>>()
const sessionId = ref<string>('')
const currentAgent = ref<string>('')
const showQuickQuestions = ref(true)

// Markdown渲染器
const md = new MarkdownIt({
  html: false,
  linkify: true,
  typographer: true,
  breaks: true
})

// 快捷问题
const quickQuestions = [
  { text: '黄山旅游的ROE是多少？', type: 'finance' },
  { text: '峨眉山最近的股价走势？', type: 'market' },
  { text: '哪家公司健康度最高？', type: 'finance' },
  { text: '对比黄山和峨眉山的净利润', type: 'finance' },
  { text: '中青旅的ESG表现如何？', type: 'finance' },
  { text: '疫情后哪些公司恢复最快？', type: 'finance' }
]

// 计算当前Agent信息
const currentAgentInfo = computed(() => {
  if (!currentAgent.value) return null
  const info: Record<string, { name: string; color: string }> = {
    finance: { name: '财务分析', color: '#52c41a' },
    market: { name: '行情分析', color: '#1890ff' },
    router: { name: '分析中', color: '#faad14' }
  }
  return info[currentAgent.value] || null
})

// 欢迎消息
const welcomeMessage = `您好！我是文旅财报智能体，可以为您解答文旅企业的财务和行情问题。

**支持的查询类型：**
- 财务指标：营收、利润、ROE、ROA、负债率等
- 健康度评分：综合评估企业经营状况
- ESG分析：环境、社会、治理表现
- 行情数据：股价走势、成交量、涨跌幅

您可以直接用自然语言提问，例如："黄山旅游的财务表现如何？"`

// 初始化
onMounted(() => {
  const savedSessionId = localStorage.getItem('chat_session_id')
  if (savedSessionId) {
    sessionId.value = savedSessionId
  }
  addMessage('assistant', welcomeMessage)
})

// 添加消息
const addMessage = (role: 'user' | 'assistant', content: string, agent?: string) => {
  messages.value.push({
    id: `${Date.now()}-${Math.random().toString(36).slice(2, 11)}`,
    role,
    content,
    timestamp: new Date().toISOString(),
    agent
  })
  scrollToBottom()
}

// 滚动到底部
const scrollToBottom = async () => {
  await nextTick()
  const scrollWrap = chatScrollRef.value?.$el?.querySelector('.el-scrollbar__wrap')
  if (scrollWrap) {
    scrollWrap.scrollTop = scrollWrap.scrollHeight
  }
}

// 渲染Markdown
const renderMarkdown = (content: string) => {
  return md.render(content)
}

// 发送消息
const sendMessage = async (message?: string | Event) => {
  let msg = ''
  if (typeof message === 'string') {
    msg = message.trim()
  } else if (!message) {
    msg = inputMessage.value.trim()
  }

  if (!msg || sending.value) return

  // 隐藏快捷问题
  showQuickQuestions.value = false

  // 添加用户消息
  addMessage('user', msg)
  inputMessage.value = ''
  sending.value = true
  currentAgent.value = 'router'

  try {
    const response = await chatApi.sendMessage({
      message: msg,
      session_id: sessionId.value || undefined
    })

    if (response.session_id) {
      sessionId.value = response.session_id
      localStorage.setItem('chat_session_id', response.session_id)
    }

    // 检测Agent类型
    let detectedAgent = 'finance'
    if (response.reply.includes('股价') || response.reply.includes('行情') ||
        response.reply.includes('收盘') || response.reply.includes('涨跌') ||
        response.reply.includes('成交量') || response.reply.includes('K线')) {
      detectedAgent = 'market'
    } else if (response.reply.includes('可以为您解答以下两类问题')) {
      detectedAgent = 'unknown'
    }

    currentAgent.value = detectedAgent
    addMessage('assistant', response.reply, detectedAgent)

  } catch (error) {
    console.error('[Chat] API请求失败:', error)
    ElMessage.error('发送消息失败，请稍后重试')
  } finally {
    sending.value = false
    setTimeout(() => {
      currentAgent.value = ''
    }, 2000)
  }
}

// 回车发送
const handleKeyPress = (e: KeyboardEvent) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    sendMessage(inputMessage.value)
  }
}

// 新建对话
const newChat = () => {
  messages.value = []
  sessionId.value = ''
  localStorage.removeItem('chat_session_id')
  showQuickQuestions.value = true
  addMessage('assistant', welcomeMessage)
  ElMessage.success('已创建新对话')
}

// 返回
const goBack = () => {
  router.push('/investor')
}

// 快捷问题点击
const handleQuickQuestion = (question: string) => {
  sendMessage(question)
}

// 获取问题类型颜色
const getQuestionTypeColor = (type: string) => {
  return type === 'market' ? '#1890ff' : '#52c41a'
}
</script>

<template>
  <div class="chat-view">
    <!-- 顶部导航栏 -->
    <div class="chat-header">
      <div class="header-left">
        <ElButton text @click="goBack">
          <ElIcon><ArrowLeft /></ElIcon>
          返回
        </ElButton>
      </div>
      <div class="header-center">
        <ElIcon class="chat-icon"><ChatDotRound /></ElIcon>
        <span class="title">智能问数</span>
        <ElTag v-if="currentAgent && sending" :color="currentAgentInfo?.color" effect="light" size="small">
          {{ currentAgentInfo?.name }}
        </ElTag>
      </div>
      <div class="header-right">
        <ElButton type="primary" plain @click="newChat">
          <ElIcon><Plus /></ElIcon>
          新对话
        </ElButton>
      </div>
    </div>

    <!-- 主聊天区域 -->
    <div class="chat-main">
      <!-- 快捷问题区域 -->
      <transition name="slide-down">
        <div v-if="showQuickQuestions && messages.length <= 1" class="quick-questions-bar">
          <div class="quick-title">试试这些问题：</div>
          <div class="quick-tags">
            <ElTag
              v-for="(q, index) in quickQuestions"
              :key="index"
              :color="getQuestionTypeColor(q.type)"
              effect="plain"
              class="quick-tag"
              @click="handleQuickQuestion(q.text)"
            >
              {{ q.text }}
            </ElTag>
          </div>
        </div>
      </transition>

      <!-- 消息列表 -->
      <ElScrollbar ref="chatScrollRef" class="messages-container">
        <div v-if="messages.length === 0" class="empty-state">
          <ElEmpty description="开始对话吧！" :image-size="120" />
        </div>
        <div v-else class="messages-list">
          <div
            v-for="message in messages"
            :key="message.id"
            :class="['message-item', `message-${message.role}`]"
          >
            <!-- 用户头像 -->
            <div v-if="message.role === 'user'" class="avatar user-avatar">我</div>

            <!-- 消息内容 -->
            <div class="message-body">
              <!-- Agent标签 -->
              <div v-if="message.role === 'assistant' && message.agent && message.agent !== 'unknown'" class="agent-badge">
                <span class="agent-dot" :style="{ background: message.agent === 'market' ? '#1890ff' : '#52c41a' }"></span>
                {{ message.agent === 'market' ? '行情分析' : '财务分析' }}
              </div>

              <!-- Markdown内容 -->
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
            <div v-if="message.role === 'assistant'" class="avatar ai-avatar">AI</div>
          </div>

          <!-- 加载中 -->
          <div v-if="sending" class="message-item message-assistant">
            <div class="message-body">
              <div class="thinking-indicator">
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="thinking-text">正在{{ currentAgentInfo?.name || '思考' }}...</span>
              </div>
            </div>
            <div class="avatar ai-avatar">AI</div>
          </div>
        </div>
      </ElScrollbar>

      <!-- 输入区域 -->
      <div class="input-area">
        <div class="input-wrapper">
          <ElInput
            v-model="inputMessage"
            type="textarea"
            :rows="1"
            :autosize="{ minRows: 1, maxRows: 4 }"
            placeholder="输入您的问题，按Enter发送..."
            :disabled="sending"
            @keydown="handleKeyPress"
            class="chat-input"
          />
          <ElButton
            type="primary"
            :icon="Position"
            circle
            :loading="sending"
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
.chat-view {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
}

// 顶部导航
.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 24px;
  background: #fff;
  border-bottom: 1px solid #e8e8e8;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);

  .header-center {
    display: flex;
    align-items: center;
    gap: 8px;

    .chat-icon {
      font-size: 24px;
      color: #1890ff;
    }

    .title {
      font-size: 18px;
      font-weight: 600;
      color: #1a1a1a;
    }
  }
}

// 主聊天区域
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  max-width: 900px;
  width: 100%;
  margin: 0 auto;
  background: #fff;
  margin-top: 16px;
  margin-bottom: 16px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  overflow: hidden;
}

// 快捷问题
.quick-questions-bar {
  padding: 16px 24px;
  border-bottom: 1px solid #f0f0f0;
  background: #fafafa;

  .quick-title {
    font-size: 13px;
    color: #8c8c8c;
    margin-bottom: 12px;
  }

  .quick-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;

    .quick-tag {
      cursor: pointer;
      transition: all 0.2s;
      border: none;
      color: #fff;
      font-size: 13px;

      &:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
      }
    }
  }
}

// 消息容器
.messages-container {
  flex: 1;
  padding: 24px;

  .messages-list {
    .message-item {
      display: flex;
      gap: 12px;
      margin-bottom: 24px;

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
}

// 头像
.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 600;
  flex-shrink: 0;

  &.user-avatar {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: #fff;
  }

  &.ai-avatar {
    background: linear-gradient(135deg, #1890ff 0%, #52c41a 100%);
    color: #fff;
  }
}

// 消息体
.message-body {
  display: flex;
  flex-direction: column;
  gap: 4px;
  max-width: 70%;
}

// Agent标签
.agent-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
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

// 消息内容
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
  }
}

// 消息时间
.message-time {
  font-size: 11px;
  color: #bfbfbf;
}

// 思考动画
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
  0%, 80%, 100% {
    transform: scale(0.6);
    opacity: 0.5;
  }
  40% {
    transform: scale(1);
    opacity: 1;
  }
}

// 输入区域
.input-area {
  padding: 16px 24px;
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

// 过渡动画
.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.3s ease;
}

.slide-down-enter-from,
.slide-down-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

// Markdown样式
.message-content.assistant-content {
  :deep(h1), :deep(h2), :deep(h3) {
    margin: 16px 0 8px 0;
    font-weight: 600;
    color: #1a1a1a;
  }

  :deep(h1) { font-size: 18px; }
  :deep(h2) { font-size: 16px; }
  :deep(h3) { font-size: 15px; }

  :deep(p) {
    margin: 8px 0;
  }

  :deep(strong) {
    font-weight: 600;
    color: #1890ff;
  }

  :deep(ul), :deep(ol) {
    margin: 8px 0;
    padding-left: 20px;

    li {
      margin: 4px 0;
    }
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

  :deep(hr) {
    border: none;
    border-top: 1px solid #e8e8e8;
    margin: 16px 0;
  }
}

// 空状态
.empty-state {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
}
</style>
