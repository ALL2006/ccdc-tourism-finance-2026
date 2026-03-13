# 文旅财报智能体 - 项目上下文

请阅读以下信息后，根据 `优化建议.md` 文档继续进行优化工作。

---

## 项目基本信息

| 项目 | 值 |
|------|-----|
| 项目名称 | 文旅财报智能体 |
| 本地代码路径 | `E:\ccdc-tourism-finance-2026` |
| Git仓库 | https://gitee.com/haobinjun/ccdc-tourism-finance-2026 |
| 当前分支 | master |
| 服务器IP | 42.193.116.137 |
| 域名 | https://www.masyun.site |
| 线上访问 | https://www.masyun.site/tourism/ |

---

## 服务器连接方式

使用 Python paramiko 脚本连接：

**脚本路径**: `E:\工作区\masyun-homepage\scripts\ssh_exec.py`

**使用方法**:
```bash
cd "E:\工作区\masyun-homepage\scripts"
python ssh_exec.py "你的命令"
```

**SSH信息**:
- Host: 42.193.116.137
- User: ubuntu
- Password: 22524368041HHbbjj!!

---

## 项目结构

```
E:\ccdc-tourism-finance-2026\
├── 文旅财报智能体\
│   ├── backend\           # 后端 (FastAPI + SQLite)
│   │   ├── api\           # API端点
│   │   ├── core\          # 核心业务逻辑
│   │   └── data\          # 数据层
│   ├── frontend\          # 前端 (Vue3 + Vite + TypeScript)
│   │   └── src\
│   │       ├── views\     # 页面组件
│   │       ├── api\       # API封装
│   │       └── stores\    # 状态管理
│   ├── data\              # 数据文件
│   ├── deploy\            # 部署脚本
│   ├── README.md          # 项目说明
│   └── 优化建议.md        # ⭐ 优化任务清单
└── 数据\
```

---

## 开发部署流程

```
1. 本地修改代码
2. git add . && git commit -m "描述"
3. git push origin master
4. 服务器: cd /var/www/tourism-finance/文旅财报智能体 && git pull
5. 前端构建: cd frontend && npm run build (或 npx vite build 跳过类型检查)
6. 后端重启: sudo supervisorctl restart tourism-finance-api
```

**服务器项目路径**: `/var/www/tourism-finance/文旅财报智能体/`

---

## 优化任务清单

请查看 `E:\ccdc-tourism-finance-2026\文旅财报智能体\优化建议.md`

### 当前进度

| 序号 | 优化项 | 状态 |
|------|--------|------|
| 1 | 数据资产的数据数 | ✅ 已修复 |
| 2 | MD格式渲染问题 | ✅ 已修复 |
| 3 | 诊断报告导出 | ✅ 已修复 |
| 4 | 角色区分 | ⏳ 待处理 |
| 5 | 权限控制 | ⏳ 待处理 |
| 6 | 侧边栏 | ✅ 已修复 |
| 7 | 公司对比 | ⏳ 待处理 |
| 8 | 实时新闻 | ⏳ 待处理 |
| 9 | 导航栏字体 | ⏳ 待处理 |
| 10 | 高亮显示 | ⏳ 待处理 |
| 11 | 首入界面 | ⏳ 待处理 |
| 12 | 地理图 | ⏳ 待处理 |
| 13 | 颜色区分 | ⏳ 待处理 |

---

## 技术栈

**前端**:
- Vue 3 + Vite + TypeScript
- Element Plus 2.13
- ECharts 6.0
- Pinia 3.0

**后端**:
- FastAPI 0.104.1
- SQLite
- 智谱 GLM-4 (LLM)

**服务器**:
- Nginx (反向代理)
- Supervisor (后端进程管理)
- Ubuntu

---

## 开始工作

1. 首先阅读 `E:\ccdc-tourism-finance-2026\文旅财报智能体\优化建议.md` 了解待处理任务
2. 选择一个任务开始处理
3. 完成后更新优化建议文档的状态
4. 按上述部署流程推送到服务器

如有疑问，请先查看项目 README.md 或相关代码了解具体实现。
