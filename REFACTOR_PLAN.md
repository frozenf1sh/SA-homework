# 微服务重构方案

## 一、现状分析

### 1.1 当前架构（单体）

```
SA/
├── backend/main.py          ← 所有 API 路由集中于此
├── backend/llm_service.py   ← LLM 调用（全局单例）
├── agents/                  ← 3 个 Agent 类，直接 import 互相引用
├── knowledge_base/data.json ← JSON 文件充当知识库
├── frontend/                ← 原生 HTML/JS/CSS
├── visualization/plot.py    ← 几乎是空壳
└── config.py               ← 硬编码 API Key
```

**核心问题**：

| 问题 | 说明 |
|------|------|
| 单体部署 | 所有功能跑在一个 FastAPI 进程，不满足"微服务架构"要求 |
| Agent 无独立性 | 3 个 Agent 通过 Python import 直接耦合，而非通过服务间通信 |
| 无知识图谱 | JSON 文件不满足"可扩展的架构知识图谱"要求 |
| 无规则引擎 | 没有独立的规则引擎与 LLM 协同推理 |
| 可视化薄弱 | 仅输出 Chart.js 配置 JSON，无架构拓扑图 |
| 无测试数据集 | 缺少 ≥20 个典型场景案例 |
| API Key 泄露 | 硬编码在 config.py 中 |

### 1.2 环境确认

| 工具 | 版本/状态 |
|------|-----------|
| Docker | 29.4.3 (Colima) ✅ |
| docker-compose | 已安装 ✅ |
| Python | 3.12.13 (pyenv) ✅ |
| Colima | 运行中 (aarch64, macOS VF) ✅ |

---

## 二、目标架构设计

### 2.1 微服务划分

将系统拆分为 **5 个独立微服务 + 2 个基础设施组件**：

```
                    ┌─────────────────────────────────────────────┐
                    │              Nginx (前端 + 反向代理)         │
                    │         http://localhost                     │
                    └────────────┬────────────────────────────────┘
                                 │
                    ┌────────────┴────────────────────────────────┐
                    │           API Gateway Service                │
                    │         http://gateway:8000                  │
                    │  · 请求路由 · 聚合编排 · 健康检查              │
                    └──┬──────────┬──────────┬───────────────────┘
                       │          │          │
          ┌────────────┘    ┌─────┘    ┌─────┘
          ▼                 ▼          ▼
  ┌───────────────┐ ┌──────────────┐ ┌────────────────┐
  │  Requirement  │ │   Match      │ │  Evaluation    │
  │  Service      │ │   Service    │ │  Service       │
  │  :8001        │ │   :8002      │ │  :8003         │
  │               │ │              │ │                │
  │ · 需求解析    │ │ · 架构匹配   │ │ · 评估生成     │
  │ · LLM 语义    │ │ · 知识图谱   │ │ · LLM 评估     │
  │ · 特征提取    │ │   查询       │ │ · 规则引擎     │
  │ · 规则 fallback│ │ · 评分算法   │ │ · 对比矩阵     │
  └───────────────┘ └──────┬───────┘ └────────────────┘
                           │
                    ┌──────┴───────┐
                    │   Neo4j      │
                    │  知识图谱     │
                    │   :7474      │
                    └──────────────┘
```

### 2.2 服务职责矩阵

| 服务 | 端口 | 职责 | 对应作业要求 |
|------|------|------|-------------|
| **gateway** | 8000 | 请求路由、编排 Agent 协作流程、聚合结果 | 微服务架构入口 |
| **requirement-service** | 8001 | 需求文本分析、LLM 语义理解、特征提取 | 需求理解模块 + 需求解析 Agent |
| **match-service** | 8002 | 知识图谱查询、架构匹配算法、评分 | 知识库模块 + 架构匹配 Agent |
| **evaluation-service** | 8003 | 规则引擎 + LLM 协同推理、评估报告 | 推理决策模块 + 评估 Agent |
| **frontend** (Nginx) | 80 | 静态文件服务 + 反向代理 | 可视化模块 |
| **Neo4j** | 7474/7687 | 架构知识图谱存储 | 知识图谱存储 |

### 2.3 技术选型

| 层面 | 技术 | 理由 |
|------|------|------|
| 微服务框架 | FastAPI (每个服务独立) | 轻量、异步、自带 OpenAPI 文档 |
| 服务间通信 | HTTP REST (同步) | 简单可靠，适合课程项目规模 |
| 知识图谱 | Neo4j | 作业建议，图数据库适合架构关系存储 |
| LLM 集成 | OpenAI SDK (兼容阿里云百炼) | 保持现有方案，增加 LangChain 封装 |
| 规则引擎 | 自定义 Python 规则引擎 | 轻量实现，与 LLM 协同推理 |
| 前端 | Vue 3 + ECharts | 现代框架，支持架构拓扑图渲染 |
| 容器化 | Docker + docker-compose | 一键启动所有微服务 |
| API 网关 | FastAPI 实现的轻量网关 | 不引入额外中间件，保持简单 |

### 2.4 Agent 协作机制

```
用户请求 → Gateway
              │
              ├─1→ POST /api/parse  → Requirement Service
              │      返回: { keywords, scale, complexity, real_time, ... }
              │
              ├─2→ POST /api/match  → Match Service (携带步骤1结果)
              │      查询 Neo4j 知识图谱
              │      返回: [ { name, score, ... }, ... ]
              │
              ├─3→ POST /api/evaluate → Evaluation Service (携带步骤1+2结果)
              │      规则引擎校验 + LLM 生成评估
              │      返回: { best, pros, cons, comparison_matrix, ... }
              │
              └─4→ 聚合结果返回前端
```

**关键设计**：Gateway 充当 **编排者（Orchestrator）**，按顺序调用三个 Agent 服务，实现"智能体协作"。

---

## 三、重构后目录结构

```
SA/
├── docker-compose.yml              # 一键编排所有服务
├── .env                            # 环境变量（API Key 等）
├── .env.example                    # 环境变量模板
├── .gitignore
│
├── services/
│   ├── gateway/                    # API 网关服务
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py            # FastAPI 入口
│   │   │   ├── orchestrator.py    # Agent 编排逻辑
│   │   │   ├── schemas.py         # 请求/响应模型
│   │   │   └── config.py          # 服务配置
│   │   └── tests/
│   │
│   ├── requirement/                # 需求分析服务
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   ├── agent.py           # RequirementAgent
│   │   │   ├── llm_client.py      # LLM 调用封装
│   │   │   ├── rule_parser.py     # 规则解析（fallback）
│   │   │   ├── schemas.py
│   │   │   └── config.py
│   │   └── tests/
│   │
│   ├── match/                      # 架构匹配服务
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   ├── agent.py           # MatchAgent
│   │   │   ├── neo4j_client.py    # Neo4j 知识图谱客户端
│   │   │   ├── scorer.py          # 匹配评分算法
│   │   │   ├── schemas.py
│   │   │   └── config.py
│   │   └── tests/
│   │       └── test_scenarios.json # ≥20 个测试场景
│   │
│   ├── evaluation/                 # 评估决策服务
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py
│   │   │   ├── agent.py           # EvaluationAgent
│   │   │   ├── rule_engine.py     # 规则引擎
│   │   │   ├── llm_evaluator.py   # LLM 评估
│   │   │   ├── comparison.py      # 对比矩阵生成
│   │   │   ├── schemas.py
│   │   │   └── config.py
│   │   └── tests/
│   │
│   └── frontend/                   # 前端服务
│       ├── Dockerfile
│       ├── nginx.conf
│       ├── package.json
│       └── src/                    # Vue 3 项目
│           ├── App.vue
│           ├── main.js
│           ├── views/
│           │   ├── Home.vue
│           │   ├── Analysis.vue
│           │   └── KnowledgeBase.vue
│           └── components/
│               ├── RequirementInput.vue
│               ├── ArchitectureCard.vue
│               ├── ComparisonMatrix.vue
│               └── TopologyGraph.vue  # 架构拓扑图（ECharts）
│
├── knowledge_base/
│   ├── seed_data.json              # 初始知识库数据
│   ├── neo4j_init.cypher           # Neo4j 初始化脚本
│   └── test_scenarios.json         # 20+ 测试场景数据集
│
├── docs/                           # 交付文档
│   ├── 需求规格说明书.md
│   ├── 架构设计文档.md
│   └── 系统测试报告.md
│
├── scripts/
│   ├── init_neo4j.py               # 知识图谱初始化脚本
│   └── run_tests.sh                # 测试运行脚本
│
└── legacy/                         # 旧代码备份（重构后可删除）
    ├── backend/
    ├── agents/
    ├── frontend/
    └── visualization/
```

---

## 四、docker-compose 编排设计

```yaml
version: "3.8"

services:
  # ========== 基础设施 ==========
  neo4j:
    image: neo4j:5-community
    ports:
      - "7474:7474"   # Web 管理界面
      - "7687:7687"   # Bolt 协议
    environment:
      - NEO4J_AUTH=neo4j/sa_password_2026
      - NEO4J_PLUGINS=["apoc"]
    volumes:
      - neo4j_data:/data
    healthcheck:
      test: ["CMD-SHELL", "cypher-shell -u neo4j -p sa_password_2026 'RETURN 1'"]
      interval: 10s
      timeout: 5s
      retries: 5

  # ========== 微服务 ==========
  gateway:
    build: ./services/gateway
    ports:
      - "8000:8000"
    environment:
      - REQUIREMENT_SERVICE_URL=http://requirement:8001
      - MATCH_SERVICE_URL=http://match:8002
      - EVALUATION_SERVICE_URL=http://evaluation:8003
    depends_on:
      requirement:
        condition: service_healthy
      match:
        condition: service_healthy
      evaluation:
        condition: service_healthy

  requirement:
    build: ./services/requirement
    ports:
      - "8001:8001"
    env_file: .env
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8001/health"]
      interval: 10s
      timeout: 3s
      retries: 3

  match:
    build: ./services/match
    ports:
      - "8002:8002"
    env_file: .env
    depends_on:
      neo4j:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8002/health"]
      interval: 10s
      timeout: 3s
      retries: 3

  evaluation:
    build: ./services/evaluation
    ports:
      - "8003:8003"
    env_file: .env
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8003/health"]
      interval: 10s
      timeout: 3s
      retries: 3

  frontend:
    build: ./services/frontend
    ports:
      - "80:80"
    depends_on:
      - gateway

volumes:
  neo4j_data:
```

---

## 五、每个服务的 API 设计

### 5.1 Gateway Service (`:8000`)

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/analyze` | 编排完整分析流程（需求→匹配→评估） |
| GET  | `/api/status` | 聚合所有服务健康状态 |
| GET  | `/api/architectures` | 代理到 match-service |
| GET  | `/health` | 网关自身健康检查 |

### 5.2 Requirement Service (`:8001`)

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/parse` | 解析需求文本，返回结构化特征 |
| GET  | `/health` | 健康检查 |

### 5.3 Match Service (`:8002`)

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/match` | 根据需求特征匹配架构 |
| GET  | `/api/architectures` | 获取所有架构列表 |
| GET  | `/api/knowledge-graph` | 获取知识图谱数据 |
| POST | `/api/knowledge/add` | 向知识库添加新架构（知识进化） |
| GET  | `/health` | 健康检查 |

### 5.4 Evaluation Service (`:8003`)

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/evaluate` | 生成评估报告（规则引擎 + LLM） |
| POST | `/api/compare` | 生成架构对比矩阵 |
| GET  | `/health` | 健康检查 |

---

## 六、Neo4j 知识图谱设计

### 6.1 节点类型

```cypher
(:Architecture {
    id: "arch_003",
    name: "微服务架构",
    description: "...",
    scale: "large",
    complexity: "high",
    real_time: false
})

(:Characteristic {name: "高可用"})
(:Keyword {name: "分布式"})
(:Scenario {name: "电商平台", description: "..."})
(:Metric {name: "可扩展性", description: "..."})
```

### 6.2 关系类型

```cypher
(arch)-[:HAS_CHARACTERISTIC]->(char)
(arch)-[:TAGGED_WITH]->(keyword)
(arch)-[:SUITABLE_FOR]->(scenario)
(arch)-[:EVALUATED_BY]->(metric)
(arch1)-[:COMBINES_WITH {reason: "互补"}]->(arch2)
(arch1)-[:ALTERNATIVE_TO]->(arch2)
```

### 6.3 初始化数据

将现有 `data.json` 中 10 种架构及其属性导入 Neo4j，并额外添加：
- 架构间关系（替代、组合）
- 典型应用场景节点
- 评估指标关联

---

## 七、规则引擎设计

评估服务中实现轻量规则引擎，用于校验 LLM 输出并协同推理：

```python
# 规则定义示例
rules = [
    {
        "name": "high_concurrency_needs_event_driven",
        "condition": lambda ctx: "高并发" in ctx["keywords"] and ctx["real_time"],
        "action": lambda ctx: ctx["boost"]("事件驱动架构", 15),
        "priority": 10
    },
    {
        "name": "large_scale_needs_microservice",
        "condition": lambda ctx: ctx["scale"] == "large",
        "action": lambda ctx: ctx["boost"]("微服务架构", 10),
        "priority": 8
    },
    {
        "name": "simple_project_penalize_complex",
        "condition": lambda ctx: ctx["scale"] == "small" and ctx["complexity"] == "low",
        "action": lambda ctx: ctx["penalize"]("微服务架构", 20),
        "priority": 9
    },
]
```

**协同机制**：
1. LLM 生成初始评估 → 2. 规则引擎校验/调整 → 3. 合并输出最终结果

---

## 八、重构执行计划

### Phase 1：基础设施搭建（当前）
- [x] 检查 Docker/Python 环境
- [x] 初始化 git 仓库
- [x] 创建 `.gitignore`、`.env.example`
- [ ] 编写 `docker-compose.yml`

### Phase 2：Match Service + Neo4j（优先级最高）
- [ ] 启动 Neo4j 容器
- [ ] 编写知识图谱初始化脚本（Cypher）
- [ ] 迁移 `MatchAgent` → 独立 FastAPI 服务
- [ ] 实现 Neo4j 查询替代 JSON 文件

### Phase 3：Requirement Service
- [ ] 迁移 `RequirementAgent` → 独立服务
- [ ] 保持 LLM + 规则 fallback 双模式
- [ ] 增加 Few-shot Prompt Engineering

### Phase 4：Evaluation Service + 规则引擎
- [ ] 迁移 `EvaluationAgent` → 独立服务
- [ ] 实现规则引擎
- [ ] 实现 LLM + 规则引擎协同推理
- [ ] 实现架构对比矩阵生成

### Phase 5：Gateway + 编排
- [ ] 实现 API 网关
- [ ] 实现 Agent 编排逻辑（顺序调用 3 个服务）
- [ ] 聚合响应

### Phase 6：前端重构
- [ ] Vue 3 项目初始化
- [ ] 需求输入页面
- [ ] 分析结果展示（含 ECharts 图表）
- [ ] 架构拓扑图渲染
- [ ] 架构对比矩阵可视化

### Phase 7：测试与文档
- [ ] 编写 ≥20 个测试场景
- [ ] 各服务单元测试
- [ ] 集成测试
- [ ] 编写交付文档

---

## 九、从旧代码迁移对照表

| 旧文件 | 迁移到 | 改动说明 |
|--------|--------|----------|
| `agents/requirement_agent.py` | `services/requirement/app/agent.py` | 移除 sys.path hack，改用环境变量配置 |
| `agents/match_agent.py` | `services/match/app/agent.py` | JSON → Neo4j 查询 |
| `agents/evaluation_agent.py` | `services/evaluation/app/agent.py` | 新增规则引擎协同 |
| `backend/llm_service.py` | 各服务独立 `llm_client.py` | 或抽取为共享库 `shared/llm_client.py` |
| `backend/main.py` | `services/gateway/app/main.py` | 拆分为网关编排逻辑 |
| `backend/utils/__init__.py` | 各服务自带 utils | 去除全局工具函数 |
| `knowledge_base/data.json` | `knowledge_base/seed_data.json` + Neo4j | JSON 作为种子数据导入图数据库 |
| `frontend/*` | `services/frontend/src/*` | 原生 HTML → Vue 3 |
| `visualization/plot.py` | `services/frontend/` (ECharts) | 后端 Plotly → 前端 ECharts |
| `config.py` | `.env` + 各服务 `config.py` | 环境变量注入，不再硬编码 |

---

## 十、与作业要求对照检查表

| 作业要求 | 重构方案对应 | 满足情况 |
|----------|-------------|---------|
| 微服务架构 | 5 个独立 Docker 容器 | ✅ |
| ≥3 类智能体 | Requirement/Match/Evaluation Agent (各自独立服务) | ✅ |
| 集成大语言模型 | 阿里云百炼 Qwen-plus (OpenAI SDK) | ✅ |
| 需求理解模块 | Requirement Service (LLM 语义 + 规则) | ✅ |
| 知识库模块 | Match Service + Neo4j 知识图谱 (≥10 种架构) | ✅ |
| 推理决策模块 | Evaluation Service (规则引擎 + LLM 协同) | ✅ |
| 可视化模块 | Vue 3 + ECharts (对比矩阵 + 拓扑图) | ✅ |
| Web API 接口 | 每个微服务独立 REST API | ✅ |
| 测试数据集 ≥20 | `test_scenarios.json` | ✅ (待编写) |
| LLM+知识图谱双驱动 | Neo4j 图查询 + LLM 语义分析 | ✅ |
| 规则引擎+LLM协同 | Evaluation Service 中的 rule_engine.py | ✅ |
| Few-shot Prompt | Requirement Service 增强 prompt | ✅ |
| LLM 缓存机制 | Gateway 层可选 Redis 缓存 | ✅ (可选) |
| 架构决策溯源 | 评估报告包含推理链路 | ✅ |

---

## 十一、快速启动命令（重构完成后）

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env 填入 API Key

# 2. 一键启动所有服务
docker-compose up -d --build

# 3. 初始化知识图谱
python scripts/init_neo4j.py

# 4. 访问系统
# 前端: http://localhost
# API:  http://localhost:8000/docs
# Neo4j: http://localhost:7474
```
