# 软件体系结构智能助手

> 基于大模型 + 微服务 + 多 Agent + 知识图谱 的软件架构风格推荐系统

## 和之前版本相比有什么变化？

之前的版本是一个**单体 FastAPI 应用**——所有代码跑在一个进程里，Agent 通过 Python import 直接调用。现在已经完全重构为**微服务架构**：

| 对比项 | 旧版本 | 新版本 |
|--------|--------|--------|
| 架构 | 单体（1 个 FastAPI 进程） | **微服务**（6 个 Docker 容器） |
| Agent 协作 | Python import 直接调用 | **HTTP REST 服务间通信** |
| 知识库 | JSON 文件 | **Neo4j 知识图谱**（116 条关系） |
| 推理机制 | LLM + 简单 fallback | **规则引擎 + LLM 协同推理** |
| 前端 | 原生 HTML/JS | **Vue 3 + ECharts 可视化** |
| 可视化 | 无 | 对比矩阵热力图 + 雷达图 + 拓扑图 + 知识图谱浏览 |
| 部署 | `uvicorn` 手动启动 | **`docker-compose up` 一键启动** |
| API Key | 硬编码在 `config.py` | `.env` 环境变量注入 |

### 旧代码还在吗？

在。旧的 `backend/`、`agents/`、`frontend/`（旧版）、`visualization/` 都保留着，不影响新系统运行。新代码全部在 `services/` 目录下。

---

## 系统架构

```
                         http://localhost
                              │
                    ┌─────────┴─────────┐
                    │   Nginx 前端       │  ← Vue 3 + ECharts
                    │   (容器: :80)      │
                    └─────────┬─────────┘
                              │ /api/ 反向代理
                    ┌─────────┴─────────┐
                    │   API Gateway      │  ← 编排三个 Agent
                    │   (容器: :8000)    │
                    └──┬──────┬──────┬──┘
                       │      │      │
          ┌────────────┘      │      └────────────┐
          ▼                   ▼                    ▼
  ┌───────────────┐  ┌───────────────┐  ┌─────────────────┐
  │ Requirement   │  │ Match         │  │ Evaluation      │
  │ Service       │  │ Service       │  │ Service         │
  │ (容器: :8001) │  │ (容器: :8002) │  │ (容器: :8003)   │
  │               │  │               │  │                 │
  │ • LLM 语义    │  │ • Neo4j 查询  │  │ • 规则引擎(10条)│
  │ • 规则 fallback│  │ • 评分算法    │  │ • LLM 评估      │
  │ • Few-shot    │  │ • 知识进化    │  │ • 对比矩阵      │
  └───────────────┘  └───────┬───────┘  └─────────────────┘
                             │
                    ┌────────┴────────┐
                    │     Neo4j       │
                    │  (容器: :7474)  │
                    │  10种架构+116关系 │
                    └─────────────────┘
```

---

## 快速启动（需要 Docker）

### 1. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入你的 LLM API Key：
# LLM_API_KEY=sk-xxxxxxxx
```

### 2. 一键启动所有服务

```bash
docker-compose up -d --build
```

这会启动 6 个容器：

| 容器 | 端口 | 说明 |
|------|------|------|
| `sa-frontend-1` | **:80** | 前端页面（浏览器访问这个） |
| `sa-gateway-1` | :8000 | API 网关 + Agent 编排 |
| `sa-requirement-1` | :8001 | 需求分析 Agent |
| `sa-match-1` | :8002 | 架构匹配 Agent |
| `sa-evaluation-1` | :8003 | 评估决策 Agent |
| `sa-neo4j-1` | :7474 | Neo4j 知识图谱 |

### 3. 初始化知识图谱（首次运行）

```bash
pip install neo4j
python scripts/init_neo4j.py
```

### 4. 访问系统

- **前端页面**: http://localhost
- **API 文档**: http://localhost:8000/docs
- **Neo4j 管理**: http://localhost:7474 (账号 `neo4j`，密码 `sa_password_2026`)

### 5. 检查服务状态

```bash
curl http://localhost:8000/api/status
# 应返回 {"gateway":"ok","services":[...],"all_healthy":true}
```

---

## 目录结构

```
SA/
├── docker-compose.yml           # 微服务编排（6 个容器）
├── .env.example                 # 环境变量模板
├── .env                         # 环境变量（不入 git）
│
├── services/                    # ★ 新微服务代码
│   ├── gateway/                 # API 网关 — 编排 Agent 协作
│   │   └── app/
│   │       ├── main.py          # FastAPI 入口
│   │       ├── orchestrator.py  # Agent 编排逻辑
│   │       └── schemas.py       # 请求/响应模型
│   │
│   ├── requirement/             # 需求分析 Agent 服务
│   │   └── app/
│   │       ├── agent.py         # RequirementAgent
│   │       ├── llm_client.py    # LLM 调用（阿里云百炼）
│   │       └── rule_parser.py   # 规则解析（LLM fallback）
│   │
│   ├── match/                   # 架构匹配 Agent 服务
│   │   └── app/
│   │       ├── agent.py         # MatchAgent
│   │       ├── neo4j_client.py  # Neo4j 知识图谱客户端
│   │       └── scorer.py        # 匹配评分算法
│   │
│   ├── evaluation/              # 评估决策 Agent 服务
│   │   └── app/
│   │       ├── agent.py         # EvaluationAgent
│   │       ├── rule_engine.py   # 规则引擎（10 条规则）
│   │       ├── llm_evaluator.py # LLM 评估
│   │       └── comparison.py    # 对比矩阵生成
│   │
│   └── frontend/                # Nginx 前端容器配置
│       ├── Dockerfile
│       └── nginx.conf
│
├── frontend/                    # 前端源码（Vue 3 + ECharts）
│   ├── index.html
│   ├── app.js
│   └── style.css
│
├── knowledge_base/              # 知识库
│   ├── data.json                # 旧 JSON 数据（保留）
│   └── neo4j_init.cypher        # Neo4j 初始化脚本
│
├── scripts/
│   └── init_neo4j.py            # 知识图谱初始化工具
│
├── docs/                        # 阶段文档
│   ├── phase2-match-service.md
│   ├── phase3-requirement-service.md
│   ├── phase4-evaluation-service.md
│   ├── phase5-gateway-service.md
│   └── phase6-frontend.md
│
├── REFACTOR_PLAN.md             # 完整重构方案
│
│   # ── 旧代码（保留，不再使用） ──
├── backend/                     # 旧单体后端
├── agents/                      # 旧 Agent 代码
└── visualization/               # 旧可视化模块
```

---

## Agent 协作流程

当用户提交需求时，Gateway 按顺序编排三个 Agent：

```
用户: "开发即时通讯系统，万人在线，实时可靠"
  │
  ├─ Step 1 → Requirement Agent (LLM 语义分析)
  │   输出: {keywords:["即时通讯","高并发"], scale:"large", real_time:true, ...}
  │
  ├─ Step 2 → Match Agent (Neo4j 图查询 + 评分)
  │   输出: [{name:"事件驱动架构", score:50}, {name:"微服务架构", score:55}]
  │
  ├─ Step 3 → Evaluation Agent (规则引擎调整 + LLM 评估)
  │   规则引擎: 事件驱动 +15(高并发) +12(实时通讯) = 77
  │   输出: {best:"事件驱动架构", pros:[...], cons:[...], ...}
  │
  └─ 聚合返回前端（含对比矩阵、Pipeline 追踪）
```

---

## 核心技术

| 技术 | 用途 |
|------|------|
| FastAPI | 每个微服务的 Web 框架 |
| Neo4j 5 | 架构知识图谱（10 种架构、116 条关系） |
| 阿里云百炼 (qwen-plus) | LLM 语义分析和评估 |
| 规则引擎 | 10 条预定义规则，与 LLM 协同推理 |
| Vue 3 + ECharts | 前端可视化（4 种图表） |
| Docker Compose | 一键编排 6 个微服务 |
| Nginx | 前端托管 + API 反向代理 |

---

## 与作业要求对照

| 作业要求 | 状态 | 实现方式 |
|----------|------|----------|
| 微服务架构 | ✅ | 6 个 Docker 容器 |
| ≥3 类智能体 | ✅ | Requirement/Match/Evaluation Agent |
| 集成大语言模型 | ✅ | 阿里云百炼 qwen-plus |
| 需求理解模块 | ✅ | LLM 语义分析 + 规则 fallback |
| 知识库模块(知识图谱) | ✅ | Neo4j (≥10 种架构 + 场景 + 关系) |
| 推理决策模块(规则引擎+LLM) | ✅ | 10 条规则 + LLM 协同 |
| 可视化模块(对比矩阵+拓扑图) | ✅ | ECharts 4 种图表 |
| Web API 接口 | ✅ | 各服务独立 REST API |
| 知识进化 | ✅ | POST /api/knowledge/add |
| 架构决策溯源 | ✅ | rule_adjustments 记录推理链路 |

---

## 常用命令

```bash
# 启动所有服务
docker-compose up -d --build

# 查看容器状态
docker-compose ps

# 查看日志
docker-compose logs -f gateway
docker-compose logs -f requirement

# 停止所有服务
docker-compose down

# 重新初始化知识图谱
python scripts/init_neo4j.py

# 只重建某个服务
docker-compose up -d --build match
```
