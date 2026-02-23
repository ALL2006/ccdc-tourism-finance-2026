<script setup lang="ts">
import { ref, computed, onMounted, nextTick } from 'vue'
import {
  ElRow, ElCol, ElCard, ElForm, ElFormItem, ElSlider, ElSelect, ElButton,
  ElTabs, ElTabPane, ElEmpty, ElMessage, ElAlert, ElInput, ElScrollbar, ElIcon, ElTag
} from 'element-plus'
import { Position, Loading, Delete, Plus, ChatDotRound } from '@element-plus/icons-vue'
import CompanyCardEnhanced from '@/components/CompanyCardEnhanced.vue'
import ComparisonView from '@/components/ComparisonView.vue'
import ComparisonTable from '@/components/ComparisonTable.vue'
import ComparisonAIAnalysis from '@/components/ComparisonAIAnalysis.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import { useCompanyStore } from '@/stores/company'
import { analysisApi } from '@/api/analysis'
import { chatApi, type ChatMessage } from '@/api/chat'
import apiClient from '@/api'
import MarkdownIt from 'markdown-it'

const companyStore = useCompanyStore()

// 筛选表单
const filterForm = ref({
  minHealthScore: 0,
  revenueRange: '',
  growthRateRange: ''
})

// 当前激活的标签页
const activeTab = ref('companies')

// 加载状态
const loading = ref(false)

// 公司数据（带健康度）
const companiesData = ref<Array<{
  company: typeof companyStore.companies[number]
  healthScore?: number
  healthLevel?: string
  revenue?: number
  revenueGrowth?: number
  netProfit?: number
  roe?: number
}>>([])

// ==================== 聊天功能状态 ====================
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

// 渲染Markdown
const renderMarkdown = (content: string) => {
  return md.render(content)
}

// 快捷问题列表（分类）
const quickQuestions = [
  { text: '黄山旅游的ROE是多少？', type: 'finance' },
  { text: '峨眉山最近的股价走势？', type: 'market' },
  { text: '哪家公司健康度最高？', type: 'finance' },
  { text: '对比黄山和峨眉山的净利润', type: 'finance' },
  { text: '中青旅的ESG表现如何？', type: 'finance' },
  { text: '疫情后哪些公司恢复最快？', type: 'finance' }
]

// 获取问题类型颜色
const getQuestionTypeColor = (type: string) => {
  return type === 'market' ? '#1890ff' : '#52c41a'
}

// ==================== 计算属性 ====================
const filteredCompanies = computed(() => {
  return companiesData.value.filter(item => {
    if (filterForm.value.minHealthScore > 0 && item.healthScore !== undefined) {
      if (item.healthScore < filterForm.value.minHealthScore) return false
    }
    if (filterForm.value.revenueRange) {
      const revenue = item.revenue || 0
      const revenueInYi = revenue / 100000000
      if (filterForm.value.revenueRange === '0-5' && (revenueInYi < 0 || revenueInYi > 5)) return false
      if (filterForm.value.revenueRange === '5-10' && (revenueInYi <= 5 || revenueInYi > 10)) return false
      if (filterForm.value.revenueRange === '10-20' && (revenueInYi <= 10 || revenueInYi > 20)) return false
      if (filterForm.value.revenueRange === '20-50' && (revenueInYi <= 20 || revenueInYi > 50)) return false
      if (filterForm.value.revenueRange === '50-100' && (revenueInYi <= 50 || revenueInYi > 100)) return false
      if (filterForm.value.revenueRange === '100+' && revenueInYi <= 100) return false
    }
    if (filterForm.value.growthRateRange) {
      const growth = item.revenueGrowth || 0
      if (filterForm.value.growthRateRange === 'positive' && growth <= 0) return false
      if (filterForm.value.growthRateRange === 'high' && growth <= 20) return false
    }
    return true
  })
})

// ==================== 公司数据加载 ====================
const loadCompaniesData = async () => {
  loading.value = true
  try {
    const promises = companyStore.companies.map(async (company) => {
      try {
        const result = await analysisApi.getFullAnalysis({ stock_code: company.stock_code })
        let revenue = 0
        if (result.financial.revenue !== undefined && result.financial.revenue !== null) {
          revenue = result.financial.revenue
        } else if (result.financial.profitability?.revenue) {
          revenue = result.financial.profitability.revenue
        }
        let netProfit = 0
        if (result.financial.net_profit !== undefined && result.financial.net_profit !== null) {
          netProfit = result.financial.net_profit
        } else if (result.financial.profitability?.net_margin && result.financial.profitability?.revenue) {
          netProfit = result.financial.profitability.revenue * result.financial.profitability.net_margin / 100
        }
        return {
          company,
          healthScore: result.financial.health_score,
          healthLevel: result.financial.health_level,
          revenue: revenue,
          revenueGrowth: result.financial.growth?.revenue_growth || 0,
          netProfit: netProfit,
          roe: result.financial.profitability?.roe
        }
      } catch (error) {
        return { company }
      }
    })
    companiesData.value = await Promise.all(promises)
  } catch (error) {
    ElMessage.error('加载公司数据失败')
  } finally {
    loading.value = false
  }
}

// ==================== 筛选功能 ====================
const applyFilter = () => {
  activeTab.value = 'companies'
}

const resetFilter = () => {
  filterForm.value = {
    minHealthScore: 0,
    revenueRange: '',
    growthRateRange: ''
  }
}

// ==================== 跳转功能 ====================
const goToAnalysis = (stockCode: string) => {
  // 可以扩展为打开详情对话框或其他方式
  console.log('查看公司详情:', stockCode)
}

// ==================== 对比功能 ====================
const comparisonState = ref({
  isActive: false,
  loading: false,
  data: null as any,
  aiAnalysis: null as string | null,
  insights: null as string[] | null,
  error: null as string | null
})

const startComparison = async (params: { stockCodes: string[]; template: string }) => {
  comparisonState.value.isActive = true
  comparisonState.value.loading = true
  comparisonState.value.error = null

  try {
    const dataResponse = await apiClient.post('/comparison/data', {
      stock_codes: params.stockCodes
    })
    comparisonState.value.data = dataResponse.comparison_table

    if (params.stockCodes.length >= 2) {
      apiClient.post('/comparison/ai-analysis', {
        stock_codes: params.stockCodes,
        template: params.template
      }).then((aiResponse: any) => {
        if (aiResponse.success === false && aiResponse.ai_analysis) {
          const isError = aiResponse.ai_analysis.includes('失败') ||
                         aiResponse.ai_analysis.includes('错误') ||
                         aiResponse.ai_analysis.includes('配置') ||
                         aiResponse.ai_analysis.includes('配额')
          comparisonState.value.aiAnalysis = aiResponse.ai_analysis
          comparisonState.value.error = isError ? aiResponse.ai_analysis : null
        } else {
          comparisonState.value.aiAnalysis = aiResponse.ai_analysis
          comparisonState.value.error = null
        }
        comparisonState.value.insights = aiResponse.insights
      }).catch((err: any) => {
        console.error('AI分析失败:', err)
        comparisonState.value.error = 'AI分析服务暂时不可用，请稍后重试。可以先查看上方对比表格。'
        comparisonState.value.aiAnalysis = null
      }).finally(() => {
        comparisonState.value.loading = false
      })
    } else {
      comparisonState.value.loading = false
    }
  } catch (error: any) {
    ElMessage.error('获取对比数据失败')
    comparisonState.value.loading = false
    comparisonState.value.error = '获取对比数据失败，请稍后重试'
  }
}

const resetComparison = () => {
  comparisonState.value = {
    isActive: false,
    loading: false,
    data: null,
    aiAnalysis: null,
    insights: null,
    error: null
  }
}

// ==================== 聊天功能 ====================
// 添加消息到聊天记录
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

  console.log('[Chat] 发送消息:', msg)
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
      localStorage.setItem('investor_chat_session_id', response.session_id)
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

// 处理回车发送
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
  localStorage.removeItem('investor_chat_session_id')
  showQuickQuestions.value = true
  addMessage('assistant', `您好！我是文旅财报智能体，可以为您解答文旅企业的财务和行情问题。

**支持的查询类型：**
- 财务指标：营收、利润、ROE、ROA、负债率等
- 健康度评分：综合评估企业经营状况
- ESG分析：环境、社会、治理表现
- 行情数据：股价走势、成交量、涨跌幅

您可以直接用自然语言提问。`)
  ElMessage.success('已创建新对话')
}

// 快捷问题点击
const handleQuickQuestion = (question: string) => {
  sendMessage(question)
}

// 初始化聊天欢迎消息
const initChat = () => {
  const savedSessionId = localStorage.getItem('investor_chat_session_id')
  if (savedSessionId) {
    sessionId.value = savedSessionId
  }
  if (messages.value.length === 0) {
    addMessage('assistant', `您好！我是文旅财报智能体，可以为您解答文旅企业的财务和行情问题。

**支持的查询类型：**
- 财务指标：营收、利润、ROE、ROA、负债率等
- 健康度评分：综合评估企业经营状况
- ESG分析：环境、社会、治理表现
- 行情数据：股价走势、成交量、涨跌幅

您可以直接用自然语言提问，例如："黄山旅游的财务表现如何？"`)
  }
}

// ==================== 生命周期 ====================
onMounted(() => {
  loadCompaniesData()
  initChat()
})
</script>

<template>
  <div class="investor-view">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2 class="page-title">投资者决策支持平台</h2>
      <p class="page-subtitle">基于数据分析的智能投资决策支持，降低信息获取成本</p>
    </div>

    <!-- 筛选栏 -->
    <el-card class="filter-card">
      <template #header>
        <span class="card-title">智能筛选</span>
      </template>
      <el-form :inline="true" :model="filterForm">
        <el-form-item label="健康度最低分:">
          <el-slider
            v-model="filterForm.minHealthScore"
            :min="0"
            :max="100"
            :step="1"
            :marks="{ 0: '0', 10: '10', 20: '20', 30: '30', 40: '40', 50: '50', 60: '60', 70: '70', 80: '80', 90: '90', 100: '100' }"
            :style="{ width: '400px' }"
          />
          <span class="filter-value">{{ filterForm.minHealthScore }}分</span>
        </el-form-item>

        <el-form-item label="营收规模:">
          <el-select v-model="filterForm.revenueRange" placeholder="全部" style="width: 140px">
            <el-option label="全部" value="" />
            <el-option label="0-5亿" value="0-5" />
            <el-option label="5-10亿" value="5-10" />
            <el-option label="10-20亿" value="10-20" />
            <el-option label="20-50亿" value="20-50" />
            <el-option label="50-100亿" value="50-100" />
            <el-option label="100亿以上" value="100+" />
          </el-select>
        </el-form-item>

        <el-form-item label="营收增长:">
          <el-select v-model="filterForm.growthRateRange" placeholder="全部" style="width: 120px">
            <el-option label="全部" value="" />
            <el-option label="正增长" value="positive" />
            <el-option label="高增长(>20%)" value="high" />
          </el-select>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="applyFilter">应用筛选</el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 加载状态 -->
    <LoadingSpinner v-if="loading" text="正在加载公司数据..." />

    <!-- 主要内容区域 -->
    <template v-else>
      <!-- 标签页切换 -->
      <el-tabs v-model="activeTab" class="content-tabs">
        <!-- 公司概览 -->
        <el-tab-pane label="公司概览" name="companies">
          <div v-if="filteredCompanies.length > 0">
            <el-row :gutter="20">
              <el-col
                v-for="(item, index) in filteredCompanies"
                :key="item.company.stock_code"
                :xs="24"
                :sm="12"
                :md="8"
                class="company-col"
              >
                <CompanyCardEnhanced
                  :company="item.company"
                  :health-score="item.healthScore"
                  :health-level="item.healthLevel"
                  :revenue="item.revenue"
                  :revenue-growth="item.revenueGrowth"
                  :net-profit="item.netProfit"
                  :roe="item.roe"
                  :index="index"
                />
              </el-col>
            </el-row>

            <el-empty
              v-if="filteredCompanies.length === 0"
              description="没有符合筛选条件的公司，请调整筛选条件"
              :image-size="200"
            />
          </div>
        </el-tab-pane>

        <!-- 财务分析详情 -->
        <el-tab-pane label="财务分析" name="financial">
          <div class="financial-guide">
            <el-card class="guide-card">
              <div class="guide-header">
                <div class="guide-icon">📊</div>
                <h2 class="guide-title">深入分析文旅企业财务状况</h2>
                <p class="guide-subtitle">从「公司概览」选择任意公司，开启全面的财务分析之旅</p>
              </div>

              <div class="guide-features">
                <div class="feature-item">
                  <div class="feature-icon-wrapper health">
                    <span class="feature-icon">🏥</span>
                  </div>
                  <div class="feature-content">
                    <h3 class="feature-title">健康度评估</h3>
                    <p class="feature-desc">综合盈利、成长、偿债、运营四维度，智能评估企业健康水平</p>
                  </div>
                </div>

                <div class="feature-item">
                  <div class="feature-icon-wrapper profit">
                    <span class="feature-icon">💰</span>
                  </div>
                  <div class="feature-content">
                    <h3 class="feature-title">盈利能力分析</h3>
                    <p class="feature-desc">ROE、ROA、毛利率、净利率等核心指标深度解析</p>
                  </div>
                </div>

                <div class="feature-item">
                  <div class="feature-icon-wrapper growth">
                    <span class="feature-icon">📈</span>
                  </div>
                  <div class="feature-content">
                    <h3 class="feature-title">成长性分析</h3>
                    <p class="feature-desc">营收与利润增长率追踪，洞察企业发展潜力</p>
                  </div>
                </div>

                <div class="feature-item">
                  <div class="feature-icon-wrapper risk">
                    <span class="feature-icon">⚠️</span>
                  </div>
                  <div class="feature-content">
                    <h3 class="feature-title">风险评估</h3>
                    <p class="feature-desc">财务风险、经营风险、文旅风险多维度预警</p>
                  </div>
                </div>

                <div class="feature-item">
                  <div class="feature-icon-wrapper tourism">
                    <span class="feature-icon">🏔️</span>
                  </div>
                  <div class="feature-content">
                    <h3 class="feature-title">文旅特色分析</h3>
                    <p class="feature-desc">疫情恢复度、淡旺季波动、行业趋势专业分析</p>
                  </div>
                </div>

                <div class="feature-item">
                  <div class="feature-icon-wrapper trend">
                    <span class="feature-icon">📉</span>
                  </div>
                  <div class="feature-content">
                    <h3 class="feature-title">历史趋势</h3>
                    <p class="feature-desc">32年历史数据可视化，追踪企业长期发展轨迹</p>
                  </div>
                </div>
              </div>

              <div class="guide-action">
                <el-button type="primary" size="large" @click="activeTab = 'companies'">
                  <template #icon>
                    <span>👆</span>
                  </template>
                  前往公司概览选择
                </el-button>
              </div>
            </el-card>
          </div>
        </el-tab-pane>

        <!-- 公司对比 -->
        <el-tab-pane label="公司对比" name="comparison">
          <ComparisonView
            v-if="!comparisonState.isActive"
            @compare="startComparison"
          />

          <div v-else class="comparison-results">
            <el-button @click="resetComparison" style="margin-bottom: var(--spacing-md);">
              ← 重新选择公司
            </el-button>

            <ComparisonTable
              :data="comparisonState.data || {}"
              :loading="comparisonState.loading"
            />

            <ComparisonAIAnalysis
              :analysis="comparisonState.aiAnalysis"
              :insights="comparisonState.insights"
              :loading="comparisonState.loading"
              :error="comparisonState.error"
            />
          </div>
        </el-tab-pane>

        <!-- 智能问数 -->
        <el-tab-pane label="智能问数" name="smart-chat">
          <div class="chat-container-new">
            <!-- 顶部工具栏 -->
            <div class="chat-toolbar">
              <div class="toolbar-left">
                <el-icon class="chat-icon"><ChatDotRound /></el-icon>
                <span class="toolbar-title">智能问数</span>
                <el-tag v-if="currentAgent && sending" size="small" effect="light">
                  {{ currentAgent === 'finance' ? '财务分析中...' : currentAgent === 'market' ? '行情分析中...' : '分析中...' }}
                </el-tag>
              </div>
              <el-button type="primary" plain size="small" @click="newChat">
                <el-icon><Plus /></el-icon>
                新对话
              </el-button>
            </div>

            <!-- 快捷问题区域 -->
            <transition name="slide-down">
              <div v-if="showQuickQuestions && messages.length <= 1" class="quick-questions-bar">
                <span class="quick-title">试试这些问题：</span>
                <div class="quick-tags">
                  <el-tag
                    v-for="(q, index) in quickQuestions"
                    :key="index"
                    :color="getQuestionTypeColor(q.type)"
                    effect="plain"
                    class="quick-tag"
                    @click="handleQuickQuestion(q.text)"
                  >
                    {{ q.text }}
                  </el-tag>
                </div>
              </div>
            </transition>

            <!-- 消息列表 -->
            <el-scrollbar ref="chatScrollRef" class="messages-container-new">
              <div v-if="messages.length === 0" class="empty-state-new">
                <el-empty description="开始对话吧！" :image-size="100" />
              </div>
              <div v-else class="messages-list-new">
                <div
                  v-for="message in messages"
                  :key="message.id"
                  :class="['message-item-new', `message-${message.role}`]"
                >
                  <!-- 用户头像 -->
                  <div v-if="message.role === 'user'" class="avatar-new user-avatar"></div>

                  <!-- 消息内容 -->
                  <div class="message-body-new">
                    <!-- Agent标签 -->
                    <div v-if="message.role === 'assistant' && message.agent && message.agent !== 'unknown'" class="agent-badge-new">
                      <span class="agent-dot" :style="{ background: message.agent === 'market' ? '#1890ff' : '#52c41a' }"></span>
                      {{ message.agent === 'market' ? '行情分析' : '财务分析' }}
                    </div>

                    <!-- 内容 -->
                    <div
                      v-if="message.role === 'assistant'"
                      class="message-content-new assistant-content"
                      v-html="renderMarkdown(message.content)"
                    ></div>
                    <div v-else class="message-content-new user-content">
                      {{ message.content }}
                    </div>

                    <!-- 时间 -->
                    <div class="message-time-new">
                      {{ new Date(message.timestamp).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) }}
                    </div>
                  </div>

                  <!-- AI头像 -->
                  <div v-if="message.role === 'assistant'" class="avatar-new ai-avatar"></div>
                </div>

                <!-- 加载中 -->
                <div v-if="sending" class="message-item-new message-assistant">
                  <div class="message-body-new">
                    <div class="thinking-indicator">
                      <span class="dot"></span>
                      <span class="dot"></span>
                      <span class="dot"></span>
                      <span class="thinking-text">正在{{ currentAgent === 'finance' ? '财务分析' : currentAgent === 'market' ? '行情分析' : '思考' }}...</span>
                    </div>
                  </div>
                  <div class="avatar-new ai-avatar"></div>
                </div>
              </div>
            </el-scrollbar>

            <!-- 输入区域 -->
            <div class="input-area-new">
              <div class="input-wrapper-new">
                <el-input
                  v-model="inputMessage"
                  type="textarea"
                  :rows="1"
                  :autosize="{ minRows: 1, maxRows: 4 }"
                  placeholder="输入您的问题，按Enter发送..."
                  :disabled="sending"
                  @keydown="handleKeyPress"
                  class="chat-input-new"
                />
                <el-button
                  type="primary"
                  :icon="Position"
                  circle
                  :loading="sending"
                  :disabled="!inputMessage.trim()"
                  @click="sendMessage(inputMessage)"
                  class="send-btn-new"
                />
              </div>
              <div class="input-hint-new">
                支持：财务分析 · 行情查询 · 公司对比 · ESG评分
              </div>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </template>
  </div>
</template>

<style scoped lang="scss">
.investor-view {
  padding: var(--spacing-xl);
  max-width: 1400px;
  margin: 0 auto;

  .page-header {
    text-align: center;
    margin-bottom: var(--spacing-xl);

    .page-title {
      font-size: 28px;
      font-weight: 700;
      color: var(--text-primary);
      margin: 0 0 var(--spacing-sm) 0;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }

    .page-subtitle {
      font-size: 16px;
      color: var(--text-secondary);
      margin: 0;
    }
  }

  .filter-card {
    margin-bottom: var(--spacing-lg);
    border-radius: var(--border-radius-md);
    box-shadow: var(--shadow-sm);

    .card-title {
      font-size: 18px;
      font-weight: 600;
      color: var(--text-primary);
    }

    .filter-value {
      margin-left: var(--spacing-sm);
      color: var(--el-color-primary);
      font-weight: 500;
    }
  }

  .content-tabs {
    .company-col {
      margin-bottom: var(--spacing-md);
    }
  }

  // 财务分析引导页样式
  .financial-guide {
    .guide-card {
      border-radius: var(--border-radius-lg);
      overflow: hidden;

      :deep(.el-card__body) {
        padding: var(--spacing-xl);
      }
    }

    .guide-header {
      text-align: center;
      margin-bottom: var(--spacing-xl);

      .guide-icon {
        font-size: 64px;
        margin-bottom: var(--spacing-md);
        animation: float 3s ease-in-out infinite;
      }

      .guide-title {
        font-size: 26px;
        font-weight: 700;
        color: var(--text-primary);
        margin: 0 0 var(--spacing-sm) 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
      }

      .guide-subtitle {
        font-size: 15px;
        color: var(--text-secondary);
        margin: 0;
      }
    }

    .guide-features {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: var(--spacing-md);
      margin-bottom: var(--spacing-xl);

      .feature-item {
        display: flex;
        align-items: flex-start;
        gap: var(--spacing-md);
        padding: var(--spacing-md);
        border-radius: var(--border-radius-md);
        background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
        border: 1px solid var(--border-lighter);
        transition: all 0.3s ease;

        &:hover {
          transform: translateY(-4px);
          box-shadow: var(--shadow-md);
          border-color: var(--el-color-primary-light-5);
        }

        .feature-icon-wrapper {
          flex-shrink: 0;
          width: 48px;
          height: 48px;
          border-radius: var(--border-radius-md);
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 24px;

          &.health { background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%); }
          &.profit { background: linear-gradient(135deg, #f6ffed 0%, #d9f7be 100%); }
          &.growth { background: linear-gradient(135deg, #fff0f6 0%, #ffd6e7 100%); }
          &.risk { background: linear-gradient(135deg, #fff2e8 0%, #ffd8bf 100%); }
          &.tourism { background: linear-gradient(135deg, #f9f0ff 0%, #efdbff 100%); }
          &.trend { background: linear-gradient(135deg, #e6f7ff 0%, #91d5ff 100%); }
        }

        .feature-content {
          flex: 1;

          .feature-title {
            font-size: 16px;
            font-weight: 600;
            color: var(--text-primary);
            margin: 0 0 var(--spacing-xs) 0;
          }

          .feature-desc {
            font-size: 13px;
            color: var(--text-secondary);
            margin: 0;
            line-height: 1.5;
          }
        }
      }
    }

    .guide-action {
      text-align: center;

      .el-button {
        padding: 12px 32px;
        font-size: 16px;
        border-radius: var(--border-radius-lg);

        span {
          margin-right: var(--spacing-xs);
        }
      }
    }
  }

  // 新版智能问数聊天样式
  .chat-container-new {
    display: flex;
    flex-direction: column;
    height: 600px;
    background: #fff;
    border-radius: 12px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
    overflow: hidden;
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

  .messages-container-new {
    flex: 1;
    padding: 20px;
    overflow-y: auto;
  }

  .messages-list-new {
    .message-item-new {
      display: flex;
      gap: 12px;
      margin-bottom: 20px;

      &.message-user {
        flex-direction: row-reverse;

        .message-body-new {
          align-items: flex-end;
        }
      }

      &.message-assistant {
        .message-body-new {
          align-items: flex-start;
        }
      }
    }
  }

  .avatar-new {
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

  .message-body-new {
    display: flex;
    flex-direction: column;
    gap: 4px;
    max-width: 70%;
  }

  .agent-badge-new {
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

  .message-content-new {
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

  .message-time-new {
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

  .input-area-new {
    padding: 16px 20px;
    border-top: 1px solid #f0f0f0;
    background: #fff;

    .input-wrapper-new {
      display: flex;
      align-items: flex-end;
      gap: 12px;

      .chat-input-new {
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

      .send-btn-new {
        flex-shrink: 0;
        width: 40px;
        height: 40px;
      }
    }

    .input-hint-new {
      margin-top: 8px;
      font-size: 12px;
      color: #bfbfbf;
      text-align: center;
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

  .empty-state-new {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 100%;
  }
}

// 浮动动画
@keyframes float {
  0%, 100% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(-10px);
  }
}
</style>
