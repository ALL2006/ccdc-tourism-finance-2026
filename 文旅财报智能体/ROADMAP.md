# 中国大学生计算机设计大赛 - 文旅财报智能体项目功能扩展路线图

> **文档说明**：本文档记录了文旅财报智能体项目的功能扩展计划，包含ESG分析、情绪分析、多模态报告等模块的详细设计方案。
> **创建时间**：2026-02-14
> **适用对象**：项目开发人员、AI辅助开发（AHG）

---

## 一、项目背景

### 1.1 项目概述
- **项目名称**：文旅企业运营数据智能体
- **参赛类别**：2026年中国大学生计算机设计大赛 - 大数据主题赛
- **技术架构**：FastAPI后端 + Vue3前端 + GLM-4 AI Agent

### 1.2 目标公司（8家文旅上市公司）
| 类别 | 公司 | 股票代码 |
|------|------|----------|
| 景点旅游 | 黄山旅游 | sh600054 |
| 景点旅游 | 峨眉山A | sz000888 |
| 景点旅游 | 云南旅游 | sz002059 |
| 旅行社 | 中青旅 | sh600138 |
| 旅行社 | 中国中免 | sh601888 |
| 文化娱乐 | 宋城演艺 | sz300144 |
| 文化娱乐 | 华侨城A | sz000069 |
| 酒店餐饮 | 锦江酒店 | sh600754 |

---

## 二、功能扩展优先级

| 优先级 | 功能模块 | 竞赛价值 | 实现难度 | 工作量 | 状态 |
|--------|----------|----------|----------|--------|------|
| P0 | ESG分析 | ⭐⭐⭐⭐⭐ | 中 | 3-5天 | 🚀 开发中 |
| P0 | 情绪分析 | ⭐⭐⭐⭐⭐ | 中 | 3-4天 | 待开始 |
| P0 | 多模态报告 | ⭐⭐⭐⭐⭐ | 高 | 5-7天 | 待开始 |
| P1 | 产业链分析 | ⭐⭐⭐⭐ | 低 | 2-3天 | 待开始 |
| P1 | 预测分析 | ⭐⭐⭐⭐ | 高 | 5-7天 | 待开始 |
| P1 | 知识图谱 | ⭐⭐⭐⭐ | 高 | 7-10天 | 待开始 |
| P2 | 3D可视化 | ⭐⭐⭐ | 中 | 3-5天 | 待开始 |
| P2 | 实时监控 | ⭐⭐⭐ | 低 | 2-3天 | 待开始 |

---

## 三、ESG分析模块（完整版）

### 3.1 模块概述
- **竞赛价值**：⭐⭐⭐⭐⭐ 符合可持续发展趋势，评委关注度极高
- **功能描述**：对文旅企业进行环境(Environment)、社会(Social)、治理(Governance)三个维度的评分分析
- **数据来源**：生态环境部、人社部、交易所、企业社会责任报告

### 3.2 ESG数据表设计

```sql
-- ESG数据表
CREATE TABLE esg_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,           -- 股票代码
    year INTEGER NOT NULL,              -- 年份
    report_date DATE,                   -- 报告日期

    -- 环境维度 (0-100分)
    carbon_emissions REAL,               -- 碳排放量(吨)
    environmental_investment REAL,     -- 环保投资额(万元)
    penalty_count INTEGER DEFAULT 0,    -- 环保处罚次数
    green_patents INTEGER DEFAULT 0,    -- 绿色专利数
    energy_consumption REAL,            -- 能源消耗量
    renewable_energy_ratio REAL,       -- 可再生能源占比

    -- 社会维度 (0-100分)
    employee_count INTEGER,             -- 员工人数
    social_security_ratio REAL,        -- 社保缴纳率
    customer_satisfaction REAL,        -- 客户满意度
    community_investment REAL,        -- 社区投资额(万元)
    employee_training_hours REAL,     -- 员工培训时长
    gender_diversity REAL,             -- 性别多样性

    -- 治理维度 (0-100分)
    independent_directors INTEGER,     -- 独立董事数
    board_size INTEGER,                -- 董事会规模
    board_diversity REAL,              -- 董事会多样性
    related_transactions REAL,         -- 关联交易金额(万元)
    audit_opinion TEXT,                -- 审计意见
    executive_turnover REAL,           -- 高管离职率

    FOREIGN KEY (stock_code) REFERENCES companies(stock_code),
    UNIQUE(stock_code, year)
);

-- ESG行业基准表
CREATE TABLE esg_benchmarks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    industry TEXT NOT NULL,           -- 行业
    year INTEGER NOT NULL,             -- 年份
    e_avg REAL,                        -- 环境维度平均值
    s_avg REAL,                        -- 社会维度平均值
    g_avg REAL,                        -- 治理维度平均值
    sample_size INTEGER,               -- 样本公司数
    data_source TEXT,                  -- 数据来源
    UNIQUE(industry, year)
);
```

### 3.3 ESG评分算法

```python
# ESG评分计算公式
ESG总分 = E_score(35%) + S_score(35%) + G_score(30%)

# 等级划分标准
if ESG总分 >= 80: 评级 = "AAA"
elif ESG总分 >= 60: 评级 = "AA"
elif ESG总分 >= 40: 评级 = "A"
elif ESG总分 >= 20: 评级 = "BBB"
else: 评级 = "BB"
```

### 3.4 后端文件结构

```
backend/core/analysis/
└── esg.py                          # ESG分析器

backend/data/collectors/
└── esg_collector.py                # ESG数据采集器

backend/api/endpoints/
└── esg.py                          # ESG API端点
```

### 3.5 前端文件结构

```
frontend/src/views/
└── ESGView.vue                    # ESG分析页面

frontend/src/components/
├── ESGRadarChart.vue             # ESG雷达图
├── ESGComparisonBar.vue          # ESG对比柱状图
├── ESGTrendLine.vue              # ESG趋势图
└── ESGRatingBadge.vue            # ESG等级徽章
```

### 3.6 AI Agent工具定义

```python
{
    "name": "analyze_esg",
    "description": "分析公司ESG（环境、社会、治理）表现，提供ESG评级和多维度评分",
    "parameters": {
        "type": "object",
        "properties": {
            "stock_code": {
                "type": "string",
                "description": "股票代码，如sh600054"
            },
            "year": {
                "type": "integer",
                "description": "分析年份（可选），默认最新年度"
            }
        },
        "required": ["stock_code"]
    }
}
```

### 3.7 API接口设计

```python
# ESG分析API
GET  /api/esg/analyze/{stock_code}      # 单公司ESG分析
POST /api/esg/compare                     # 多公司ESG对比
GET  /api/esg/trend/{stock_code}         # ESG趋势分析
GET  /api/esg/benchmark                    # 行业基准查询
```

### 3.8 数据采集方案

| 数据类型 | 数据源 | 采集方式 | 频率 |
|----------|--------|----------|------|
| 环保处罚 | 生态环境部官网 | Web爬虫 | 季度更新 |
| 社保数据 | 人社部API | API调用 | 月度更新 |
| 董监高 | 交易所公告 | PDF解析 | 实时更新 |
| 社会责任报告 | 公司官网 | PDF下载+解析 | 年度更新 |

---

## 四、情绪分析模块

### 4.1 模块概述
- **竞赛价值**：⭐⭐⭐⭐⭐ AI+NLP应用，技术亮点突出
- **功能描述**：采集并分析投资者情绪，提供舆情预警

### 4.2 数据表设计

```sql
CREATE TABLE sentiment_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL,
    source TEXT NOT NULL,              -- 数据来源(东方财富/雪球/微博)
    content TEXT NOT NULL,             -- 评论内容
    sentiment_score REAL,              -- 情绪得分(-1到+1)
    sentiment_label TEXT,              -- 情绪标签(正面/中性/负面)
    keywords TEXT,                     -- 关键词(JSON)
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (stock_code) REFERENCES companies(stock_code)
);
```

### 4.3 技术方案
- **NLP引擎**：百度文心一言API（免费额度5万tokens/天）
- **数据源**：东方财富股吧、雪球网讨论、新闻媒体

---

## 五、多模态报告生成模块

### 5.1 模块概述
- **竞赛价值**：⭐⭐⭐⭐⭐ 技术难度高，展示综合能力
- **功能描述**：自动生成包含文本、图表、语音、视频的多模态研究报告

### 5.2 技术栈
| 组件 | 技术方案 |
|------|----------|
| 文本生成 | GLM-4 LLM |
| 图表生成 | ECharts |
| 语音合成 | 百度TTS / 讯飞TTS |
| 视频合成 | FFmpeg |

---

## 六、其他扩展模块

### 6.1 产业链分析
- **竞赛价值**：⭐⭐⭐⭐
- **实现难度**：低
- **工作量**：2-3天

### 6.2 预测分析
- **竞赛价值**：⭐⭐⭐⭐
- **实现难度**：高
- **技术方案**：LSTM营收预测、随机森林风险预测

### 6.3 知识图谱
- **竞赛价值**：⭐⭐⭐⭐
- **实现难度**：高
- **技术方案**：Neo4j图数据库 + 文旅领域本体

---

## 七、开发时间表

### 第1周：ESG + 情绪分析
- Day 1-2: ESG数据表设计和建表
- Day 3-4: ESG分析器开发和评分算法
- Day 5-6: ESG可视化组件和API
- Day 7: 情绪分析基础

### 第2周：多模态报告
- Day 8-10: 报告生成引擎
- Day 11-12: 语音合成
- Day 13-14: 视频合成

### 第3周：其他功能
- Day 15-21: 根据优先级开发其他模块

---

## 八、第三方API清单

| 服务 | 用途 | 免费额度 | 成本 |
|------|------|----------|------|
| 智谱GLM-4 | LLM分析 | glm-4-flash免费 | 0元 |
| 百度文心一言 | NLP情绪分析 | 5万tokens/天 | 0元 |
| 百度TTS | 语音合成 | 2万字符/天 | 0元 |
| 讯飞TTS | 语音合成 | 500次/天 | 0元 |
| FFmpeg | 视频合成 | 开源免费 | 0元 |
| Neo4j | 知识图谱 | 社区版免费 | 0元 |

---

## 九、竞赛答辩要点

### 创新点陈述
1. **AI Agent创新**：自研LLM Agent框架，Function Calling实现
2. **ESG分析**：文旅行业ESG评估体系
3. **情绪分析**：舆情+NLP的智能预警
4. **多模态报告**：文本+图表+语音+视频

### 技术亮点
1. **全栈开发**：前后端分离架构
2. **大数据处理**：多源数据整合
3. **机器学习**：LSTM预测模型
4. **知识工程**：文旅领域知识图谱

---

## 十、注意事项

1. **数据来源权威性**：优先使用官方数据源
2. **代码规范性**：遵循现有项目代码规范
3. **测试覆盖**：每个模块需编写单元测试
4. **文档完善**：API文档需使用Swagger生成
5. **性能优化**：关键分析结果需缓存

---

**文档版本**：v1.0
**最后更新**：2026-02-14
**维护者**：项目开发团队
