# 文旅企业运营数据智能体 - 项目开发全文档

> **文档版本**: v1.3
> **创建日期**: 2026-02-02
> **更新日期**: 2026-02-03
> **项目状态**: 阶段7作品提交准备中
> **重要提示**: 本文档是项目的唯一权威来源，任何AI或开发者接手此项目时，**必须首先完整阅读本文档**，确保理解项目的根本目的和核心要求。

---

## 目录

1. [项目背景与根本目的](#一项目背景与根本目的)
2. [目标用户分析](#二目标用户分析)
3. [核心功能设计](#三核心功能设计)
4. [技术架构设计](#四技术架构设计)
4.5 [评分基准的科学依据](#四五评分基准的科学依据)
5. [模块化设计](#五模块化设计)
6. [数据层设计](#六数据层设计)
7. [依赖管理策略](#七依赖管理策略)
8. [开发规范](#八开发规范)
9. [开发路线图](#九开发路线图)
10. [AI接手指南](#十ai接手指南)
11. [附录](#十一附录)

---

## 一、项目背景与根本目的

### 1.1 比赛信息

| 属性 | 内容 |
|------|------|
| **比赛名称** | 2026年（第19届）中国大学生计算机设计大赛 - 大数据主题赛 |
| **赛题名称** | 智能体赋能的企业运营分析与决策支持系统 |
| **主办单位** | 中国大学生计算机设计大赛组委会 |
| **承办单位** | 东华大学 |
| **比赛性质** | 国家级A类学科竞赛 |
| **国赛时间** | 2026年7月17日-7月21日 |
| **决赛形式** | 现场答辩 |

### 1.2 赛题核心要求

**官方赛题原文**：
> 在数字化经济与人工智能深度融合的背景下，海量财报数据、研报等成为企业运营分析和资本市场的决策依据，但传统数据处理方式效率低、解读门槛高，难以匹配个性化需求。本赛题聚焦智能体在数据智能分析与决策支持领域的落地应用，要求以智能体为核心载体，聚焦特定领域，整合多源数据，打造高效、精准、易用的企业运营分析与决策支持服务工具。

**评分标准**：
- 主题创意（25%）
- 功能效果（25%）
- 技术实现（25%）
- 作品展示（25%）

### 1.3 团队背景

- **过往经验**: 曾开发"山西文旅AI智能体"项目（梧桐杯智能体赛道）
- **数据资源**: 当时有中国移动提供的6-7万条文旅相关数据
- **技术积累**: 熟悉智能体开发、文旅领域业务理解

### 1.4 项目定位

**本项目是**：
- 一个**从零搭建的智能体系统**（非基于现成平台）
- 一个**聚焦文旅产业的财务数据分析系统**
- 一个**面向企业运营决策的AI辅助工具**

**本项目不是**：
- ❌ 通用性的财务分析软件（需体现文旅行业特色）
- ❌ 简单的数据可视化大屏（需有智能体能力）
- ❌ 纯技术展示的Demo（需有实际业务价值）

### 1.5 ⭐ 根本目的（重要）

**本项目的根本目的**：参加2026年中国大学生计算机设计大赛大数据主题赛，并争取获得优异成绩。

**具体目标**：
1. **完成比赛要求**：提交完整的作品（设计报告+源码+部署包+视频）
2. **体现技术能力**：展示智能体、数据分析、AI应用的综合能力
3. **突出文旅特色**：结合团队经验，做出差异化亮点
4. **实现实用价值**：系统功能需真实可用，非纯Demo性质

**⚠️ 给AI接手者的核心提醒**：
- 如果你在开发过程中遇到技术方案的选择，请始终问自己：**这个方案能否帮助我们赢得比赛？**
- 功能的优先级是：**核心实用功能 > 文旅特色亮点 > 技术展示性功能**
- 任何偏离"参加比赛并争取优异成绩"这一根本目的的决策，都是错误的。

---

## 二、目标用户分析

### 2.1 用户画像（按优先级）

#### 第一优先级：比赛评委
- **特征**：教授、行业专家、技术评委
- **关注点**：
  - 技术创新性（智能体能力如何体现）
  - 完整性（功能是否齐全、展示是否完整）
  - 实用性（是否解决了真实问题）
  - 文旅特色（是否有行业深度）
- **使用场景**：决赛答辩时观看演示、提问

#### 第二优先级：个人投资者
- **特征**：关注文旅股票的个人投资者
- **核心需求**：
  - 快速了解文旅公司财务状况
  - 发现投资机会和风险
  - 获取专业的分析结论
- **典型问题**：
  - "黄山旅游2024年恢复得怎么样？"
  - "哪家文旅公司的现金流最好？"
  - "疫情后哪些公司恢复最快？"

#### 第三优先级：企业管理者
- **特征**：文旅企业的管理者、决策者
- **核心需求**：
  - 了解自身企业在行业中的位置
  - 发现经营问题和风险
  - 获取对标分析结果
- **典型问题**：
  - "我们公司和同行相比，财务表现如何？"
  - "公司目前有哪些财务风险需要关注？"

#### 第四优先级：行业研究员
- **特征**：券商研究员、行业分析师
- **核心需求**：
  - 快速获取行业数据
  - 进行多公司对比分析
  - 生成研究报告素材
- **典型问题**：
  - "帮我对比一下这几家景点类公司的财务指标"
  - "生成一份文旅行业2024年财务分析报告"

### 2.2 用户需求矩阵

| 用户角色 | 核心需求 | 期望功能 | 使用频率 |
|---------|---------|---------|---------|
| 比赛评委 | 技术展示、完整性、创新性 | 全部功能 | 低（答辩时） |
| 个人投资者 | 快速查询、投资建议 | 智能问数、风险洞察 | 高 |
| 企业管理者 | 对标分析、风险预警 | 运营评估、风险洞察 | 中 |
| 行业研究员 | 数据获取、报告生成 | 数据查询、报告生成 | 中 |

---

## 三、核心功能设计

### 3.1 功能优先级（重要！）

```
优先级P0（核心）：运营评估、风险洞察
优先级P1（亮点）：智能问数
优先级P2（辅助）：报告生成
```

**开发顺序**：
1. 先做P0功能（运营评估+风险洞察）→ 最实用、最核心
2. 再做P1功能（智能问数）→ 展示AI能力、差异化亮点
3. 最后做P2功能（报告生成）→ 让作品完整、展示效果好

### 3.2 功能1：运营评估（核心P0）

**功能描述**：对文旅企业的运营状况进行多维度评估，输出健康度评分和行业对标分析。

**评估维度**：
```
财务维度：
├── 盈利能力：营收、净利润、毛利率、净利率
├── 运营效率：总资产周转率、ROE、ROA
├── 成长性：营收同比增长率、净利润同比增长率
└── 偿债能力：流动比率、速动比率、资产负债率

文旅特色维度：
├── 疫情恢复度：2024 vs 2019/2020营收对比
├── 淡旺季波动：季度收入波动系数
├── 客单价变化：人均消费的变化趋势
└── 政策敏感度：政策发布前后的业绩变化
```

**输出形式**：
- 企业健康度评分（0-100分）
- 雷达图展示各维度得分
- 行业对标排名
- 文字分析结论

**技术实现要点**：
- 各维度指标的计算逻辑需在 `backend/core/analysis/financial.py` 中实现
- 文旅特色指标在 `backend/core/analysis/tourism.py` 中实现
- 评分算法需结合行业基准值，避免主观评分

### 3.3 功能2：风险洞察（核心P0）

**功能描述**：识别文旅企业的潜在风险，给出预警信号和应对建议。

**风险类型**：
```
财务风险：
├── 现金流风险：经营性现金流为负、现金流持续下降
├── 债务风险：资产负债率过高、利息保障倍数低
├── 盈利风险：连续亏损、毛利率大幅下降
└── 流动性风险：流动比率过低

经营风险：
├── 营收波动：季度营收波动过大
├── 客户集中：单一客户/地区收入占比过高
└── 依赖风险：对节假日/政策依赖度高

文旅特色风险：
├── 疫情依赖：疫情后恢复缓慢
├── 淡旺季风险：旺季过度集中、淡季亏损
└── 政策风险：政策变化敏感度高
```

**输出形式**：
- 风险等级（高/中/低）
- 风险清单（具体哪些风险）
- 风险原因分析
- 应对建议

**技术实现要点**：
- 风险识别规则在 `backend/core/analysis/risk.py` 中实现
- 每种风险需设定明确的阈值（可配置）
- 风险分析需结合LLM生成自然语言解释

### 3.4 功能3：智能问数（亮点P1）

**功能描述**：用户通过自然语言提问，系统理解意图并返回分析结果。

**核心能力**：
```
用户问题 → 意图识别 → 参数提取 → 工具调用 → 结果整合 → 自然语言回答
```

**支持的问题类型**：
1. **单公司查询**：
   - "黄山旅游2024年的营收是多少？"
   - "中青旅的现金流怎么样？"
2. **多公司对比**：
   - "对比黄山和峨眉山的净利润"
   - "哪家文旅公司的负债率最高？"
3. **筛选查询**：
   - "列出营收增长超过20%的公司"
   - "哪些公司现金流为负？"
4. **文旅特色查询**：
   - "疫情后哪些公司恢复最快？"
   - "哪家公司的季节性波动最小？"

**技术实现要点**：
- 使用LangChain框架构建Agent
- 意图识别使用智谱GLM
- 工具定义在 `backend/core/agent/tools.py`
- Prompt模板在 `backend/core/agent/prompts.py`

### 3.5 功能4：报告生成（辅助P2）

**功能描述**：根据分析结果自动生成结构化报告。

**报告类型**：
- 单公司深度分析报告
- 行业对比分析报告
- 投资建议摘要

**输出形式**：
- 在线预览（HTML格式）
- PDF导出
- 图表展示（ECharts）

---

## 四、技术架构设计

### 4.1 整体架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                           前端展示层                             │
│  Vue3 + Element Plus + ECharts                                   │
│  ├─ ChatPanel.vue（对话界面）                                    │
│  ├─ AnalysisPanel.vue（运营评估界面）                            │
│  ├─ RiskPanel.vue（风险洞察界面）                                │
│  └─ ReportPanel.vue（报告展示界面）                              │
├─────────────────────────────────────────────────────────────────┤
│                           API网关层                              │
│  FastAPI                                                         │
│  ├─ /api/chat（对话接口）                                        │
│  ├─ /api/analysis（运营评估接口）                                │
│  ├─ /api/risk（风险洞察接口）                                    │
│  └─ /api/report（报告生成接口）                                  │
├─────────────────────────────────────────────────────────────────┤
│                         智能体核心层                             │
│  LangChain + 智谱GLM                                             │
│  ├─ Agent（智能体主体）                                          │
│  ├─ Tools（工具集）                                              │
│  │   ├─ query_financial_data（查询财务数据）                     │
│  │   ├─ analyze_operation（运营评估）                            │
│  │   ├─ detect_risk（风险检测）                                  │
│  │   └─ compare_companies（公司对比）                           │
│  ├─ Chains（推理链）                                             │
│  └─ Memory（对话记忆）                                           │
├─────────────────────────────────────────────────────────────────┤
│                         业务逻辑层                               │
│  ├─ 财务分析引擎（financial.py）                                 │
│  ├─ 风险评估引擎（risk.py）                                      │
│  └─ 文旅特色分析（tourism.py）                                   │
├─────────────────────────────────────────────────────────────────┤
│                         数据访问层                               │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │          数据源适配器（DataAdapter Interface）              │  │
│  ├────────────────────────┬──────────────────────────────────┤  │
│  │   AKShareAdapter        │   TushareAdapter（预留）         │  │
│  │   （当前实现）           │   （后期扩展）                   │  │
│  └────────────────────────┴──────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────────┤
│                         数据存储层                               │
│  ├─ SQLite（结构化财务数据）                                      │
│  ├─ ChromaDB（向量知识库）                                        │
│  └─ 文件系统（原始数据、处理结果）                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 4.2 技术选型及理由

| 层级 | 技术选择 | 版本要求 | 选择理由 |
|------|---------|---------|---------|
| **后端框架** | FastAPI | 0.104+ | 高性能、自动文档、类型检查 |
| **前端框架** | Vue3 | 3.3+ | 现代化、生态好、组件丰富 |
| **UI组件** | Element Plus | 最新版 | Vue3官方推荐、组件齐全 |
| **图表库** | ECharts | 5.4+ | 功能强大、中文友好 |
| **LLM** | 智谱GLM | glm-4-plus | 中文能力强、价格合理 |
| **Agent框架** | LangChain | 0.1+ | 生态成熟、功能全面 |
| **向量库** | ChromaDB | 0.4+ | 轻量、易用、本地部署 |
| **数据库** | SQLite | 3.38+ | 无需服务、简单可靠 |
| **数据源** | AKShare | 最新版 | 免费、开源、数据全 |

### 4.3 关键技术决策说明

#### 决策1：为什么选择FastAPI而非Flask？
- **理由**：FastAPI自带类型检查、自动生成OpenAPI文档、异步支持更好
- **影响**：API接口定义更规范，后期维护更容易

#### 决策2：为什么用LangChain而非自研Agent框架？
- **理由**：LangChain生态成熟、工具丰富、社区活跃，适合比赛时间限制
- **影响**：开发速度快，可靠性有保障

#### 决策3：为什么用SQLite而非PostgreSQL？
- **理由**：SQLite无需额外部署、文件存储、够用即可
- **影响**：开发环境简单，后期可无缝迁移到PostgreSQL

#### 决策4：为什么用ChromaDB而非Milvus？
- **理由**：ChromaDB轻量、易用、本地部署，Milvus部署复杂
- **影响**：快速搭建知识库，满足比赛需求

---

## 四点五、评分基准的科学依据

### 4.5.1 评分基准来源说明

本系统的财务健康度评分和风险评估阈值均基于权威行业数据和研究报告，确保评分结果的科学性和可信度。

### 4.5.2 财务指标基准及来源

#### 健康度评分基准

| 指标 | 基准值 | 来源依据 | 代码位置 |
|------|--------|----------|----------|
| ROE（净资产收益率） | 10% | 龙头文旅企业ROE平均水平(7%-15%) | `backend/core/analysis/financial.py:37` |
| 毛利率 | 27.85% | 2024年一季度42家文旅集团财务均值 | `backend/core/analysis/financial.py:42` |
| 资产负债率 | 61% | 2024年旅游行业中位数61.08% | `backend/core/analysis/financial.py:39` |
| 流动比率 | 1.5 | 传统财务健康标准 | `backend/core/analysis/financial.py:40` |

#### 风险评估阈值

| 风险类型 | 高风险阈值 | 中风险阈值 | 来源依据 |
|---------|------------|------------|----------|
| 现金流风险 | 经营性现金流为负 | - | 财务困境预警信号 |
| 债务风险 | 资产负债率>70% | 资产负债率>60% | 信用评级标准 |
| 盈利风险 | 连续4期亏损 | 连续2期亏损 | 财务恶化判断标准 |
| 流动性风险 | 流动比率<1.0 | - | 短期偿债压力标准 |

### 4.5.3 权威数据来源

**评级机构报告**：
- 新世纪评级：《文旅基础设施与运营行业2024年信用回顾与2025年展望》
- 联合资信：《2024年旅游行业运行分析》

**行业研究报告**：
- 2024年文旅集团财务分析报告（42家样本）
- 券商研报：旅游行业2025年半年度总结及展望

**官方统计数据**：
- 国家统计局：2024年国内旅游市场数据
  - 国内游客出游总花费5.75万亿元，同比增长17.1%
  - 全国旅游及相关产业增加值占GDP比重为4.35%

### 4.5.4 细分行业差异说明

文旅行业不同细分领域的财务指标存在显著差异：

| 细分领域 | 毛利率特点 | ROE特点 | 备注 |
|---------|-----------|---------|------|
| 景区索道 | 高（可达87.6%） | 较高 | 资产重、现金流好 |
| 旅行社 | 低（普遍低于10%） | 一般 | 净利率仅约2% |
| 在线旅游平台 | 很高（可达80%） | 高 | 轻资产、规模效应 |
| 酒店 | 中等（30%左右） | 中等 | 固定成本高 |

**注意**：本系统当前使用统一的基准值进行评分，未来可考虑按细分领域设置差异化基准。

### 4.5.5 数据验证

经查证，项目原始设定的基准值与真实行业数据高度接近：

| 指标 | 项目原始设定 | 真实行业数据 | 偏差 |
|------|-------------|-------------|------|
| ROE | 10% | 优秀企业7%-15% | ✅ 合理区间内 |
| 毛利率 | 30% | 行业均值27.85% | ✅ 误差约7% |
| 资产负债率 | 60% | 行业中位数61.08% | ✅ 误差约2% |

**结论**：项目团队的原始基准设定具有良好的行业判断依据。

### 4.5.6 代码实现

后端代码中的基准值定义及来源注释：

```python
# backend/core/analysis/financial.py
class FinancialAnalyzer(AnalysisEngine):
    # 行业基准值（用于评分）
    BENCHMARKS = {
        "roe": 10.0,           # ROE基准10% - 参考龙头文旅企业ROE平均水平(7%-15%)
        "roa": 5.0,            # ROA基准5% - 文旅行业经验值
        "debt_ratio": 61.0,    # 资产负债率基准61% - 参考2024年旅游行业中位数61.08%
        "current_ratio": 1.5,  # 流动比率基准1.5 - 传统财务健康标准
        "gross_margin": 27.85,  # 毛利率基准27.85% - 参考2024年一季度42家文旅集团财务均值
    }

    # 数据来源说明
    DATA_SOURCES = [
        "新世纪评级：《文旅基础设施与运营行业2024年信用回顾与2025年展望》",
        "联合资信：《2024年旅游行业运行分析》",
        "2024年文旅集团财务分析报告（42家样本）",
        "国家统计局：2024年国内旅游市场数据"
    ]
```

### 4.5.7 前端展示

前端分析页面新增"评分基准与数据来源"卡片，向用户展示评分依据（见 `frontend/src/views/AnalysisView.vue:342-381`）。

### 4.5.8 免责声明

本系统提供的财务评分和分析仅供参考，不构成任何投资建议。文旅企业财务状况受多种因素影响，建议结合更多信息和专业建议进行综合判断。

---

## 五、模块化设计

### 5.1 模块划分原则

**核心原则**：每个模块应该是**独立可测试**的，并且**可以被新的AI或开发者接手**而不需要理解其他模块。

**具体原则**：
1. **单一职责**：每个模块只做一件事
2. **接口明确**：模块之间通过明确的接口通信
3. **依赖最小**：模块之间尽量减少依赖
4. **文档完整**：每个模块都有清晰的文档说明

### 5.2 核心模块定义

#### 模块1：数据获取模块（data/adapters）

**职责**：从数据源获取原始数据

**接口定义**：
```python
# backend/data/adapters/base.py
from abc import ABC, abstractmethod
from typing import List, Dict, Any

class DataAdapter(ABC):
    """数据源适配器抽象基类"""

    @abstractmethod
    def get_stock_list(self) -> List[Dict[str, Any]]:
        """获取股票列表"""
        pass

    @abstractmethod
    def get_financial_data(self, stock_code: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """获取财务数据"""
        pass

    @abstractmethod
    def get quarterly_data(self, stock_code: str, year: int, quarter: int) -> Dict[str, Any]:
        """获取季度数据"""
        pass
```

**实现类**：
- `AKShareAdapter`：使用AKShare实现上述接口
- `TushareAdapter`：预留，后期实现

#### 模块2：数据分析模块（core/analysis）

**职责**：对财务数据进行分析，计算各种指标

**接口定义**：
```python
# backend/core/analysis/base.py
from abc import ABC, abstractmethod
from typing import Dict, Any

class AnalysisEngine(ABC):
    """分析引擎抽象基类"""

    @abstractmethod
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """执行分析"""
        pass
```

**实现类**：
- `FinancialAnalyzer`：财务指标分析
- `RiskAnalyzer`：风险识别与分析
- `TourismAnalyzer`：文旅特色分析

#### 模块3：Agent模块（core/agent）

**职责**：智能体逻辑，包括意图识别、工具调用、结果整合

**关键组件**：
- `chains.py`：定义LangChain的推理链
- `tools.py`：定义Agent可调用的工具
- `prompts.py`：定义提示词模板

#### 模块4：API模块（api）

**职责**：提供HTTP接口，连接前后端

**端点定义**：
- `POST /api/chat`：对话接口
- `POST /api/analysis`：运营评估接口
- `POST /api/risk`：风险洞察接口
- `POST /api/report`：报告生成接口

### 5.3 模块依赖关系

```
                    ┌─────────────┐
                    │  API模块    │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │  Agent模块  │
                    └──────┬──────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
    ┌────▼────┐     ┌─────▼─────┐     ┌────▼────┐
    │数据分析  │     │ 向量知识库 │     │ 数据仓库 │
    └────┬────┘     └───────────┘     └────┬────┘
         │                                   │
    ┌────▼───────────────────────────────────▼────┐
    │           数据获取模块（adapters）            │
    └──────────────────────────────────────────────┘
```

**依赖说明**：
- API模块依赖Agent模块
- Agent模块依赖数据分析模块和向量知识库
- 数据分析模块依赖数据仓库
- 所有模块最终依赖数据获取模块

### 5.4 模块接手指南

**假设场景**：新的AI需要接手"风险评估"模块的开发

**接手步骤**：
1. 阅读 `backend/core/analysis/risk.py` 的代码
2. 阅读 `backend/core/analysis/base.py` 了解接口定义
3. 阅读 `tests/test_risk.py` 了解测试用例
4. 理解输入数据格式和输出数据格式
5. 修改或扩展风险识别逻辑

**注意事项**：
- 不要修改 `base.py` 中的接口定义（除非所有模块都需要改）
- 新增功能时，先在 `base.py` 中定义抽象方法
- 修改后必须运行测试确保不破坏现有功能

---

## 六、数据层设计

### 6.1 目标公司名单

**重点公司（8家，深度分析）**：

| 序号 | 股票代码 | 公司名称 | 类型 | AKShare代码 |
|------|---------|---------|------|-------------|
| 1 | 600054 | 黄山旅游 | 景点旅游 | sh600054 |
| 2 | 000888 | 峨眉山A | 景点旅游 | sz000888 |
| 3 | 002059 | 云南旅游 | 景点旅游 | sz002059 |
| 4 | 600138 | 中青旅 | 旅行社 | sh600138 |
| 5 | 601888 | 中国中免 | 旅行社 | sh601888 |
| 6 | 300144 | 宋城演艺 | 文化娱乐 | sz300144 |
| 7 | 000069 | 华侨城A | 文化娱乐 | sz000069 |
| 8 | 600754 | 锦江酒店 | 酒店餐饮 | sh600754 |

**注意**：AKShare的股票代码格式是`sh`或`sz`前缀+6位数字。

### 6.2 数据需求清单

#### 必需数据（P0）

| 数据类型 | 时间范围 | 频率 | 获取方式 |
|---------|---------|------|---------|
| 资产负债表 | 2019-2024 | 年度 | AKShare: stock_balance_sheet_by_yearly_em |
| 利润表 | 2019-2024 | 年度 | AKShare: stock_profit_sheet_by_yearly_em |
| 现金流量表 | 2019-2024 | 年度 | AKShare: stock_cash_flow_sheet_by_yearly_em |
| 财务指标 | 2019-2024 | 年度 | AKShare: stock_financial_analysis_indicator |
| 季度财务数据 | 2020-2024 | 季度 | AKShare: stock_profit_sheet_by_report_em |

#### 辅助数据（P1）

| 数据类型 | 用途 | 获取方式 |
|---------|------|---------|
| 股票基本信息 | 公司基础信息 | AKShare: stock_individual_info_em |
| 行业研报 | 了解行业趋势 | 手动收集或爬取 |
| 宏观数据 | 疫情影响分析 | 国家统计局 |

### 6.3 数据模型设计

#### 表1：companies（公司信息表）

```sql
CREATE TABLE companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL UNIQUE,  -- 股票代码（如 sh600054）
    company_name TEXT NOT NULL,        -- 公司名称
    company_type TEXT,                 -- 公司类型（景点/旅行社/文化娱乐/酒店）
    listing_date TEXT,                 -- 上市日期
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 表2：financial_data（财务数据表）

```sql
CREATE TABLE financial_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,          -- 股票代码
    report_date TEXT NOT NULL,         -- 报告日期（YYYY-MM-DD）
    report_type TEXT NOT NULL,         -- 报告类型（annual/quarterly）

    -- 资产负债表数据
    total_assets REAL,                 -- 总资产
    total_liabilities REAL,            -- 总负债
    equity REAL,                       -- 股东权益

    -- 利润表数据
    revenue REAL,                      -- 营业收入
    net_profit REAL,                   -- 净利润
    gross_profit_margin REAL,          -- 毛利率

    -- 现金流量表数据
    operating_cash_flow REAL,          -- 经营活动现金流

    -- 财务指标
    roe REAL,                         -- 净资产收益率
    roa REAL,                         -- 总资产收益率
    debt_to_asset_ratio REAL,          -- 资产负债率
    current_ratio REAL,                -- 流动比率

    UNIQUE(stock_code, report_date, report_type),
    FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
);
```

#### 表3：quarterly_data（季度数据表）

```sql
CREATE TABLE quarterly_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,          -- 1/2/3/4
    revenue REAL,                      -- 季度营收
    net_profit REAL,                   -- 季度净利润
    operating_cash_flow REAL,          -- 季度经营现金流

    UNIQUE(stock_code, year, quarter),
    FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
);
```

#### 扩展数据表（阶段6新增）

#### 表4：stock_prices（股票行情表）

```sql
CREATE TABLE stock_prices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    trade_date TEXT NOT NULL,          -- 交易日期
    open_price REAL,                   -- 开盘价
    high_price REAL,                   -- 最高价
    low_price REAL,                    -- 最低价
    close_price REAL,                  -- 收盘价
    volume REAL,                       -- 成交量
    amount REAL,                       -- 成交额
    amplitude REAL,                    -- 振幅
    change_pct REAL,                   -- 涨跌幅
    change_amount REAL,                -- 涨跌额
    turnover REAL,                     -- 换手率
    UNIQUE(stock_code, trade_date),
    FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
);
```

#### 表5：balance_sheet（资产负债表）

```sql
CREATE TABLE balance_sheet (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    report_date TEXT NOT NULL,
    report_type TEXT NOT NULL,

    -- 流动资产
    current_assets REAL,
    cash_equivalents REAL,
    accounts_receivable REAL,
    inventory REAL,

    -- 非流动资产
    non_current_assets REAL,
    fixed_assets REAL,
    intangible_assets REAL,

    -- 流动负债
    current_liabilities REAL,
    accounts_payable REAL,

    -- 非流动负债
    non_current_liabilities REAL,
    long_term_borrowings REAL,

    -- 股东权益
    total_owner_equities REAL,
    paid_in_capital REAL,
    retained_earnings REAL,

    UNIQUE(stock_code, report_date, report_type),
    FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
);
```

#### 表6：income_statement（利润表）

```sql
CREATE TABLE income_statement (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    report_date TEXT NOT NULL,
    report_type TEXT NOT NULL,

    -- 收入
    total_operating_revenue REAL,
    operating_revenue REAL,

    -- 成本费用
    total_operating_cost REAL,
    operating_cost REAL,
    sales_expense REAL,
    administrative_expense REAL,
    finance_expense REAL,

    -- 利润
    operating_profit REAL,
    total_profit REAL,
    income_tax_expense REAL,
    net_profit REAL,

    -- 每股数据
    basic_eps REAL,
    diluted_eps REAL,

    UNIQUE(stock_code, report_date, report_type),
    FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
);
```

#### 表7：cash_flow_statement（现金流量表）

```sql
CREATE TABLE cash_flow_statement (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    report_date TEXT NOT NULL,
    report_type TEXT NOT NULL,

    -- 经营活动现金流
    net_cash_from_operating REAL,
    -- 投资活动现金流
    net_cash_from_investing REAL,
    -- 筹资活动现金流
    net_cash_from_financing REAL,

    -- 现金净增加
    net_cash_increase REAL,
    cash_at_beginning REAL,
    cash_at_end REAL,

    UNIQUE(stock_code, report_date, report_type),
    FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
);
```

#### 表8：financial_indicators（财务指标表）

```sql
CREATE TABLE financial_indicators (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    report_date TEXT NOT NULL,
    report_type TEXT NOT NULL,

    -- 盈利能力指标
    roe REAL,
    roa REAL,
    gross_profit_margin REAL,
    net_profit_margin REAL,

    -- 偿债能力指标
    debt_to_asset_ratio REAL,
    current_ratio REAL,
    quick_ratio REAL,

    -- 成长能力指标
    revenue_growth_rate REAL,
    profit_growth_rate REAL,

    UNIQUE(stock_code, report_date, report_type),
    FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
);
```

#### 表9：dividend_history（分红送股历史）

```sql
CREATE TABLE dividend_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    dividend_year TEXT NOT NULL,

    -- 分红信息
    cash_dividend REAL,
    bonus_share_ratio REAL,
    capital_reserve_ratio REAL,

    -- 重要日期
    record_date TEXT,
    ex_dividend_date TEXT,
    payout_date TEXT,

    -- 其他信息
    dividend_per_share REAL,
    announcement_date TEXT,

    UNIQUE(stock_code, dividend_year),
    FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
);
```

### 6.4 数据适配器实现

**文件位置**：`backend/data/adapters/akshare.py`

```python
import akshare as ak
from typing import List, Dict, Any
from .base import DataAdapter

class AKShareAdapter(DataAdapter):
    """AKShare数据适配器"""

    def __init__(self):
        self.name = "AKShare"

    def get_stock_list(self) -> List[Dict[str, Any]]:
        """获取文旅公司股票列表"""
        # 这里返回硬编码的8家公司列表
        return [
            {"stock_code": "sh600054", "company_name": "黄山旅游", "type": "景点旅游"},
            {"stock_code": "sz000888", "company_name": "峨眉山A", "type": "景点旅游"},
            # ... 其他公司
        ]

    def get_financial_data(self, stock_code: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """获取财务数据"""
        # AKShare代码示例：
        # ak.stock_balance_sheet_by_yearly_em(symbol="600054")
        # ak.stock_profit_sheet_by_yearly_em(symbol="600054")
        pass
```

---

## 七、依赖管理策略

### 7.1 ⚠️ 最重要的问题：依赖冲突

**问题背景**：
- 借助AI编程时，可能会有多个AI会话参与开发
- 不同AI可能选择不同版本的依赖
- 最终可能导致依赖冲突、项目无法运行

**核心原则**：
1. **严格锁定依赖版本**
2. **增量添加依赖**（不要一次性添加一堆）
3. **每次添加后立即测试**
4. **使用虚拟环境隔离**

### 7.2 依赖版本管理策略

#### 策略1：requirements.txt严格版本

**文件位置**：`backend/requirements.txt`

**格式要求**：
```txt
# 核心框架 - 锁定主版本号
fastapi==0.104.1
uvicorn[standard]==0.24.0
langchain==0.1.0
langchain-community==0.0.10

# 数据库
chromadb==0.4.18
sqlalchemy==2.0.23

# 数据获取
akshare==1.12.0
pandas==2.1.4

# LLM
zhipuai==2.0.1

# 工具库
python-dotenv==1.0.0
pydantic==2.5.0
pydantic-settings==2.1.0

# 可视化（如需要）
matplotlib==3.8.2
seaborn==0.13.0
```

**重要规则**：
1. 所有依赖都必须指定版本号（不要用>=或~=）
2. 添加新依赖时，先检查是否与现有依赖冲突
3. 记录每个依赖的用途（在注释中）

#### 策略2：依赖添加检查清单

**添加新依赖时，必须执行以下步骤**：

```bash
# 1. 激活虚拟环境
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 2. 添加依赖到requirements.txt（编辑文件）

# 3. 安装依赖
pip install -r requirements.txt

# 4. 检查依赖冲突
pip check

# 5. 运行测试
pytest tests/

# 6. 如果以上都通过，提交代码
git add requirements.txt
git commit -m "添加新依赖: xxx==x.x.x，用途：xxx"
```

#### 策略3：虚拟环境隔离

**项目根目录创建虚拟环境**：

```bash
# 进入项目目录
cd E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r backend/requirements.txt
```

**规则**：
- 所有开发都在虚拟环境中进行
- 不要在系统Python中安装依赖
- .gitignore中包含venv/

### 7.3 依赖冲突预防措施

#### 措施1：依赖关系图

**文件位置**：`backend/DEPENDENCIES.md`

**内容示例**：
```markdown
# 依赖关系说明

## 核心依赖关系

```
FastAPI
├── pydantic (必须兼容)
├── starlette (FastAPI自带)
└── uvicorn (运行服务)

LangChain
├── pydantic (必须兼容)
├── langchain-core
├── langchain-community
└── 各种工具集成

ChromaDB
├── pydantic
├── requests
└── 各种向量库依赖
```

## 已知冲突

- langchain 0.1.x 与 pydantic 1.x 不兼容，必须用 pydantic 2.x
- chromadb 0.4.x 需要 pydantic 2.x

## 添加新依赖前检查

1. 查看该依赖的依赖关系
2. 检查是否与现有依赖冲突
3. 运行 `pip check` 验证
```

#### 措施2：持续集成检查

**文件位置**：`.github/workflows/test.yml`（可选）

```yaml
name: 依赖检查

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: 设置Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      - name: 安装依赖
        run: |
          pip install -r backend/requirements.txt
          pip check  # 检查依赖冲突
      - name: 运行测试
        run: pytest backend/tests/
```

---

## 八、开发规范

### 8.1 代码风格

**遵循PEP 8标准**，使用以下工具自动检查：

```bash
pip install black flake8 isort

# 格式化代码
black backend/

# 检查代码规范
flake8 backend/

# 排序import
isort backend/
```

### 8.2 命名规范

| 类型 | 规范 | 示例 |
|------|------|------|
| 文件名 | 小写下划线 | `financial_analyzer.py` |
| 类名 | 大驼峰 | `FinancialAnalyzer` |
| 函数名 | 小写下划线 | `calculate_roe()` |
| 变量名 | 小写下划线 | `total_assets` |
| 常量名 | 大写下划线 | `MAX_DEBT_RATIO` |

### 8.3 文档规范

**每个模块都必须有docstring**：

```python
def calculate_roe(net_profit: float, equity: float) -> float:
    """
    计算净资产收益率（ROE）

    Args:
        net_profit: 净利润（单位：元）
        equity: 股东权益（单位：元）

    Returns:
        ROE值（百分比形式）

    Raises:
        ValueError: 当equity为0时

    Example:
        >>> calculate_roe(1000000, 10000000)
        10.0
    """
    if equity == 0:
        raise ValueError("股东权益不能为0")
    return (net_profit / equity) * 100
```

### 8.4 Git工作流

**分支策略**：
- `main`：稳定版本，只合并经过测试的代码
- `dev`：开发版本
- `feature/xxx`：功能分支

**提交规范**：
```bash
# 功能开发
git checkout -b feature/risk-analyzer
git commit -m "feat: 实现风险识别模块

- 新增财务风险识别逻辑
- 新增经营风险识别逻辑
- 添加单元测试

Closes #123"

# Bug修复
git commit -m "fix: 修复ROE计算错误

当equity为负数时，应该返回负值而非报错

Fixes #124"
```

---

## 九、开发路线图

### 9.1 里程碑规划

```
阶段0：环境搭建与验证（1-2天）
├─ 创建项目目录
├─ 配置虚拟环境
├─ 验证智谱API可用性
└─ 验证AKShare可获取文旅数据

阶段1：数据管道搭建（3-5天）
├─ 实现数据适配器（AKShare）
├─ 设计并创建SQLite数据库
├─ 获取并存储8家公司财务数据
└─ 数据清洗和预处理

阶段2：核心分析功能（5-7天）
├─ 实现财务分析引擎
├─ 实现风险评估引擎
├─ 实现文旅特色分析
└─ 单元测试

阶段3：智能体集成（5-7天）
├─ 配置LangChain
├─ 设计Agent工具链
├─ 实现智能问数功能
└─ 提示词工程

阶段4：后端API开发（3-5天）
├─ FastAPI框架搭建
├─ 实现各功能模块API
├─ API文档生成
└─ 接口测试

阶段5：前端界面开发（5-7天）
├─ Vue3项目初始化
├─ 开发核心页面和组件
├─ ECharts图表集成
└─ 前后端联调

阶段6：系统集成与测试（3-5天）
├─ 端到端测试
├─ 性能优化
├─ Bug修复
└─ 用户体验优化

阶段6.5：数据扩展（已完成）
├─ 扩展数据库表结构（6个新表）
├─ 扩展AKShare数据适配器
├─ 添加Tushare适配器（可选）
├─ 扩展数据仓库查询方法
└─ 创建扩展数据获取脚本

阶段7：作品提交准备（3-5天）
├─ 设计报告撰写
├─ 展示视频录制（5-8分钟）
├─ 答辩PPT准备
└─ 部署包整理
```

### 9.2 阶段0详细说明：环境搭建与验证

这是**最关键的阶段**，决定了后续开发的顺畅程度。

**任务清单**：

1. **创建项目目录**：
```bash
mkdir -p E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体\backend
mkdir -p E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体\frontend
mkdir -p E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体\data\raw
mkdir -p E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体\data\processed
mkdir -p E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体\data\database
mkdir -p E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体\scripts
mkdir -p E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体\tests
```

2. **配置Python虚拟环境**：
```bash
cd E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体
python -m venv venv
venv\Scripts\activate  # Windows
```

3. **创建初始requirements.txt**：
```txt
# 最小依赖，用于验证
zhipuai==2.0.1
akshare==1.12.0
python-dotenv==1.0.0
```

4. **配置环境变量**：
```bash
# .env文件
ZHIPUAI_API_KEY=01f0348320004d4ab41df2c499db9f0b.LOV0kQSPnIR02GN0
```

5. **验证脚本**：`scripts/verify_env.py`
```python
"""
环境验证脚本
用于验证关键依赖是否可用
"""
import os
from dotenv import load_dotenv

# 验证1：智谱API
print("验证1：测试智谱API...")
try:
    from zhipuai import ZhipuAI
    load_dotenv()
    api_key = os.getenv("ZHIPUAI_API_KEY")
    client = ZhipuAI(api_key=api_key)
    response = client.chat.completions.create(
        model="glm-4-flash",
        messages=[{"role": "user", "content": "你好"}],
    )
    print(f"✅ 智谱API可用，响应：{response.choices[0].message.content}")
except Exception as e:
    print(f"❌ 智谱API不可用：{e}")

# 验证2：AKShare
print("\n验证2：测试AKShare...")
try:
    import akshare as ak
    # 测试获取黄山旅游股票信息
    data = ak.stock_individual_info_em(symbol="600054")
    print(f"✅ AKShare可用，获取到黄山旅游信息：{len(data)}条")
except Exception as e:
    print(f"❌ AKShare不可用：{e}")

# 验证3：AKShare获取财务数据
print("\n验证3：测试AKShare获取财务数据...")
try:
    import akshare as ak
    # 测试获取资产负债表
    data = ak.stock_balance_sheet_by_yearly_em(symbol="600054")
    print(f"✅ AKShare可以获取财务数据，获取到{len(data)}行数据")
    print(f"   列：{list(data.columns)}")
except Exception as e:
    print(f"❌ AKShare无法获取财务数据：{e}")
```

6. **运行验证**：
```bash
pip install -r requirements.txt
python scripts/verify_env.py
```

**预期输出**：
```
验证1：测试智谱API...
✅ 智谱API可用，响应：你好！有什么我可以帮助你的吗？

验证2：测试AKShare...
✅ AKShare可用，获取到黄山旅游信息：35条

验证3：测试AKShare获取财务数据...
✅ AKShare可以获取财务数据，获取到XX行数据
   列：['报告期', '资产总计', ...]
```

**如果验证失败**：
- 检查网络连接
- 检查API密钥是否正确
- 检查akshare版本是否最新

---

## 十、AI接手指南

### 10.1 快速理解项目

**第1步：阅读本文档的前5章**
- 项目背景与根本目的（第一章）
- 目标用户分析（第二章）
- 核心功能设计（第三章）
- 技术架构设计（第四章）
- 模块化设计（第五章）

**第2步：查看项目目录**
```bash
cd E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体
ls -la
tree -L 2
```

**第3步：运行验证脚本**
```bash
python scripts/verify_env.py
```

**第4步：查看当前开发进度**
```bash
# 查看未完成的功能
cat TODO.md
# 或查看Git提交历史
git log --oneline -10
```

### 10.2 开发环境搭建

**完整步骤**：

1. **克隆项目**（如果还没有）：
```bash
git clone <repository_url>
cd 文旅财报智能体
```

2. **创建并激活虚拟环境**：
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

3. **安装依赖**：
```bash
pip install -r backend/requirements.txt
pip check  # 确认无依赖冲突
```

4. **配置环境变量**：
```bash
cp .env.example .env
# 编辑.env文件，填入API密钥
```

5. **运行验证**：
```bash
python scripts/verify_env.py
```

6. **运行测试**：
```bash
pytest backend/tests/ -v
```

### 10.3 常见问题

**问题1：依赖冲突**

症状：
```
ERROR: pip's dependency resolver does not currently take into account all the packages that are installed.
```

解决：
```bash
# 查看冲突
pip check

# 重新创建虚拟环境
rm -rf venv
python -m venv venv
venv\Scripts\activate
pip install -r backend/requirements.txt
```

**问题2：智谱API调用失败**

症状：
```
zhipuai.errors.APIError: Invalid API key
```

解决：
1. 检查.env文件中的API密钥是否正确
2. 检查API密钥是否过期
3. 确认网络可以访问zhipuai.cn

**问题3：AKShare无法获取数据**

症状：
```
HTTPError: 404 Not Found
```

解决：
1. 检查akshare版本是否最新
2. 检查网络连接
3. 尝试更换数据源接口

**问题4：数据库连接失败**

症状：
```
sqlite3.OperationalError: no such table: companies
```

解决：
```bash
python scripts/init_db.py
```

### 10.4 开发建议

**给AI接手者的建议**：

1. **先理解，再动手**：阅读相关模块的代码和文档
2. **小步快跑**：每次只修改一个小功能，立即测试
3. **保持兼容**：修改接口时，确保所有调用方都能正常工作
4. **写测试**：新功能必须有测试
5. **记录依赖**：添加新依赖时，更新requirements.txt和DEPENDENCIES.md

---

## 十一、附录

### 11.1 参考资料

**比赛相关**：
- [中国大学生计算机设计大赛官网](https://www.jsjds.com.cn/)
- [2025年大数据主题赛公告](https://jsjds.dhu.edu.cn/2025/0322/c20379a371449/page.htm)
- [和鲸社区 - 4C大赛优秀作品](https://www.heywhale.com)

**技术文档**：
- [FastAPI官方文档](https://fastapi.tiangolo.com/zh/)
- [LangChain官方文档](https://python.langchain.com/docs/get_started/introduction)
- [智谱AI API文档](https://open.bigmodel.cn/dev/api)
- [AKShare文档](https://akshare.akfamily.xyz/)
- [ChromaDB文档](https://docs.trychroma.com/)
- [Vue3官方文档](https://cn.vuejs.org/)
- [Element Plus文档](https://element-plus.org/zh-CN/)

**文旅公司数据**：
- [巨潮资讯网](https://www.cninfo.com.cn/)
- [东方财富网数据中心](https://data.eastmoney.com/)

### 11.2 关键文件清单

| 文件路径 | 用途 | 重要性 |
|---------|------|--------|
| `POC_README.md` | 本文档 | ⭐⭐⭐⭐⭐ |
| `.env` | 环境变量（含API密钥） | ⭐⭐⭐⭐⭐ |
| `backend/requirements.txt` | Python依赖 | ⭐⭐⭐⭐⭐ |
| `backend/core/agent/tools.py` | Agent工具定义 | ⭐⭐⭐⭐ |
| `backend/core/analysis/financial.py` | 财务分析引擎 | ⭐⭐⭐⭐ |
| `backend/core/analysis/risk.py` | 风险评估引擎 | ⭐⭐⭐⭐ |
| `backend/data/adapters/base.py` | 数据适配器接口 | ⭐⭐⭐⭐ |
| `backend/data/adapters/akshare.py` | AKShare适配器 | ⭐⭐⭐⭐ |
| `backend/data/adapters/tushare.py` | Tushare适配器（可选） | ⭐⭐⭐ |
| `scripts/init_db.py` | 数据库初始化 | ⭐⭐⭐⭐ |
| `scripts/init_extended_db.py` | 扩展表初始化 | ⭐⭐⭐ |
| `scripts/fetch_data.py` | 财务数据获取 | ⭐⭐⭐⭐ |
| `scripts/fetch_extended_data.py` | 扩展数据获取 | ⭐⭐⭐ |
| `scripts/view_data.py` | 数据查看工具 | ⭐⭐⭐ |

### 11.3 联系方式

- **赛题咨询**：林老师 jingsai@tipdm.com
- **和鲸社区**：https://www.heywhale.com

---

## 文档变更记录

| 版本 | 日期 | 变更内容 | 作者 |
|------|------|---------|------|
| v1.0 | 2026-02-02 | 初始版本，完整项目文档 | Claude |
| v1.1 | 2026-02-02 | 更新项目状态，阶段5（前端开发）已完成 | Claude |
| v1.2 | 2026-02-02 | 更新阶段6数据扩展功能，添加6个新数据表 | Claude |
| v1.3 | 2026-02-03 | 更新阶段7状态，添加数据库配置说明，更新启动命令 | Claude |

---

**⚠️ 最后提醒**：

本文档是项目的**唯一权威来源**。任何开发决策都应该以本文档为依据。如果你在开发过程中发现本文档有遗漏或错误之处，请立即更新本文档，并记录变更原因。

**项目的根本目的是**：参加2026年中国大学生计算机设计大赛大数据主题赛，并争取获得优异成绩。

**永远不要忘记这一点**。
