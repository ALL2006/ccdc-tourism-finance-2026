# 文旅财报智能体 - 功能检查清单

> 检查日期: 2026-02-16
> 检查人员: __________
> 项目路径: `E:\工作区\中国大学生计算机设计大赛\数据主题赛\文旅财报智能体`

---

## 📋 检查说明

- ✅ **正常**: 功能完全正常
- ⚠️ **部分问题**: 功能基本可用但有瑕疵
- ❌ **有问题**: 功能无法正常使用
- 🔄 **待测试**: 尚未测试

---

## 一、后端API功能

### 1.1 分析API (`/api/analysis`)

#### 1.1.1 财务分析 - `POST /api/analysis/financial`

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/api/endpoints/analysis.py` | 🔄 | |
| 功能正确性 | 能正确返回财务分析结果 | 🔄 | |
| 输入验证 | 股票代码格式验证 | 🔄 | |
| 输出完整性 | 包含健康度、ROE、毛利率等 | 🔄 | |
| 错误处理 | 股票代码不存在时的处理 | 🔄 | |
| **检查命令** | `curl -X POST http://localhost:8000/api/analysis/financial -H "Content-Type: application/json" -d '{"stock_code": "sh600054"}'` | | |

**预期输出**:
```json
{
  "success": true,
  "data": {
    "health_score": 78.5,
    "grade": "良好",
    "profitability": {...},
    "growth": {...},
    "solvency": {...}
  }
}
```

---

#### 1.1.2 风险评估 - `POST /api/analysis/risk`

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/api/endpoints/analysis.py` | 🔄 | |
| 功能正确性 | 能正确识别风险类型 | 🔄 | |
| 风险等级 | 高/中/低等级判定正确 | 🔄 | |
| 风险详情 | 包含具体风险描述 | 🔄 | |
| **检查命令** | `curl -X POST http://localhost:8000/api/analysis/risk -H "Content-Type: application/json" -d '{"stock_code": "sh600054"}'` | | |

---

#### 1.1.3 文旅特色分析 - `POST /api/analysis/tourism`

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/api/endpoints/analysis.py` | 🔄 | |
| 疫情恢复度 | 2024 vs 2019 营收对比 | 🔄 | |
| 营收波动 | 波动系数计算正确 | 🔄 | |
| 增长趋势 | CAGR计算正确 | 🔄 | |
| **检查命令** | `curl -X POST http://localhost:8000/api/analysis/tourism -H "Content-Type: application/json" -d '{"stock_code": "sh600054"}'` | | |

---

#### 1.1.4 全面分析 - `POST /api/analysis/full`

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/api/endpoints/analysis.py` | 🔄 | |
| 综合性 | 包含财务+风险+文旅 | 🔄 | |
| 数据完整性 | 所有分析维度都有数据 | 🔄 | |
| **检查命令** | `curl -X POST http://localhost:8000/api/analysis/full -H "Content-Type: application/json" -d '{"stock_code": "sh600054"}'` | | |

---

#### 1.1.5 多公司对比 - `POST /api/analysis/compare`

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/api/endpoints/analysis.py` | 🔄 | |
| 多公司支持 | 支持多个股票代码 | 🔄 | |
| 对比维度 | 健康度、风险、恢复率 | 🔄 | |
| 排序功能 | 按健康度排序 | 🔄 | |
| **检查命令** | `curl -X POST http://localhost:8000/api/analysis/compare -H "Content-Type: application/json" -d '{"stock_codes": ["sh600054", "sz000888"]}'` | | |

---

### 1.2 智能问数API (`/api/chat`)

#### 1.2.1 智能对话 - `POST /api/chat`

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/api/endpoints/chat.py` | 🔄 | |
| 意图识别 | 正确识别用户意图 | 🔄 | |
| 工具调用 | 正确调用分析工具 | 🔄 | |
| 多轮对话 | session_id正确管理 | 🔄 | |
| 自然语言回复 | 回复清晰易懂 | 🔄 | |
| **测试问题** | | | |
| - 单公司查询 | "黄山旅游的财务状况怎么样" | 🔄 | |
| - 多公司对比 | "对比黄山和峨眉山" | 🔄 | |
| - 风险查询 | "黄山旅游有什么风险" | 🔄 | |
| - 列表查询 | "有哪些公司" | 🔄 | |
| **检查命令** | `curl -X POST http://localhost:8000/api/chat -H "Content-Type: application/json" -d '{"message": "黄山旅游的财务状况怎么样"}'` | | |

---

### 1.3 报告生成API (`/api/report`)

#### 1.3.1 生成分析报告 - `POST /api/report/generate`

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/api/endpoints/report.py` | 🔄 | |
| 报告完整性 | 包含所有分析维度 | 🔄 | |
| 文本质量 | 报告内容通顺专业 | 🔄 | |
| **检查命令** | `curl -X POST http://localhost:8000/api/report/generate -H "Content-Type: application/json" -d '{"stock_code": "sh600054"}'` | | |

---

### 1.4 ESG分析API (`/api/esg`)

#### 1.4.1 ESG分析 - `POST /api/esg/analyze`

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/api/endpoints/esg.py` | 🔄 | |
| E维评分 | 环境维度评分正确 | 🔄 | |
| S维评分 | 社会维度评分正确 | 🔄 | |
| G维评分 | 治理维度评分正确 | 🔄 | |
| 总分计算 | 加权计算正确(35/35/30) | 🔄 | |
| 等级划分 | AAA/AA/A/BBB/BB等级正确 | 🔄 | |
| **检查命令** | `curl -X POST http://localhost:8000/api/esg/analyze -H "Content-Type: application/json" -d '{"stock_code": "sh600054", "year": 2024}'` | | |

---

#### 1.4.2 ESG对比 - `POST /api/esg/compare`

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/api/endpoints/esg.py` | 🔄 | |
| 多公司对比 | 支持多公司ESG对比 | 🔄 | |
| **检查命令** | `curl -X POST http://localhost:8000/api/esg/compare -H "Content-Type: application/json" -d '{"stock_codes": ["sh600054", "sz000888"], "year": 2024}'` | | |

---

#### 1.4.3 ESG趋势 - `POST /api/esg/trend`

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/api/endpoints/esg.py` | 🔄 | |
| 时间趋势 | 显示多年ESG变化 | 🔄 | |
| **检查命令** | `curl -X POST http://localhost:8000/api/esg/trend -H "Content-Type: application/json" -d '{"stock_code": "sh600054"}'` | | |

---

#### 1.4.4 行业基准 - `GET /api/esg/benchmark`

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/api/endpoints/esg.py` | 🔄 | |
| 基准数据 | 返回ESG行业基准 | 🔄 | |
| **检查命令** | `curl http://localhost:8000/api/esg/benchmark` | | |

---

## 二、前端页面功能

### 2.1 首页 (`HomeView.vue`)

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `frontend/src/views/HomeView.vue` | 🔄 | |
| 公司列表显示 | 8家公司卡片正确显示 | 🔄 | |
| 健康度加载 | 自动加载并显示健康度 | 🔄 | |
| 页面样式 | 布局美观无错误 | 🔄 | |
| 响应式 | 移动端适配正常 | 🔄 | |
| 跳转链接 | 点击卡片跳转正确 | 🔄 | |

---

### 2.2 分析页面 (`AnalysisView.vue`)

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `frontend/src/views/AnalysisView.vue` | 🔄 | |
| 公司选择器 | 下拉选择功能正常 | 🔄 | |
| 健康度仪表盘 | 仪表盘显示正确 | 🔄 | |
| 雷达图 | 多维分析雷达图显示 | 🔄 | |
| 盈利能力指标 | ROE、ROA、毛利率显示 | 🔄 | |
| 成长性指标 | 营收增长、利润增长显示 | 🔄 | |
| 偿债能力指标 | 资产负债率、流动比率显示 | 🔄 | |
| 风险评估模块 | 风险等级和详情显示 | 🔄 | |
| 文旅特色模块 | 疫情恢复率显示 | 🔄 | |
| 综合评价文本 | 文本总结显示 | 🔄 | |
| 评分基准说明 | 基准值和数据来源显示 | 🔄 | |

---

### 2.3 智能问数页面 (`ChatView.vue`)

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `frontend/src/views/ChatView.vue` | 🔄 | |
| 聊天界面 | 消息气泡显示正确 | 🔄 | |
| 发送功能 | 消息发送成功 | 🔄 | |
| 快捷问题 | 5个预设问题可点击 | 🔄 | |
| 多轮对话 | 对话历史保持 | 🔄 | |
| 时间戳 | 消息时间显示 | 🔄 | |
| 加载状态 | 等待回复时显示加载 | 🔄 | |
| 错误处理 | 错误提示友好 | 🔄 | |

---

### 2.4 ESG相关页面

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| ESGView.vue | ESG分析页面 | 🔄 | |
| ESGCompareView.vue | ESG对比页面 | 🔄 | |
| ReportView.vue | 报告生成页面 | 🔄 | |

---

## 三、Agent工具功能

### 3.1 Agent核心工具

| 工具名 | 功能说明 | 文件位置 | 状态 | 备注 |
|--------|---------|----------|------|------|
| `get_company_info` | 获取公司基本信息 | `backend/core/agent/tools.py` | 🔄 | |
| `analyze_financial` | 财务健康度分析 | `backend/core/agent/tools.py` | 🔄 | |
| `detect_risk` | 风险检测与评估 | `backend/core/agent/tools.py` | 🔄 | |
| `analyze_tourism` | 文旅特色分析 | `backend/core/agent/tools.py` | 🔄 | |
| `analyze_full` | 全面综合分析 | `backend/core/agent/tools.py` | 🔄 | |
| `compare_companies` | 多公司对比 | `backend/core/agent/tools.py` | 🔄 | |
| `get_all_companies` | 获取公司列表 | `backend/core/agent/tools.py` | 🔄 | |
| `analyze_esg` | ESG分析 | `backend/core/agent/tools.py` | 🔄 | |
| `smart_query` | 智能SQL查询 | `backend/core/agent/sql_agent_tool.py` | 🔄 | |

---

## 四、分析器功能

### 4.1 财务分析器 (`FinancialAnalyzer`)

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/core/analysis/financial.py` | 🔄 | |
| 盈利能力评分 | ROE评分算法正确(25分) | 🔄 | |
| 成长性评分 | 营收增长率评分正确(25分) | 🔄 | |
| 偿债能力评分 | 资产负债率评分正确(25分) | 🔄 | |
| 毛利率评分 | 与基准对比评分正确(25分) | 🔄 | |
| 健康度总分 | 0-100分计算正确 | 🔄 | |
| 等级划分 | 优秀/良好/中等/一般/较差/很差 | 🔄 | |
| **测试用例** | | | |
| - ROE >= 15% | 应得满分 | 🔄 | |
| - ROE 10%-15% | 应得12分 | 🔄 | |
| - 营收增长 >20% | 应得满分 | 🔄 | |
| - 资产负债率 <40% | 应得满分 | 🔄 | |

---

### 4.2 风险分析器 (`RiskAnalyzer`)

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/core/analysis/risk.py` | 🔄 | |
| 现金流风险 | 经营现金流<0检测正确 | 🔄 | |
| 债务风险 | 资产负债率>70%检测正确 | 🔄 | |
| 盈利风险 | 连续亏损检测正确 | 🔄 | |
| 流动性风险 | 流动比率<1.0检测正确 | 🔄 | |
| 文旅风险 | 疫情恢复率<80%检测正确 | 🔄 | |
| 风险等级判定 | 高/中/低等级正确 | 🔄 | |

---

### 4.3 文旅特色分析器 (`TourismAnalyzer`)

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/core/analysis/tourism.py` | 🔄 | |
| 疫情恢复度 | 2024/2019营收比计算正确 | 🔄 | |
| 营收波动 | 波动系数计算正确 | 🔄 | |
| 增长趋势 | CAGR计算正确 | 🔄 | |
| 文旅评分 | 恢复度(40)+稳定性(30)+趋势(30) | 🔄 | |

---

### 4.4 ESG分析器 (`ESGAnalyzer`)

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/core/analysis/esg_config/analyzer.py` | 🔄 | |
| E维评分 | 环境35%权重正确 | 🔄 | |
| S维评分 | 社会35%权重正确 | 🔄 | |
| G维评分 | 治理30%权重正确 | 🔄 | |
| E级划分 | AAA(80+), AA(60-79), A(40-59) | 🔄 | |
| 数据获取 | 真实数据/模拟数据切换 | 🔄 | |

---

## 五、数据功能

### 5.1 数据仓库 (`FinanceRepository`)

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 文件位置 | `backend/data/repository/finance_repo.py` | 🔄 | |
| 公司信息查询 | `get_company_info()` 正常 | 🔄 | |
| 财务数据查询 | `get_financial_data()` 正常 | 🔄 | |
| 数据批量保存 | `batch_save_xxx()` 正常 | 🔄 | |
| 多公司查询 | `get_multiple_companies_data()` 正常 | 🔄 | |

---

### 5.2 数据库检查

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| 数据库文件 | `backend/data/finance.db` 存在 | 🔄 | |
| companies表 | 8家公司数据完整 | 🔄 | |
| financial_data表 | 财务数据完整 | 🔄 | |
| stock_prices表 | 股价行情数据完整 | 🔄 | |
| esg_data表 | ESG数据完整 | 🔄 | |
| **检查命令** | `sqlite3 backend/data/finance.db "SELECT COUNT(*) FROM companies;"` | | |

---

### 5.3 数据获取脚本

| 脚本 | 功能 | 状态 | 备注 |
|------|------|------|------|
| `fetch_data.py` | 基础财务数据获取 | 🔄 | |
| `fetch_extended_data.py` | 扩展数据获取 | 🔄 | |
| `fetch_esg_data.py` | ESG数据获取 | 🔄 | |
| `init_db.py` | 数据库初始化 | 🔄 | |
| `check_data_quality.py` | 数据质量检查 | 🔄 | |
| `export_data.py` | 数据导出 | 🔄 | |

---

## 六、集成测试

### 6.1 端到端测试场景

| 场景 | 测试步骤 | 预期结果 | 状态 | 备注 |
|------|---------|---------|------|------|
| **场景1**: 首页浏览 | 1. 打开首页<br>2. 查看公司列表<br>3. 点击公司卡片 | 显示8家公司，跳转到分析页 | 🔄 | |
| **场景2**: 财务分析 | 1. 进入分析页<br>2. 选择公司<br>3. 查看健康度 | 显示完整财务分析 | 🔄 | |
| **场景3**: 智能问数 | 1. 进入问数页<br>2. 输入问题<br>3. 查看回复 | 返回准确分析结果 | 🔄 | |
| **场景4**: 多公司对比 | 1. 通过API调用对比接口<br>2. 传入多个股票代码 | 返回对比结果 | 🔄 | |
| **场景5**: ESG分析 | 1. 调用ESG分析接口<br>2. 查看ESG评分 | 返回ESG评分和等级 | 🔄 | |

---

## 七、性能和稳定性

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| API响应时间 | 单次请求<2秒 | 🔄 | |
| 并发处理 | 支持多用户同时访问 | 🔄 | |
| 错误恢复 | 异常后能正常恢复 | 🔄 | |
| 内存使用 | 内存占用合理 | 🔄 | |
| 数据库连接 | 连接池管理正常 | 🔄 | |

---

## 八、文档和配置

| 检查项 | 说明 | 状态 | 备注 |
|--------|------|------|------|
| README.md | 项目说明完整 | 🔄 | |
| 技术架构文档 | TECH_ARCHITECTURE.md | 🔄 | |
| API文档 | 接口说明完整 | 🔄 | |
| 环境配置 | .env配置正确 | 🔄 | |
| 依赖安装 | requirements.txt完整 | 🔄 | |

---

## 九、已知问题记录

| ID | 问题描述 | 严重程度 | 状态 | 解决方案 |
|----|---------|---------|------|----------|
| | | | | |

---

## 十、检查总结

| 类别 | 检查项总数 | 通过 | 失败 | 待测试 | 通过率 |
|------|-----------|------|------|--------|--------|
| 后端API | 9 | 0 | 0 | 9 | - |
| 前端页面 | 7 | 0 | 0 | 7 | - |
| Agent工具 | 9 | 0 | 0 | 9 | - |
| 分析器 | 4 | 0 | 0 | 4 | - |
| 数据功能 | 6 | 0 | 0 | 6 | - |
| **合计** | **35** | **0** | **0** | **35** | **-** |

---

## 十一、快速测试命令

### 启动服务
```bash
# 后端
cd backend
python -m uvicorn api.main:app --reload

# 前端
cd frontend
npm run dev
```

### API测试
```bash
# 财务分析
curl -X POST http://localhost:8000/api/analysis/financial \
  -H "Content-Type: application/json" \
  -d '{"stock_code": "sh600054"}'

# 智能对话
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "黄山旅游的财务状况怎么样"}'

# ESG分析
curl -X POST http://localhost:8000/api/esg/analyze \
  -H "Content-Type: application/json" \
  -d '{"stock_code": "sh600054", "year": 2024}'
```

### 数据库检查
```bash
sqlite3 backend/data/finance.db
> .tables
> SELECT COUNT(*) FROM companies;
> SELECT * FROM companies LIMIT 3;
```

---

*检查清单版本: v1.0*
*最后更新: 2026-02-16*
