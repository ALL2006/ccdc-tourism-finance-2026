# 文旅财报智能体 - 技术架构说明

## 一、项目概述

本项目是参加2026年中国大学生计算机设计大赛-大数据主题赛的作品，聚焦文旅产业的财务数据分析，通过自研AI智能体技术提供运营评估、风险洞察、智能问答等服务。

**核心特点**：
- 专注文旅行业（8家上市公司）
- 基于智谱GLM-4 Function Calling的自研Agent框架
- 多维度分析（财务健康度、风险评估、文旅特色）
- 全栈实现（FastAPI后端 + Vue3前端）

---

## 二、技术架构

### 2.1 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                      前端层 (Vue 3)                    │
│  ┌──────────────┬──────────────┬──────────────┐       │
│  │  HomeView    │ AnalysisView │  ChatView     │       │
│  └──────┬───────┴──────┬───────┴──────┬───────┘       │
│         │              │              │      │               │
└─────────┼──────────────┼──────────────┼──────┼───────────────┘
          │              │              │      │
┌─────────▼──────────────▼──────────────▼──────▼───────────────┐
│                    后端层 (FastAPI)                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              API Endpoints                        │  │
│  │  /analysis    /chat    /report                    │  │
│  └──────┬──────────────────┬──────────────────┬────────┘  │
│         │                  │                  │              │
│  ┌──────▼──────┐    ┌─────▼───────┐    ┌───▼─────┐    │
│  │ Agent Layer  │    │ Service Layer│    │ Data Layer│    │
│  │ LLMTourism   │    │ AnalysisSvc │    │ Finance  │    │
│  │ Agent       │    │              │    │ Repo     │    │
│  └──────┬───────┘    └─────┬───────┘    └───┬─────┘    │
│         │                  │                  │         │        │
│  ┌──────▼──────────────▼──────────────────▼─────────▼─────────┐  │
│  │              LLM & Data Sources                      │  │
│  │  GLM-4 API   AKShare    SQLite Database            │  │
│  └───────────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────────┘
```

### 2.2 分层架构

| 层级 | 职责 | 主要组件 |
|------|--------|----------|
| **表现层** | 用户界面、API交互 | Vue3 + Element Plus + ECharts |
| **接口层** | HTTP接口、参数验证 | FastAPI + Pydantic |
| **智能体层** | 意图识别、工具调度、对话管理 | LLMTourismAgent (自研) |
| **服务层** | 业务逻辑、分析计算 | AnalysisService + 3个分析器 |
| **数据层** | 数据访问、外部API集成 | FinanceRepository + DataAdapters |
| **基础设施层** | LLM调用、数据存储 | GLM-4 API + SQLite |

---

## 三、自研Agent框架详解

### 3.1 设计理念

本项目**不使用LangChain等现成框架**，而是**自研实现Agent框架**，原因如下：

1. **技术深度**：展示对Function Calling机制的理解和实现能力
2. **轻量简洁**：只实现需要的功能，避免框架臃肿
3. **完全可控**：代码逻辑清晰，易于调试和扩展
4. **场景优化**：针对文旅财务分析场景专门设计

### 3.2 核心组件

#### 3.2.1 LLMTourismAgent (主类)

**文件位置**：`backend/core/agent/llm_agent.py`

```python
class LLMTourismAgent:
    """基于LLM的文旅智能体"""

    def __init__(self):
        self.llm_config = LLMConfig()         # LLM配置
        self.memory = ConversationMemory()       # 对话记忆
        self.analysis_service = AnalysisService()   # 分析服务
        self.repo = FinanceRepository()          # 数据访问
        self._tool_definitions = [...]          # 工具定义(7个)
        self._tool_executors = {...}            # 工具执行器映射
```

**核心功能**：
- `chat_with_memory()` - 支持多轮对话的聊天接口
- `_execute_tool()` - 执行LLM选择的工具
- `_process_response()` - 处理LLM响应和工具调用结果

#### 3.2.2 Function Calling工具定义

**7个核心工具**：

| 工具名 | Function Calling描述 | 执行方法 |
|--------|-------------------|----------|
| get_company_info | 获取文旅公司的基本信息 | _get_company_info() |
| analyze_financial | 分析公司的财务状况，包括健康度评分、盈利能力、成长性、偿债能力 | _analyze_financial() |
| detect_risk | 检测公司的经营风险，包括财务风险、经营风险、文旅特色风险 | _detect_risk() |
| analyze_tourism | 分析公司的文旅特色指标，包括疫情恢复度、营收波动等 | _analyze_tourism() |
| analyze_full | 对公司进行全面分析，包括财务、风险、文旅特色等所有维度 | _analyze_full() |
| compare_companies | 对比多家文旅公司的财务指标和经营状况 | _compare_companies() |
| get_all_companies | 获取系统支持的所有文旅公司列表 | _get_all_companies() |

**工具定义示例**（analyze_financial）：
```json
{
  "type": "function",
  "function": {
    "name": "analyze_financial",
    "description": "分析文旅公司的财务状况，包括健康度评分、盈利能力、成长性、偿债能力",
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

#### 3.2.3 对话记忆管理

**文件位置**：`backend/core/memory/conversation_memory.py`

**功能**：
- SQLite存储会话历史
- 支持多轮对话上下文
- 自动清理过期会话

**表结构**：
```sql
CREATE TABLE conversation_sessions (
    id TEXT PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE conversation_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT,
    role TEXT,
    content TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES conversation_sessions(id)
);
```

### 3.3 工作流程

```
用户输入："黄山旅游的财务状况怎么样"
    ↓
┌─────────────────────────────────────────────┐
│  步骤1：获取对话历史                   │
│  memory.get_history(session_id, limit=10)  │
└─────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────┐
│  步骤2：构建消息                        │
│  messages = [历史] + [用户输入]        │
└─────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────┐
│  步骤3：调用LLM (带工具定义)        │
│  response = llm.chat_with_tools(        │
│      messages=messages,                 │
│      tools=[7个工具定义]               │
│  )                                  │
└─────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────┐
│  步骤4：LLM选择工具                    │
│  response.tool_calls = [{                │
│    "function": "analyze_financial",      │
│    "arguments": {"stock_code": "sh600054"}│
│  }]                                  │
└─────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────┐
│  步骤5：执行工具                        │
│  result = _analyze_financial("sh600054") │
│  → AnalysisService.get_financial_analysis()│
│  → FinancialAnalyzer.analyze()          │
│  → FinanceRepository.get_company_data()  │
└─────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────┐
│  步骤6：生成自然语言回复              │
│  reply = 基于工具结果生成自然语言    │
└─────────────────────────────────────────────┘
    ↓
返回给用户
```

---

## 四、数据分析算法

### 4.1 FinancialAnalyzer - 财务分析器

**文件位置**：`backend/core/analysis/financial.py`

**核心算法**：

1. **健康度评分** (0-100分)
   ```
   健康度 = 盈利能力(40分) + 成长性(30分) + 偿债能力(30分)
   ```

2. **盈利能力评估**
   - ROE (净资产收益率)
   - 毛利率
   - 净利率

3. **成长性评估**
   - 营收增长率
   - 净利润增长率

4. **偿债能力评估**
   - 资产负债率
   - 权益比率
   - 流动比率

### 4.2 RiskAnalyzer - 风险评估器

**文件位置**：`backend/core/analysis/risk.py`

**风险检测维度**：

| 风险类型 | 检测方法 | 阈值 |
|----------|----------|------|
| 现金流风险 | 经营现金流 < 0 | 高 |
| 债务风险 | 资产负债率 > 70% | 高 |
| 盈利风险 | 净利润增长率为负 | 中 |
| 营收波动风险 | 波动系数 > 30% | 低 |
| 文旅风险 | 疫情恢复率 < 80% | 中 |

### 4.3 TourismAnalyzer - 文旅特色分析器

**文件位置**：`backend/core/analysis/tourism.py`

**特色指标**：

1. **疫情恢复度**
   ```
   恢复率 = (2024年营收 / 2019年营收) × 100%
   评级：>120%优秀 | >100%良好 | >80%可接受 | <80%恢复缓慢
   ```

2. **营收波动**
   ```
   波动系数 = (标准差 / 均值) × 100%
   评级：<20%稳定 | <40%适中 | >40%波动较大
   ```

3. **文旅特色评分** (0-100分)
   ```
   文旅评分 = 恢复度分(40分) + 稳定性分(30分) + 趋势分(30分)
   ```

---

## 五、数据流设计

### 5.1 数据获取

**数据源**：AKShare（东方财富数据接口）

**获取流程**：
```python
# 1. 获取公司列表
companies = akshare.stock_info_aare_name_spot()

# 2. 获取财务数据
financial_data = akshare.stock_profit_report_analysis(stock_code)

# 3. 数据清洗与格式化
df = pd.DataFrame(financial_data)
df = df[columns_needed]
df = df.dropna()

# 4. 存储到数据库
repo.save_financial_data(stock_code, df.to_dict('records'))
```

### 5.2 数据存储

**数据库**：SQLite

**表结构**：
```sql
-- 公司信息表
CREATE TABLE companies (
    id INTEGER PRIMARY KEY,
    stock_code TEXT UNIQUE,
    company_name TEXT,
    company_type TEXT,
    listing_date TEXT
);

-- 财务数据表
CREATE TABLE financial_data (
    id INTEGER PRIMARY KEY,
    stock_code TEXT,
    report_date TEXT,
    report_type TEXT,
    revenue REAL,
    net_profit REAL,
    gross_profit_margin REAL,
    roe REAL,
    debt_to_asset_ratio REAL,
    current_ratio REAL
);
```

---

## 六、技术亮点总结

### 6.1 自研Agent框架

| 亮点 | 说明 | 竞赛价值 |
|------|------|----------|
| Function Calling | 利用GLM-4原生能力实现真正的AI Agent | ⭐⭐⭐⭐⭐ |
| 工具定义与执行分离 | 清晰的架构设计 | ⭐⭐⭐⭐ |
| 对话记忆管理 | 支持多轮对话和上下文 | ⭐⭐⭐⭐ |
| 7个专门化工具 | 针对文旅场景设计 | ⭐⭐⭐⭐⭐ |

### 6.2 数据分析算法

| 算法 | 复杂度 | 创新性 |
|------|--------|--------|
| 多维度健康度评分 | 中 | 高（针对文旅行业）|
| 风险等级评估 | 中 | 高（多风险维度）|
| 疫情恢复度分析 | 中 | 高（行业特色）|
| 营收波动计算 | 低 | 中 |

### 6.3 全栈实现

| 组件 | 技术选型 | 完成度 |
|------|----------|--------|
| 后端API | FastAPI + Python | 95% |
| 前端界面 | Vue3 + TypeScript | 90% |
| 数据处理 | Pandas + NumPy | 80% |
| 数据库 | SQLite | 90% |
| LLM集成 | GLM-4 API | 90% |

---

## 七、技术选型说明

### 7.1 为什么自研Agent框架？

**不使用LangChain的原因**：

1. **场景简单**：7个工具都是单次调用，不需要复杂的多步推理
2. **GLM-4能力足够**：智谱的Function Calling已能满足需求
3. **展示技术能力**：自研更能体现对技术的理解和实现能力
4. **避免依赖问题**：LangChain版本更新快，容易产生冲突

### 7.2 为什么选择GLM-4？

1. **中文支持好**：智谱AI针对中文优化
2. **Function Calling支持**：原生支持工具调用
3. **性价比高**：glm-4-flash模型成本低
4. **API稳定性好**：国内服务，响应快

### 7.3 为什么选择SQLite？

1. **轻量简单**：适合中小规模数据
2. **无需部署**：文件型数据库，便于演示
3. **Python原生支持**：无需额外依赖

---

## 八、总结

本项目是一个**技术深度与应用价值结合**的作品：

1. **自研Agent框架**：展示对LLM和Function Calling的深入理解
2. **文旅行业聚焦**：针对性强，有实际应用价值
3. **多维度分析**：财务+风险+文旅特色三位一体
4. **全栈实现**：从前端到后端到算法的完整实现

**竞赛优势**：
- ✅ 技术深度（自研Agent框架）
- ✅ 应用价值（文旅企业决策支持）
- ✅ 完成度高（7个工具+完整前后端）
- ✅ 创新性（疫情恢复度等文旅特色指标）
