<script setup lang="ts">
import { ref, nextTick, onMounted } from 'vue'
import {
  ElRow,
  ElCol,
  ElInput,
  ElButton,
  ElCard,
  ElTag,
  ElEmpty,
  ElMessage,
  ElScrollbar
} from 'element-plus'
import { ArrowLeft, Delete, Position, Loading } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import { chatApi, type ChatMessage } from '@/api/chat'

const router = useRouter()
const messages = ref<ChatMessage[]>([])
const inputMessage = ref('')
const loading = ref(false)
const sending = ref(false)
const chatScrollRef = ref<InstanceType<typeof ElScrollbar>>()
const sessionId = ref<string>('')

// 快捷问题列表
const quickQuestions = [
  '哪家公司的健康度最高？',
  '对比黄山和峨眉山的财务表现',
  '有哪些公司存在高风险？',
  '疫情后哪些公司恢复最快？',
  '列出营收增长超过10%的公司'
]

// 初始化欢迎消息
onMounted(() => {
  // 从 localStorage 恢复会话 ID
  const savedSessionId = localStorage.getItem('chat_session_id')
  if (savedSessionId) {
    sessionId.value = savedSessionId
  }
  addMessage('assistant', '您好！我是文旅企业运营数据智能体，您可以问我关于文旅企业财务分析的任何问题。比如："黄山旅游2024年的营收是多少？"')
})

// 添加消息到聊天记录
const addMessage = (role: 'user' | 'assistant', content: string) => {
  messages.value.push({
    id: `${Date.now()}-${Math.random().toString(36).slice(2, 11)}`,  // 修复：确保 ID 是纯数字字符串
    role,
    content,
    timestamp: new Date().toISOString()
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

// 发送消息
const sendMessage = async (message?: string | Event) => {
  // 防止 Event 对象被当作消息传递
  let msg = ''
  if (typeof message === 'string') {
    msg = message.trim()
  } else if (!message) {
    msg = inputMessage.value.trim()
  }
  // 如果 message 是 Event 对象或其他类型，忽略它，使用 inputMessage.value

  if (!msg) return

  // 添加用户消息
  console.log('[Chat] 发送消息:', msg)
  console.log('[Chat] 消息类型:', 'user')
  console.log('[Chat] 输入框内容:', inputMessage.value)
  console.log('[Chat] 消息长度:', msg?.length)
  addMessage('user', msg)
  inputMessage.value = ''
  sending.value = true

  try {
    console.log('[Chat] 准备发送API请求...')
    const response = await chatApi.sendMessage({
      message: msg,
      session_id: sessionId.value || undefined
    })
    console.log('[Chat] 收到完整响应:', response)
    console.log('[Chat] 响应.reply:', response.reply)
    console.log('[Chat] 响应.session_id:', response.session_id)

    // 保存返回的 session_id
    if (response.session_id) {
      sessionId.value = response.session_id
      localStorage.setItem('chat_session_id', response.session_id)
    }

    console.log('[Chat] 准备添加助手消息...')
    addMessage('assistant', response.reply)
  } catch (error) {
    console.error('[Chat] API请求失败:', error)
    console.error('[Chat] 错误详情:', error)
    ElMessage.error('发送消息失败，请稍后重试')
  } finally {
    console.log('[Chat] finally 块, sending.value = false')
    sending.value = false
  }
}

// 处理回车发送
const handleKeyPress = (e: KeyboardEvent) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    sendMessage(inputMessage.value) // 显式传递输入内容，防止 Event 对象传递
  }
}

// 清除对话
const clearChat = () => {
  messages.value = []
  sessionId.value = ''
  localStorage.removeItem('chat_session_id')
  addMessage('assistant', '对话已清除，您可以重新提问。')
}

// 返回首页
const goBack = () => {
  router.push('/')
}

// 快捷问题点击
const handleQuickQuestion = (question: string) => {
  sendMessage(question)
}
</script>

<template>
  <div class="chat-view fade-in">
    <!-- 页面头部 -->
    <div class="page-header">
      <ElButton :icon="ArrowLeft" @click="goBack">返回</ElButton>
      <h2 class="page-title">智能问数</h2>
      <ElButton :icon="Delete" @click="clearChat" style="margin-left: auto">清除对话</ElButton>
    </div>

    <ElRow :gutter="16" class="chat-container">
      <!-- 左侧：聊天区域 -->
      <ElCol :xs="24" :md="16" class="chat-col">
        <ElCard class="chat-card" shadow="never">
          <!-- 消息列表 -->
          <ElScrollbar ref="chatScrollRef" class="messages-container">
            <div v-if="messages.length === 0" class="empty-state">
              <ElEmpty description="开始对话吧！" :image-size="100" />
            </div>
            <div v-else class="messages-list">
              <div
                v-for="message in messages"
                :key="message.id"
                :class="['message-item', `message-${message.role}`]"
              >
                <div class="message-avatar">
                  <span v-if="message.role === 'assistant'" class="avatar-assistant">AI</span>
                  <span v-else class="avatar-user">我</span>
                </div>
                <div class="message-content">
                  <div class="message-text">{{ message.content }}</div>
                  <div class="message-time">
                    {{ new Date(message.timestamp).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) }}
                  </div>
                </div>
              </div>
              <!-- 加载中状态 -->
              <div v-if="sending" class="message-item message-assistant">
                <div class="message-avatar">
                  <span class="avatar-assistant">AI</span>
                </div>
                <div class="message-content">
                  <div class="message-loading">
                    <ElIcon class="is-loading"><Loading /></ElIcon>
                    <span>正在思考...</span>
                  </div>
                </div>
              </div>
            </div>
          </ElScrollbar>

          <!-- 输入区域 -->
          <div class="input-container">
            <ElInput
              v-model="inputMessage"
              type="textarea"
              :rows="2"
              placeholder="请输入您的问题..."
              :disabled="sending"
              @keydown="handleKeyPress"
            />
            <ElButton
              type="primary"
              :icon="Position"
              :loading="sending"
              :disabled="!inputMessage.trim()"
              @click="sendMessage(inputMessage)"
              class="send-button"
            >
              发送
            </ElButton>
          </div>
        </ElCard>
      </ElCol>

      <!-- 右侧：快捷问题 -->
      <ElCol :xs="24" :md="8" class="quick-col">
        <ElCard class="quick-card" shadow="never">
          <template #header>
            <span class="card-title">快捷问题</span>
          </template>
          <div class="quick-questions">
            <div
              v-for="(question, index) in quickQuestions"
              :key="index"
              class="quick-question-item"
              @click="handleQuickQuestion(question)"
            >
              {{ question }}
            </div>
          </div>
        </ElCard>

        <!-- 使用提示 -->
        <ElCard class="tips-card" shadow="never">
          <template #header>
            <span class="card-title">使用提示</span>
          </template>
          <div class="tips-content">
            <p>您可以询问以下类型的问题：</p>
            <ul>
              <li>单公司查询：黄山旅游的营收是多少？</li>
              <li>多公司对比：对比黄山和峨眉山的净利润</li>
              <li>筛选查询：有哪些公司现金流为负？</li>
              <li>文旅特色：疫情后哪些公司恢复最快？</li>
            </ul>
          </div>
        </ElCard>
      </ElCol>
    </ElRow>
  </div>
</template>

<style scoped lang="scss">
.chat-view {
  .page-header {
    display: flex;
    align-items: center;
    margin-bottom: var(--spacing-lg);

    .page-title {
      font-size: 20px;
      font-weight: 600;
      color: var(--text-primary);
      margin: 0 0 0 var(--spacing-md);
    }
  }

  .chat-container {
    .chat-col {
      margin-bottom: var(--spacing-md);
    }
  }

  .chat-card {
    height: calc(100vh - 180px);
    display: flex;
    flex-direction: column;

    :deep(.el-card__body) {
      flex: 1;
      display: flex;
      flex-direction: column;
      padding: 0;
      overflow: hidden;
    }

    .messages-container {
      flex: 1;
      padding: var(--spacing-md);

      .messages-list {
        .message-item {
          display: flex;
          gap: var(--spacing-sm);
          margin-bottom: var(--spacing-md);

          &.message-user {
            flex-direction: row-reverse;

            .message-content {
              align-items: flex-end;
            }
          }

          .message-avatar {
            flex-shrink: 0;

            .avatar-assistant,
            .avatar-user {
              display: flex;
              align-items: center;
              justify-content: center;
              width: 36px;
              height: 36px;
              border-radius: 50%;
              font-size: 12px;
              font-weight: 600;
            }

            .avatar-assistant {
              background: linear-gradient(135deg, #1890ff 0%, #52c41a 100%);
              color: white;
            }

            .avatar-user {
              background-color: var(--el-color-primary);
              color: white;
            }
          }

          .message-content {
            display: flex;
            flex-direction: column;
            gap: 4px;
            max-width: 70%;

            .message-text {
              padding: var(--spacing-sm) var(--spacing-md);
              border-radius: var(--border-radius-md);
              font-size: 14px;
              line-height: 1.6;
              white-space: pre-wrap;
              word-break: break-word;
            }

            .message-time {
              font-size: 12px;
              color: var(--text-placeholder);
            }

            .message-loading {
              display: flex;
              align-items: center;
              gap: var(--spacing-xs);
              padding: var(--spacing-sm) var(--spacing-md);
              color: var(--text-secondary);
            }
          }

          &.message-assistant .message-text {
            background-color: var(--bg-color);
            color: var(--text-primary);
          }

          &.message-user .message-text {
            background-color: var(--el-color-primary);
            color: white;
          }
        }
      }
    }

    .input-container {
      display: flex;
      gap: var(--spacing-sm);
      padding: var(--spacing-md);
      border-top: 1px solid var(--border-lighter);

      .send-button {
        align-self: flex-end;
      }
    }
  }

  .quick-card,
  .tips-card {
    margin-bottom: var(--spacing-md);

    .card-title {
      font-size: 16px;
      font-weight: 600;
      color: var(--text-primary);
    }
  }

  .quick-questions {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-sm);

    .quick-question-item {
      padding: var(--spacing-md);
      background-color: var(--bg-color);
      border-radius: var(--border-radius-md);
      font-size: 14px;
      color: var(--text-regular);
      cursor: pointer;
      transition: all 0.2s ease;

      &:hover {
        background-color: var(--color-tourism-light);
        color: var(--color-tourism-primary);
      }
    }
  }

  .tips-content {
    p {
      font-size: 14px;
      color: var(--text-primary);
      margin: 0 0 var(--spacing-sm) 0;
      font-weight: 500;
    }

    ul {
      margin: 0;
      padding-left: 20px;

      li {
        font-size: 13px;
        color: var(--text-regular);
        line-height: 1.8;
        margin-bottom: 4px;
      }
    }
  }
}
</style>
