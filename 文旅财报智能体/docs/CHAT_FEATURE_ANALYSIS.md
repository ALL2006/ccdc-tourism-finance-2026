# 智能问数功能深度分析

> 分析日期: 2026-02-16
> 功能模块: 智能问数 (Chat)
> 技术栈: GLM-4 Function Calling + Vue3 + SQLite

---

## 目录
1. [架构概览](#一架构概览)
2. [核心组件分析](#二核心组件分析)
3. [工作流程解析](#三工作流程解析)
4. [Function Calling机制](#四function-calling机制)
5. [工具系统详解](#五工具系统详解)
6. [对话记忆管理](#六对话记忆管理)
7. [智能SQL查询](#七智能sql查询)
8. [前端交互设计](#八前端交互设计)
9. [技术亮点与不足](#九技术亮点与不足)

---

## 一、架构概览

### 1.1 系统架构图

```
┌─────────────────────────────────────────────────────────────┐
│                    前端层 (Vue3)                            │
│  ┌─────────────────────────────────────────────────────┐   │
│  │         ChatView.vue (聊天界面)                      │   │
│  │  - 消息列表显示                                       │   │
│  │  - 快捷问题点击                                       │   │
│  │  - 输入框 + 发送按钮                                   │   │
│  │  - Session ID 管理 (localStorage)                    │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                          ↓ HTTP POST
┌─────────────────────────────────────────────────────────────┐
│                    API层 (FastAPI)                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │         /api/chat (chat.py)                          │   │
│  │  - 接收 ChatRequest                                  │   │
│  │  - 调用 LLMTourismAgent                               │   │
│  │  - 返回 ChatResponse                                 │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                  Agent层 (LLMTourismAgent)                   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │         llm_agent.py                                 │   │
│  │  - 意图识别 (LLM + Tool Definitions)                │   │
│  │  - 工具调度 (Tool Executors)                         │   │
│  │  - 结果生成 (Natural Language Generation)            │   │
│  └─────────────────────────────────────────────────────┘   │
│                          ↓                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │         GLM-4 LLM API                                │   │
│  │  - Function Calling                                 │   │
│  │  - 多轮对话支持                                      │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                    数据层                                    │
│  ┌──────────────┬──────────────┬──────────────┐           │
│  │Conversation  │Finance Repo  │SQL Query     │           │
│  │Memory        │              │Tool          │           │
│  │(SQLite)      │              │              │           │
│  └──────────────┴──────────────┴──────────────┘           │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 核心文件结构

| 层级 | 文件路径 | 核心类/函数 | 职责 |
|------|---------|------------|------|
| **前端** | `frontend/src/views/ChatView.vue` | `ChatView` | 聊天界面、消息管理 |
| **API** | `backend/api/endpoints/chat.py` | `chat()` | HTTP接口 |
| **Agent** | `backend/core/agent/llm_agent.py` | `LLMTourismAgent` | 核心智能体 |
| **记忆** | `backend/core/memory/conversation_memory.py` | `ConversationMemory` | 对话历史管理 |
| **提示词** | `backend/core/agent/prompts.py` | `SYSTEM_PROMPT` | 系统提示词 |
| **SQL工具** | `backend/core/agent/sql_agent_tool.py` | `SmartSQLQuery` | 智能查询 |
| **数据仓库** | `backend/data/repository/finance_repo.py` | `FinanceRepository` | 数据访问 |

---

## 二、核心组件分析

### 2.1 LLMTourismAgent - 核心智能体

**文件**: `backend/core/agent/llm_agent.py`

```python
class LLMTourismAgent:
    """
    基于LLM的文旅智能体

    核心能力：
    - LLM进行意图识别
    - 自动工具选择和调用
    - 对话历史管理
    - 多轮对话支持
    """

    def __init__(self):
        self.llm_config = LLMConfig()                    # GLM-4配置
        self.memory = ConversationMemory()                # 对话记忆
        self.analysis_service = AnalysisService()          # 分析服务
        self.repo = FinanceRepository()                    # 数据访问
        self.esg_analyzer = ESGAnalyzer()                  # ESG分析

        # 工具定义（Function Calling格式）
        self._tool_definitions = self._build_tool_definitions()

        # 工具执行器映射
        self._tool_executors = {
            "get_company_info": self._get_company_info,
            "analyze_financial": self._analyze_financial,
            "detect_risk": self._detect_risk,
            # ... 9个工具
        }
```

**关键方法**：

| 方法 | 功能 | 代码行 |
|------|------|--------|
| `chat_with_memory()` | 带记忆的多轮对话 | 228-275 |
| `_process_response()` | 处理LLM响应和工具调用 | 290-322 |
| `_execute_tool()` | 执行工具 | 324-343 |
| `_generate_reply_from_tools()` | 生成自然语言回复 | 345-359 |

---

### 2.2 对话记忆管理

**文件**: `backend/core/memory/conversation_memory.py`

```python
class ConversationMemory:
    """
    对话记忆管理类

    功能：
    - 创建新会话 (UUID)
    - 保存对话消息 (SQLite)
    - 获取历史记录 (按时间倒序)
    - 清空会话历史
    - 清理过期会话 (默认7天)
    """

    def __init__(self, db_path: str = "data/database/tourism_finance.db"):
        self.db_path = db_path
```

**数据库表结构**：
```sql
CREATE TABLE conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT,        -- 会话ID (UUID)
    role TEXT,              -- "user" 或 "assistant"
    content TEXT,           -- 消息内容
    timestamp TIMESTAMP     -- 时间戳
);
```

**核心方法**：

| 方法 | 功能 | 代码行 |
|------|------|--------|
| `create_session()` | 创建新会话，返回UUID | 38-45 |
| `save_message()` | 保存消息到数据库 | 47-79 |
| `get_history()` | 获取最近N条消息 | 81-121 |
| `clear_session()` | 清空会话历史 | 140-165 |
| `clean_old_sessions()` | 清理7天前的会话 | 223-252 |

---

## 三、工作流程解析

### 3.1 完整对话流程

```
┌─────────────────────────────────────────────────────────────┐
│                  用户输入消息                                │
│      "黄山旅游2024年的营收是多少？"                          │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              步骤1: 前端发送请求                             │
│  - ChatView.vue: sendMessage()                             │
│  - API调用: POST /api/chat                                  │
│  - 携带: {message: "...", session_id: "..."}                │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              步骤2: API接收请求                              │
│  - chat.py: chat() 函数                                      │
│  - 调用: llm_agent.chat_with_memory()                       │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              步骤3: 创建/使用会话                            │
│  - 如果没有session_id，创建新会话                            │
│  - 获取对话历史 (最近10条)                                   │
│  - history = memory.get_history(session_id, limit=10)       │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              步骤4: 构建消息列表                             │
│  messages = [                                                │
│    {"role": "system", "content": SYSTEM_PROMPT},            │
│    {"role": "user", "content": "历史消息1"},                 │
│    {"role": "assistant", "content": "历史回复1"},            │
│    ...                                                       │
│    {"role": "user", "content": "黄山旅游2024年的营收是多少？"}│
│  ]                                                           │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              步骤5: 调用LLM with Tools                       │
│  response = llm_config.chat_with_tools(                     │
│      messages=messages,                                     │
│      tools=[9个工具定义]                                    │
│  )                                                           │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              步骤6: GLM-4意图识别                            │
│  - LLM分析用户意图                                          │
│  - 选择合适的工具: smart_query                              │
│  - 返回: response.tool_calls = [{                          │
│      "function": "smart_query",                             │
│      "arguments": {"question": "黄山旅游2024年的营收是多少？"}│
│    }]                                                       │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              步骤7: 执行工具                                 │
│  - _execute_tool("smart_query", arguments)                  │
│  - 调用: query_tool.query_company_revenue_by_year()         │
│  - 执行SQL查询，获取营收数据                                 │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              步骤8: 生成回复                                 │
│  - 格式化查询结果为自然语言                                  │
│  - "黄山旅游2024年营收为XXX元..."                            │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              步骤9: 保存对话历史                             │
│  - memory.save_message(session_id, "user", user_input)      │
│  - memory.save_message(session_id, "assistant", reply)      │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              步骤10: 返回给前端                              │
│  - 返回: {reply: "...", session_id: "..."}                  │
│  - 前端显示消息                                             │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 多轮对话示例

```
用户: "黄山旅游的财务状况怎么样？"
    ↓
Agent: [调用 analyze_financial]
    "健康度评分78.5分，ROE为8.2%，营收增长15.3%..."
    ↓
用户: "它去年怎么样？"  ← 依赖上下文
    ↓
Agent: [从历史识别"它"指"黄山旅游"]
    [调用 analyze_financial 或 smart_query]
    "黄山旅游2023年营收为XXX元，增长率为..."
```

---

## 四、Function Calling机制

### 4.1 工具定义格式

```python
{
    "type": "function",
    "function": {
        "name": "analyze_financial",
        "description": "分析文旅公司的财务状况，包括健康度评分、盈利能力、成长性、偿债能力等",
        "parameters": {
            "type": "object",
            "properties": {
                "stock_code": {
                    "type": "string",
                    "description": "股票代码"
                }
            },
            "required": ["stock_code"]
        }
    }
}
```

### 4.2 工具定义清单

| 工具名 | 功能 | 参数 | 复杂度 |
|--------|------|------|--------|
| `get_company_info` | 获取公司基本信息 | `stock_code` | 低 |
| `analyze_financial` | 财务健康度分析 | `stock_code` | 高 |
| `detect_risk` | 风险检测与评估 | `stock_code` | 高 |
| `analyze_tourism` | 文旅特色分析 | `stock_code` | 中 |
| `analyze_full` | 全面综合分析 | `stock_code` | 高 |
| `compare_companies` | 多公司对比 | `stock_codes[]` | 中 |
| `get_all_companies` | 获取公司列表 | 无 | 低 |
| `analyze_esg` | ESG分析 | `stock_code`, `year?` | 中 |
| `smart_query` | 智能SQL查询 | `question` | 高 |

### 4.3 Function Calling工作原理

```
┌─────────────────────────────────────────────────────────────┐
│                GLM-4 Function Calling                       │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  输入: messages + tools                                     │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  LLM内部推理:                                        │   │
│  │  1. 理解用户意图                                      │   │
│  │  2. 分析可用的工具                                    │   │
│  │  3. 提取工具参数                                      │   │
│  │  4. 返回工具调用                                      │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  输出: tool_calls = [{                                      │
│    "function": "工具名",                                    │
│    "arguments": {参数字典}                                  │
│  }]                                                         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 五、工具系统详解

### 5.1 工具执行器架构

```
LLMTourismAgent
    │
    ├── _tool_definitions (LLM理解)
    │   └── JSON格式工具定义
    │
    └── _tool_executors (实际执行)
        ├── get_company_info → _get_company_info()
        ├── analyze_financial → _analyze_financial()
        ├── detect_risk → _detect_risk()
        ├── analyze_tourism → _analyze_tourism()
        ├── analyze_full → _analyze_full()
        ├── compare_companies → _compare_companies()
        ├── get_all_companies → _get_all_companies()
        ├── analyze_esg → _analyze_esg()
        └── smart_query → _smart_query()
```

### 5.2 核心工具实现

#### 5.2.1 智能SQL查询工具 (smart_query)

**文件**: `backend/core/agent/sql_agent_tool.py`

```python
class SmartSQLQuery:
    """
    智能SQL查询工具

    功能：
    - 单公司单年营收查询
    - 多年营收对比
    - 营收排名
    - 增长率筛选
    """

    def query_company_revenue_by_year(self, company_name: str, year: int) -> str:
        """查询指定公司指定年份的营收"""
        # 1. 公司名称 → 股票代码
        # 2. SQL查询营收数据
        # 3. 格式化输出

    def query_revenue_comparison(self, company_name: str, year1: int, year2: int) -> str:
        """查询公司两年营收对比"""

    def query_top_revenue(self, limit: int = 5) -> str:
        """查询营收最高的公司"""

    def query_growth_companies(self, threshold: float = 20) -> str:
        """查询增长率超过阈值的公司"""
```

**SQL查询示例**：

```sql
-- 营收排名查询
SELECT c.stock_code, c.company_name, f.report_date, f.revenue
FROM financial_data f
JOIN companies c ON f.stock_code = c.stock_code
WHERE f.report_type = 'annual'
AND f.revenue IS NOT NULL
ORDER BY f.revenue DESC
LIMIT 5

-- 增长率查询 (使用窗口函数)
WITH ranked_2024 AS (
    SELECT
        c.stock_code,
        c.company_name,
        f.revenue as value_2024,
        ROW_NUMBER() OVER (PARTITION BY c.stock_code ORDER BY f.report_date DESC) as rn
    FROM financial_data f
    JOIN companies c ON f.stock_code = c.stock_code
    WHERE f.report_date LIKE '2024%'
    AND f.report_type = 'annual'
),
ranked_2023 AS (...)
SELECT
    r2024.company_name,
    ((r2024.value_2024 - r2023.value_2023) / ABS(r2023.value_2023)) * 100 as growth_rate
FROM ranked_2024 r2024
JOIN ranked_2023 r2023 ON r2024.stock_code = r2023.stock_code
WHERE r2024.rn = 1 AND r2023.rn = 1
ORDER BY growth_rate DESC
```

---

## 六、对话记忆管理

### 6.1 记忆存储机制

```
┌─────────────────────────────────────────────────────────────┐
│                 对话记忆存储 (SQLite)                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Session ID: 550e8400-e29b-41d4-a716-446655440000          │
│                                                             │
│  Messages:                                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  1. user: "黄山旅游的营收是多少？"                    │   │
│  │  2. assistant: "黄山旅游2024年营收为..."             │   │
│  │  3. user: "它去年怎么样？"                           │   │
│  │  4. assistant: "黄山旅游2023年营收为..."             │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 6.2 记忆管理功能

| 功能 | 方法 | 说明 |
|------|------|------|
| **创建会话** | `create_session()` | 生成UUID作为会话ID |
| **保存消息** | `save_message()` | 插入对话记录到数据库 |
| **获取历史** | `get_history(session_id, limit=10)` | 获取最近N条消息 |
| **清空会话** | `clear_session()` | 删除指定会话的所有消息 |
| **清理过期** | `clean_old_sessions(days=7)` | 删除7天前的会话 |

### 6.3 前端Session管理

```typescript
// ChatView.vue
const sessionId = ref<string>('')

// 从 localStorage 恢复会话 ID
onMounted(() => {
  const savedSessionId = localStorage.getItem('chat_session_id')
  if (savedSessionId) {
    sessionId.value = savedSessionId
  }
})

// 发送消息时携带 session_id
const response = await chatApi.sendMessage({
  message: msg,
  session_id: sessionId.value || undefined
})

// 保存返回的 session_id
if (response.session_id) {
  sessionId.value = response.session_id
  localStorage.setItem('chat_session_id', response.session_id)
}
```

---

## 七、智能SQL查询

### 7.1 意图识别模式

```python
# llm_agent.py - _smart_query() 方法

def _smart_query(self, question: str) -> str:
    # 意图识别: 单公司单年营收查询
    company_match = re.search(r'(黄山旅游|峨眉山A|...)', question)
    year_match = re.search(r'(\d{4})年', question)
    if company_match and year_match and "营收" in question:
        return query_tool.query_company_revenue_by_year(company, year)

    # 意图识别: 多年对比
    if "对比" in question and "年" in question:
        return query_tool.query_revenue_comparison(company, year1, year2)

    # 意图识别: 营收排名
    if "最高" in question or "排名" in question:
        return query_tool.query_top_revenue()

    # 意图识别: 增长率筛选
    if "增长" in question and "超过" in question:
        return query_tool.query_growth_companies(threshold)
```

### 7.2 支持的查询类型

| 查询类型 | 示例问题 | SQL操作 |
|---------|---------|---------|
| **单公司单年** | "黄山旅游2024年的营收是多少" | 简单SELECT |
| **多年对比** | "对比黄山2023和2024年的营收" | 自连接对比 |
| **营收排名** | "哪家公司营收最高" | ORDER BY + LIMIT |
| **增长率筛选** | "列出营收增长超过10%的公司" | 窗口函数 + WHERE |

---

## 八、前端交互设计

### 8.1 UI组件结构

```
ChatView.vue
├── 页面头部
│   ├── 返回按钮
│   ├── 标题: "智能问数"
│   └── 清除对话按钮
│
├── 左侧: 聊天区域 (16列)
│   ├── 消息列表 (ElScrollbar)
│   │   ├── 用户消息 (右侧，蓝色)
│   │   └── AI消息 (左侧，灰色)
│   └── 输入区域
│       ├── 输入框 (ElInput + textarea)
│       └── 发送按钮
│
└── 右侧: 辅助区域 (8列)
    ├── 快捷问题卡片
    │   ├── "哪家公司的健康度最高？"
    │   ├── "对比黄山和峨眉山的财务表现"
    │   └── ...
    └── 使用提示卡片
```

### 8.2 交互流程

```
用户操作
    ↓
┌─────────────────────────────────────────────────────────────┐
│  点击快捷问题 / 输入问题 / 按Enter发送                        │
└─────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────┐
│  前端状态变化                                                │
│  - sending = true                                           │
│  - 显示"正在思考..."加载动画                                  │
│  - 禁用输入框和发送按钮                                      │
└─────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────┐
│  API请求                                                     │
│  POST /api/chat                                             │
│  {message: "...", session_id: "..."}                        │
└─────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────┐
│  等待响应 (包含Agent工具调用时间，可能较长)                   │
└─────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────┐
│  收到响应                                                    │
│  {reply: "...", session_id: "..."}                          │
└─────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────┐
│  前端状态恢复                                                │
│  - sending = false                                          │
│  - 添加AI消息到列表                                          │
│  - 自动滚动到底部                                            │
│  - 启用输入框和发送按钮                                      │
└─────────────────────────────────────────────────────────────┘
```

### 8.3 关键代码片段

**消息发送**：
```typescript
const sendMessage = async (message?: string | Event) => {
  // 防止 Event 对象被当作消息传递
  let msg = typeof message === 'string' ? message : inputMessage.value.trim()
  if (!msg) return

  // 添加用户消息
  addMessage('user', msg)
  inputMessage.value = ''
  sending.value = true

  try {
    const response = await chatApi.sendMessage({
      message: msg,
      session_id: sessionId.value || undefined
    })

    // 保存 session_id
    if (response.session_id) {
      sessionId.value = response.session_id
      localStorage.setItem('chat_session_id', response.session_id)
    }

    // 添加AI消息
    addMessage('assistant', response.reply)
  } catch (error) {
    ElMessage.error('发送消息失败，请稍后重试')
  } finally {
    sending.value = false
  }
}
```

**滚动到底部**：
```typescript
const scrollToBottom = async () => {
  await nextTick()
  const scrollWrap = chatScrollRef.value?.$el?.querySelector('.el-scrollbar__wrap')
  if (scrollWrap) {
    scrollWrap.scrollTop = scrollWrap.scrollHeight
  }
}
```

---

## 九、技术亮点与不足

### 9.1 技术亮点

#### 9.1.1 自研Agent框架

```
优势：
┌─────────────────────────────────────────────────────────────┐
│  ✅ 不依赖LangChain，轻量简洁                                │
│  ✅ 完全掌握Function Calling机制                             │
│  ✅ 工具定义与执行分离，易于扩展                              │
│  ✅ 针对文旅场景专门设计                                     │
└─────────────────────────────────────────────────────────────┘
```

#### 9.1.2 Function Calling应用

```
实现方式：
┌─────────────────────────────────────────────────────────────┐
│  1. 定义9个工具（JSON格式）                                  │
│  2. LLM自动选择工具并提取参数                                │
│  3. 执行工具获取结构化结果                                   │
│  4. 生成自然语言回复                                         │
└─────────────────────────────────────────────────────────────┘
```

#### 9.1.3 智能SQL查询

```
特点：
┌─────────────────────────────────────────────────────────────┐
│  - 支持多种意图识别模式                                      │
│  - 使用窗口函数优化复杂查询                                  │
│  - 返回格式化的数据表格                                      │
│  - 避免了LangChain的SQL Agent依赖                            │
└─────────────────────────────────────────────────────────────┘
```

### 9.2 待改进点

#### 9.2.1 意图识别精度

```
当前问题：
- 基于正则表达式的意图识别，覆盖有限
- 复杂问题可能识别失败

改进建议：
- 引入更强大的NLP模型
- 增加意图识别的训练数据
- 支持模糊匹配和纠错
```

#### 9.2.2 上下文理解

```
当前问题：
- 多轮对话的指代消解有限
- 复杂上下文可能丢失

改进建议：
- 增强上下文总结能力
- 支持更长的对话历史
- 引入指代消解算法
```

#### 9.2.3 响应速度

```
当前问题：
- 工具调用需要多次LLM请求
- 复杂查询响应较慢

改进建议：
- 引入缓存机制
- 并行执行独立工具
- 优化SQL查询性能
```

### 9.3 可扩展性

#### 9.3.1 新增工具步骤

```
1. 在 _tool_definitions 添加工具定义
2. 在 _tool_executors 添加执行器
3. 实现执行函数
4. 更新系统提示词
```

#### 9.3.2 新增查询类型

```
1. 在 _smart_query() 添加意图识别
2. 在 SmartSQLQuery 添加查询方法
3. 编写对应SQL查询
```

---

## 十、总结

智能问数功能是一个完整的AI Agent应用，具有以下特点：

### 核心能力
- ✅ 自然语言理解（基于GLM-4）
- ✅ 意图识别与工具调用（Function Calling）
- ✅ 多轮对话记忆（SQLite存储）
- ✅ 智能SQL查询（多种查询模式）

### 技术特色
- ✅ 自研Agent框架（不依赖LangChain）
- ✅ 9大分析工具（财务、风险、文旅、ESG）
- ✅ 全栈实现（Vue3 + FastAPI）
- ✅ 模块化设计（易于扩展）

### 应用价值
- 为文旅企业提供便捷的数据查询方式
- 支持复杂的多维度分析
- 降低数据分析门槛

---

*分析完成时间: 2026-02-16*
*分析对象: 文旅财报智能体 - 智能问数功能*
