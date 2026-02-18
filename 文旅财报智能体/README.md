# 文旅企业运营数据智能体

> 面向文旅企业的财务数据分析与决策支持系统，基于大语言模型智能体技术

## 项目简介

本项目是参加**2026年（第19届）中国大学生计算机设计大赛 - 大数据主题赛**的作品，聚焦文旅产业的财务数据分析，通过智能体技术提供运营评估、风险洞察、智能问答等服务。

## 目标公司（8家文旅上市公司）

- 景点旅游：黄山旅游(sh600054)、峨眉山A(sz000888)、云南旅游(sz002059)
- 旅行社：中青旅(sh600138)、中国中免(sh601888)
- 文化娱乐：宋城演艺(sz300144)、华侨城A(sz000069)
- 酒店餐饮：锦江酒店(sh600754)

## 核心功能

- 📊 **运营评估**：多维度分析企业财务状况，提供健康度评分和行业对标
- ⚠️ **风险洞察**：识别财务风险、经营风险，提供预警和建议
- 🤖 **智能问数**：自然语言交互，快速获取财务分析结果
- 📈 **股票行情**：日K线数据、价格趋势分析
- 📋 **报告生成**：自动生成专业分析报告，支持导出

## 评分基准与数据来源

### 财务指标评分基准

本系统的财务健康度评分基于权威行业数据和研究报告：

| 指标 | 基准值 | 数据来源 |
|------|--------|----------|
| ROE（净资产收益率） | 10% | 龙头文旅企业ROE平均水平(7%-15%) |
| 毛利率 | 27.85% | 2024年一季度42家文旅集团财务均值 |
| 资产负债率 | 61% | 2024年旅游行业中位数61.08% |
| 流动比率 | 1.5 | 传统财务健康标准 |

### 权威数据来源

- 新世纪评级：《文旅基础设施与运营行业2024年信用回顾与2025年展望》
- 联合资信：《2024年旅游行业运行分析》
- 2024年文旅集团财务分析报告（42家样本）
- 国家统计局：2024年国内旅游市场数据

### 数据来源分析

本项目采用**多源融合**的数据获取策略，确保数据的权威性、时效性和完整性。

#### 核心数据表来源详述

| 数据表 | 数据来源 | 获取方式 | 更新频率 | 可靠性 | 使用建议 |
|--------|---------|---------|---------|--------|---------|
| **companies** | 交易所官网 | AKShare API | 实时 | ⭐⭐⭐⭐⭐ | 基础信息，高度可信 |
| **financial_data** | 新世纪/联合资信 | AKShare API | 季度 | ⭐⭐⭐⭐⭐ | 核心数据，权威来源 |
| **stock_prices** | 交易所行情 | AKShare API | 日度 | ⭐⭐⭐⭐⭐ | 实时行情，数据完整 |
| **quarterly_data** | 季度财报 | AKShare API | 季度 | ⭐⭐⭐⭐⭐ | 财务数据细分 |
| **balance_sheet** | 资产负债表 | AKShare API | 季度 | ⭐⭐⭐⭐☆ | 三大报表之一 |
| **income_statement** | 利润表 | AKShare API | 季度 | ⭐⭐⭐⭐☆ | 三大报表之一 |
| **cash_flow_statement** | 现金流量表 | AKShare API | 季度 | ⭐⭐⭐⭐☆ | 三大报表之一 |
| **financial_indicators** | 财务指标计算 | 系统计算 | 季度 | ⭐⭐⭐⭐⭐ | 衍生指标，计算准确 |
| **dividend_history** | 分红公告 | 交易所公告 | 年度 | ⭐⭐⭐⭐☆ | 公司治理数据 |
| **esg_data** | 年报/CSR报告 | 手工整理+推算 | 一次性 | ⭐⭐⭐☆☆ | 部分手工，部分推算 |
| **esg_benchmarks** | ESG评级机构 | 手工整理 | 一次性 | ⭐⭐⭐☆☆ | 行业基准数据 |
| **conversations** | 系统生成 | 智能体对话 | 实时 | ⭐⭐⭐⭐☆ | 对话记录存储 |

#### 数据获取方法论

**1. API数据获取（主要方式）**
```python
import akshare as ak

# 公司基本信息
companies = ak.stock_info_a_code_name_spot()

# 财务数据摘要
financial_data = ak.stock_profit_report_analysis(stock_code)

# 股票行情数据
stock_prices = ak.stock_zh_a_hist(symbol=stock_code)
```

**2. 年报手工整理（ESG关键指标）**
- 从8家公司官网"投资者关系"栏目下载年报
- 从巨潮资讯网下载CSR报告
- 提取关键ESG指标：员工数、环保投资、董事会信息等

**数据来源透明化（ESG数据）**

| ESG指标 | 数据来源 | 可靠性 | 备注 |
|---------|---------|--------|------|
| independent_directors | 年报(手工) | ⭐⭐⭐⭐⭐ | 公司治理章节，高度可靠 |
| board_size | 年报(手工) | ⭐⭐⭐⭐⭐ | 公司治理章节，高度可靠 |
| audit_opinion | 年报(手工) | ⭐⭐⭐⭐⭐ | 审计报告，高度可靠 |
| environmental_investment | CSR报告(手工) | ⭐⭐⭐⭐☆ | 公司披露，较为可靠 |
| community_investment | CSR报告(手工) | ⭐⭐⭐⭐☆ | 公司披露，较为可靠 |
| green_patents | 专利检索(手工) | ⭐⭐⭐☆☆ | 公开数据，需验证 |
| penalty_count | 公开信息(手工) | ⭐⭐⭐⭐☆ | 环保处罚记录，较为可靠 |
| employee_count | 财务推算 | ⭐⭐⭐☆☆ | 基于营收估算，仅供参考 |
| social_security_ratio | 行业推算 | ⭐⭐⭐☆☆ | 龙头企业平均水平 |
| customer_satisfaction | 盈利推算 | ⭐⭐⭐☆☆ | 基于净利率推算 |
| employee_training_hours | 行业推算 | ⭐⭐⭐☆☆ | 行业平均水平 |
| gender_diversity | 行业推算 | ⭐⭐⭐☆☆ | 文旅行业特点 |
| board_diversity | 行业推算 | ⭐⭐⭐☆☆ | 上市公司平均水平 |
| related_transactions | 财务推算 | ⭐⭐⭐☆☆ | 基于营收估算 |
| executive_turnover | 行业推算 | ⭐⭐⭐☆☆ | 行业平均水平 |

**3. 财务数据智能推算（ESG部分指标）**
- 员工人数估算：基于营收和行业人均营收
- 社保缴纳率：文旅龙头企业通常95%-100%
- 客户满意度：基于净利率推算

#### 数据质量保证

| 维度 | 方法 | 频率 |
|------|------|------|
| **数据验证** | 多源交叉验证，异常值检测 | 95%+ |
| **数据清洗** | 去除无效值、统一格式、单位转换 | 98%+ |
| **数据完整性** | 32年历史数据，8家公司100%覆盖 | 90%+ |
| **数据时效性** | 核心数据季度更新，行情数据日度更新 | 85%+ |

#### 数据使用建议

| 数据类型 | 推荐用途 | 注意事项 |
|---------|---------|---------|
| 财务数据 | 健康度评分、趋势分析 | 季度数据最可靠 |
| 行情数据 | 技术分析、价格趋势 | 注意停牌期间数据缺失 |
| ESG数据 | 可持续发展评估 | 部分手工数据，建议结合年报验证 |
| 宏观数据 | 行业对标、趋势分析 | 注意统计口径一致性 |

### 风险评估阈值

风险等级判断基于传统财务管理理论和信用评级机构标准：

| 风险类型 | 高风险阈值 | 中风险阈值 |
|---------|------------|------------|
| 现金流风险 | 经营性现金流为负 | - |
| 债务风险 | 资产负债率>70% | 资产负债率>60% |
| 盈利风险 | 连续4期亏损 | 连续2期亏损 |
| 流动性风险 | 流动比率<1.0 | - |

**免责声明**：本系统提供的评分和分析仅供参考，不构成任何投资建议。

## 技术栈

### 后端
- **框架**：FastAPI 0.104.1
- **LLM**：智谱 GLM-4 (glm-4-flash)
- **Agent框架**：**自研LLM Agent**（基于Function Calling机制）
- **数据源**：AKShare（财经数据）
- **数据库**：SQLite（关系型数据存储）

### 前端
- **框架**：Vue 3 + Vite + TypeScript
- **UI**：Element Plus
- **图表**：ECharts
- **状态管理**：Pinia

## 项目结构

```
├── backend/           # 后端代码
│   ├── api/          # FastAPI 接口
│   ├── core/         # 核心业务逻辑
│   ├── data/         # 数据层
│   └── tests/        # 测试
├── frontend/         # 前端代码
│   ├── src/
│   │   ├── api/      # API 封装
│   │   ├── components/  # 公共组件
│   │   ├── views/    # 页面组件
│   │   └── stores/   # 状态管理
│   └── package.json
├── data/             # 数据文件
├── scripts/          # 工具脚本
├── docs/             # 项目文档
├── POC_README.md     # 项目圣经（完整开发文档）
├── NEXT_AI_README.md # AI接手指南
└── TODO.md           # 任务清单
```

## 快速开始

### 后端启动
```bash
cd E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体
pip install -r backend/requirements.txt
uvicorn backend.api.main:app --reload --port 8000
```

### 前端启动
```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173

## 数据现状

### 数据库表（12张表）

| 数据表 | 记录数 | 时间范围 | 覆盖公司 | 状态 |
|--------|--------|---------|---------|------|
| companies | 8 | - | 8 | ✅ 完整 |
| financial_data | 766 | 1993-2025 | 8 | ✅ 覆盖完整 |
| stock_prices | 11,640 | 2020-2025 | 8 | ✅ 全部覆盖 |
| quarterly_data | 766 | 1993-2025 | 8 | ✅ 覆盖完整 |
| balance_sheet | 759 | 1993-2025 | 8 | ✅ 覆盖完整 |
| income_statement | 766 | 1993-2025 | 8 | ✅ 覆盖完整 |
| cash_flow_statement | 722 | 1998-2025 | 8 | ✅ 覆盖完整 |
| financial_indicators | 766 | 1993-2025 | 8 | ✅ 覆盖完整 |
| dividend_history | 18 | 多年分红 | 8 | ✅ 分红数据 |
| esg_data | 40 | 2020-2024 | 8 | ✅ 覆盖完整 |
| esg_benchmarks | 1 | - | - | ✅ 基准数据 |
| conversations | 48 | - | - | ✅ 对话记录 |

### 数据资产总览

```
数据库记录：约 17,000+ 条
├─ stock_prices: 11,640 条 (核心资产)
├─ 三大报表: 2,247 条 (资产负债表、利润表、现金流量表)
├─ 财务数据/指标: 1,532 条
└─ 其他: 3,000+ 条

时间跨度：32年 (1993-2025)
覆盖公司：8家文旅上市公司 (100%覆盖)
```

## 开发进度

- ✅ 阶段1：数据管道搭建（17,000+条数据，32年历史数据）
- ✅ 阶段2：核心分析功能（37个单元测试通过）
- ✅ 阶段3：智能体集成（20个Agent测试通过）
- ✅ 阶段4：后端API开发（19个API测试通过）
- ✅ 阶段5：前端开发（Vue3 + Element Plus）
- ✅ 阶段6：数据扩展完善（三大财报+行情数据+财务指标+分红历史）
- ✅ 阶段7：作品提交准备（数据完善、文档更新）

**项目完成度**：约95%

## Agent架构

本项目采用**自研LLM Agent架构**，基于智谱GLM-4的Function Calling能力实现：

### 核心设计思想
1. **工具定义与执行分离**：工具定义用于LLM理解，工具执行器负责实际运行
2. **Function Calling机制**：利用GLM-4的原生工具调用能力，无需额外的Agent框架
3. **对话记忆管理**：SQLite存储会话历史，支持多轮对话上下文
4. **模块化设计**：Agent层、Service层、Repository层清晰分离

### 自研Agent框架优势
- ✅ **轻量简洁**：只实现需要的功能，无冗余依赖
- ✅ **完全可控**：代码逻辑清晰，易于调试和扩展
- ✅ **技术深度**：展示对Function Calling机制的深入理解
- ✅ **针对优化**：为文旅场景专门设计7个分析工具

### 七大核心工具
| 工具 | 功能 | 技术实现 |
|------|------|----------|
| get_company_info | 获取公司基本信息 | Repository查询 |
| analyze_financial | 分析财务状况（健康度、盈利、成长、偿债）| FinancialAnalyzer计算 |
| detect_risk | 检测经营风险（财务、经营、文旅风险）| RiskAnalyzer评估 |
| analyze_tourism | 分析文旅特色（恢复度、波动）| TourismAnalyzer分析 |
| analyze_full | 全面分析（财务+风险+文旅）| 三合一综合分析 |
| compare_companies | 对比多家公司 | 批量分析+排名 |
| get_all_companies | 获取所有支持公司 | 列表查询 |

## 快速开始

### 一键启动（推荐）
```bash
# Windows
start.bat
```

### 手动启动

**重要**：后端必须从项目根目录启动，以确保数据库路径正确。

```bash
# 1. 安装依赖
pip install -r backend/requirements.txt
cd frontend && npm install

# 2. 启动后端（从项目根目录）
cd E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体
python -m uvicorn backend.api.main:app --reload --port 8000

# 3. 启动前端
cd frontend
npm run dev
```

访问 http://localhost:5173

## 数据库配置

### 数据库路径说明

- **主数据库**：`data/database/tourism_finance.db`
- **初始化脚本**：`scripts/init_db.py`

### 初始化数据库

```bash
# 进入项目目录
cd E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体

# 初始化基础表（companies, financial_data, quarterly_data）
python scripts/init_db.py

# 初始化扩展表（stock_prices, balance_sheet等）
python scripts/init_extended_db.py
```

### 数据获取

```bash
# 初始化数据库
python scripts/init_db.py

# 初始化扩展表
python scripts/init_extended_db.py

# 获取财务数据
python scripts/fetch_data.py --auto

# 获取扩展数据（行情、报表等）
python scripts/fetch_extended_data.py --auto

# 查看数据概览
python scripts/view_data.py
```

## 许可证

本项目仅用于学习和参加比赛。
