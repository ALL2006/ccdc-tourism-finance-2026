# 文旅财报智能体 - 前端

Vue 3 + TypeScript + Vite 前端应用，提供文旅企业财务数据可视化分析界面。

## 技术栈

| 技术 | 版本 | 说明 |
|------|------|------|
| Vue | 3.5.24 | 渐进式框架 |
| Vite | 7.3.1 | 构建工具 |
| TypeScript | 5.9.3 | 类型安全 |
| Element Plus | 2.13.2 | UI 组件库 |
| ECharts | 6.0.0 | 图表库 |
| Pinia | 3.0.4 | 状态管理 |
| Vue Router | 5.0.2 | 路由管理 |
| Axios | 1.13.4 | HTTP 客户端 |

## 开发

```bash
# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 构建生产版本
npm run build

# 预览构建产物
npm run preview
```

## 项目结构

```
src/
├── api/           # API 封装
│   ├── index.ts       # Axios 实例配置
│   ├── types.ts       # TypeScript 类型定义
│   ├── analysis.ts   # 分析相关 API
│   ├── chat.ts       # 聊天 API
│   └── report.ts     # 报告 API
├── assets/        # 静态资源
│   └── styles/      # 全局样式
├── components/    # 公共组件
│   ├── CompanyCard.vue      # 公司卡片
│   ├── HealthGauge.vue      # 健康度仪表盘
│   ├── RiskBadge.vue        # 风险等级标识
│   ├── MetricCard.vue       # 指标卡片
│   ├── LoadingSpinner.vue   # 加载动画
│   └── EChartComponent.vue  # ECharts 组件
├── router/        # 路由配置
│   └── index.ts
├── stores/        # Pinia 状态管理
│   ├── company.ts     # 公司状态
│   └── analysis.ts    # 分析数据状态
├── utils/         # 工具函数
│   ├── format.ts      # 格式化函数
│   └── chart.ts       # ECharts 配置
├── views/         # 页面组件
│   ├── HomeView.vue        # 首页（公司列表）
│   ├── AnalysisView.vue    # 运营评估页
│   ├── ChatView.vue        # 智能问数页
│   └── ReportView.vue      # 报告生成页
├── App.vue        # 根组件
└── main.ts        # 应用入口
```

## API 对接

前端通过 Vite 代理与后端 API 通信：

- **基础 URL**：`/api`
- **后端地址**：`http://localhost:8000`

### 主要 API 端点

| 端点 | 方法 | 功能 |
|------|------|------|
| `/api/analysis/full` | POST | 全面分析 |
| `/api/analysis/compare` | POST | 公司对比 |
| `/api/chat` | POST | 智能问答 |
| `/api/report/generate` | POST | 报告生成 |

## 功能特性

### 页面导航

- **首页**：展示 8 家文旅公司列表，支持点击查看详情
- **运营评估**：展示公司财务分析结果，包括健康度仪表盘、多维雷达图、风险列表
- **智能问数**：ChatGPT 风格的对话界面，支持自然语言查询
- **报告生成**：选择公司生成分析报告，支持预览和导出

### 数据可视化

- **健康度仪表盘**：0-100 分健康度评分，四级颜色等级
- **多维雷达图**：盈利能力、成长性、偿债能力、文旅特色、风险控制
- **历史趋势图**：营收、净利润多年份趋势展示
- **风险分布图**：财务风险、经营风险、文旅特色风险分布

## 环境变量

开发环境配置文件：`.env`

```bash
VITE_API_BASE_URL=/api
```
