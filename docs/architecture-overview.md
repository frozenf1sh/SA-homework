# 软件体系结构智能助手 — 微服务架构全景文档

> 生成日期: 2026-05-25 | 基于实际代码分析

---

## 一、系统概览

本项目是一个**基于大模型的软件架构风格智能助手**，接收自然语言需求描述，经过需求分析、架构匹配、评估决策三个步骤，向用户推荐最合适的软件架构风格，并提供对比矩阵和可视化分析。

系统从最初的单体 FastAPI 应用重构为 **Docker 微服务架构**，共包含 **5 个微服务 + 1 个基础设施容器**。

---

## 二、容器总览

| # | 容器 | 端口 | 技术栈 | Dockerfile | 代码路径 |
|---|------|------|--------|------------|----------|
| 1 | **frontend** | `:80` | Nginx (alpine) | `services/frontend/Dockerfile` | `frontend/` + `services/frontend/nginx.conf` |
| 2 | **gateway** | `:8000` | Python 3.12 + FastAPI | `services/gateway/Dockerfile` | `services/gateway/app/` |
| 3 | **requirement** | `:8001` | Python 3.12 + FastAPI | `services/requirement/Dockerfile` | `services/requirement/app/` |
| 4 | **match** | `:8002` | Python 3.12 + FastAPI | `services/match/Dockerfile` | `services/match/app/` |
| 5 | **evaluation** | `:8003` | Python 3.12 + FastAPI | `services/evaluation/Dockerfile` | `services/evaluation/app/` |
| 6 | **neo4j** | `:7474`, `:7687` | Neo4j 5 Community | —（官方镜像） | `knowledge_base/neo4j_init.cypher` |

编排文件: `docker-compose.yml`

---

## 三、微服务职责详述

### 3.1 Frontend (Nginx 前端)

- **职责**: 前端页面托管和 API 反向代理，是用户唯一入口
- **技术**: Nginx alpine + 静态文件服务
- **关键文件**:
  - `services/frontend/Dockerfile` — 基于 `nginx:alpine`，复制 nginx 配置和前端静态文件
  - `services/frontend/nginx.conf` — 两条规则:
    - `/` → 返回 Vue 3 + ECharts 前端页面
    - `/api/` → 反向代理到 `gateway:8000`
  - `frontend/index.html`, `frontend/app.js`, `frontend/style.css` — 前端源码（Vue 3 CDN + ECharts，包含热力图、雷达图、拓扑图、知识图谱浏览）
- **对外暴露**: 端口 80
- **依赖**: gateway

### 3.2 Gateway (API 网关)

- **职责**: 统一入口、Agent 编排（Orchestrator 模式）、请求路由、健康状态聚合
- **技术**: FastAPI + httpx（同步 HTTP 客户端）
- **关键文件**:
  - `services/gateway/app/main.py` — FastAPI 应用入口，注册路由和 CORS
  - `services/gateway/app/orchestrator.py` — **核心编排逻辑**，按顺序调用三个 Agent:
    ```
    Step 1 → Requirement Service  (需求分析)
    Step 2 → Match Service        (架构匹配)
    Step 3 → Evaluation Service   (评估决策)
    Step 4 → Comparison Matrix    (对比矩阵)
    ```
  - `services/gateway/app/schemas.py` — Pydantic 数据模型（AnalyzeRequest, AnalyzeResponse, RequirementFeatures, ArchitectureCandidate, EvaluationResult, ComparisonMatrix 等）
- **API 端点**:
  - `GET  /health` — 自身健康检查
  - `GET  /api/status` — 聚合所有下游服务健康状态
  - `POST /api/analyze` — **核心接口**: 完整的 Agent 编排流程
  - `GET  /api/architectures` — 代理到 Match Service
  - `GET  /api/knowledge-graph` — 代理到 Match Service
- **依赖**: requirement, match, evaluation（通过 healthcheck 保证启动顺序）
- **容错**: 每个下游调用有 try/except 降级处理，单个服务失败不阻断整体流程

### 3.3 Requirement Service (需求分析服务)

- **职责**: 将自然语言需求文本解析为结构化特征，是所有下游分析的输入基础
- **技术**: FastAPI + OpenAI SDK → 阿里云百炼 (qwen-plus)
- **关键文件**:
  - `services/requirement/app/main.py` — FastAPI 入口，`POST /api/parse`
  - `services/requirement/app/agent.py` — `RequirementAgent`: **LLM 优先 → 规则 fallback**
  - `services/requirement/app/llm_client.py` — LLM 客户端，使用 Few-shot prompting 提高输出稳定性，要求 LLM 输出结构化 JSON（keywords, scale, complexity, real_time, requirement_type, technical_points, functional_points, non_functional_requirements）
  - `services/requirement/app/rule_parser.py` — 规则解析器，LLM 不可用时的 fallback，基于关键词字典匹配（约 30 个中文关键词 + 15 个英文技术关键词）
- **推理策略**: LLM 提供深度语义理解（主路径），规则解析器保证服务可用性（兜底）
- **环境变量**: `LLM_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL`（通过 `.env` 文件注入）

### 3.4 Match Service (架构匹配服务)

- **职责**: 基于 Neo4j 知识图谱检索候选架构，计算匹配度评分
- **技术**: FastAPI + Neo4j Python Driver
- **关键文件**:
  - `services/match/app/main.py` — FastAPI 入口，除匹配外还提供架构查询、知识图谱数据、知识进化等接口
  - `services/match/app/agent.py` — `MatchAgent`: 关键词检索（优先） → 全量检索（fallback） → 评分排序（过滤 <30 分的结果）
  - `services/match/app/neo4j_client.py` — Neo4j 客户端，封装所有图数据库操作：全量查询、关键词搜索、关联架构查询、知识图谱导出、新架构添加
  - `services/match/app/scorer.py` — `ArchitectureScorer`: 四维加权评分算法
- **评分算法**:
  | 维度 | 权重 | 算法 |
  |------|------|------|
  | 关键词匹配 | 40% | `(匹配数 / 需求关键词数) × 40` |
  | 规模匹配 | 25% | `(1 - 等级差 × 0.3) × 25` |
  | 复杂度匹配 | 25% | `(1 - 等级差 × 0.3) × 25` |
  | 实时性匹配 | 10% | 布尔完全匹配得满分，否则 0 |
- **API 端点**:
  - `GET  /health` — 健康检查（含 Neo4j 连接状态）
  - `POST /api/match` — 架构匹配
  - `GET  /api/architectures` — 全部架构列表
  - `GET  /api/architectures/{id}` — 单个架构详情（含场景）
  - `GET  /api/architectures/{id}/related` — 关联架构（替代/组合）
  - `GET  /api/knowledge-graph` — 完整知识图谱数据（节点 + 关系，供前端拓扑图渲染）
  - `POST /api/knowledge/add` — 添加新架构到知识图谱（知识进化）
- **依赖**: neo4j（通过 condition: service_healthy 保证）

### 3.5 Evaluation Service (评估决策服务)

- **职责**: 对候选架构进行规则引擎校验 + LLM 定性评估，生成最终推荐和对比矩阵
- **技术**: FastAPI + OpenAI SDK + 自定义轻量规则引擎
- **关键文件**:
  - `services/evaluation/app/main.py` — FastAPI 入口，两个核心端点
  - `services/evaluation/app/agent.py` — `EvaluationAgent`: 规则引擎调整分数 → LLM 评估 → fallback 规则评估
  - `services/evaluation/app/rule_engine.py` — 规则引擎核心，10 条预定义规则，每条包含 name/priority/condition/action，按优先级排序执行，对候选架构进行 boost/penalize 分数调整
  - `services/evaluation/app/llm_evaluator.py` — LLM 评估器：输入需求 + 候选架构列表，要求 LLM 输出推荐架构名、推荐理由、优缺点、改进建议
  - `services/evaluation/app/comparison.py` — 对比矩阵生成：6 维度 × 10 架构的预定义评分表（1-5 分制）
- **10 条规则引擎规则**:

  | 优先级 | 规则名 | 触发条件 | 动作 |
  |--------|--------|----------|------|
  | 10 | 高并发场景优选事件驱动 | 含"高并发" + real_time=true | 事件驱动 +15 |
  | 9 | 大规模系统优选微服务 | scale=large | 微服务 +10 |
  | 9 | 简单项目抑制过度设计 | scale=small + complexity=low | 微服务 -20 |
  | 8 | 实时通讯优选事件驱动 | type=realtime_communication | 事件驱动 +12 |
  | 7 | 实时通讯优选响应式 | type=realtime_communication | 响应式 +10 |
  | 7 | 复杂业务优选DDD | complexity=high + 含"复杂业务" | DDD +12 |
  | 6 | Web应用优选MVC | type=web_application + scale≠large | MVC +10 |
  | 5 | AI应用考虑Serverless | type=ai_application + scale≠large | Serverless +8 |
  | 5 | 数据密集型考虑CQRS | type=data_processing + complexity=high | CQRS +10 |
  | 5 | 容器化关键词优选云原生 | 含 容器化/kubernetes/docker/云原生 | 云原生 +12 |

- **对比矩阵维度**: 可扩展性、可靠性、可维护性、性能、开发效率、部署复杂度
- **推理策略**: **规则引擎 + LLM 协同** — 规则引擎提供确定性分数调整（可溯源，`rule_adjustments` 字段记录每次调整），LLM 提供定性分析和自然语言建议

### 3.6 Neo4j (知识图谱数据库)

- **职责**: 存储架构知识图谱，是 Match Service 的数据基础
- **数据规模**: 10 种架构 + 10 个场景 + 约 40 个特征节点 + 约 50 个关键词节点 + 5 个评估指标节点，共 **116 条关系**
- **初始化**: `knowledge_base/neo4j_init.cypher`（Cypher 脚本）或 `scripts/init_neo4j.py`（Python 工具）
- **五种关系类型**:
  - `HAS_CHARACTERISTIC` — 架构 → 特征（如 "高可用"、"可扩展"）
  - `TAGGED_WITH` — 架构 → 关键词（如 "微服务"、"分布式"）
  - `SUITABLE_FOR` — 架构 → 场景（如 "电商平台"、"即时通讯"）
  - `ALTERNATIVE_TO` — 架构间替代关系（如 微服务 ↔ 云原生）
  - `COMBINES_WITH` — 架构间可组合关系（如 微服务 + 事件驱动）

---

## 四、通信架构

```
                        ┌──────────────────────┐
                        │      用户浏览器        │
                        │  http://localhost:80  │
                        └──────────┬───────────┘
                                   │ HTTP
                                   ▼
                        ┌──────────────────────┐
                        │   Nginx (Frontend)    │
                        │   静态文件 + 反向代理   │
                        └──────────┬───────────┘
                                   │ HTTP 反向代理 (/api/ → gateway:8000)
                                   ▼
                        ┌──────────────────────┐
                        │    API Gateway        │
                        │   (Orchestrator)      │
                        │   FastAPI :8000       │
                        └────┬──────┬──────┬───┘
                             │HTTP  │HTTP  │HTTP
                             │httpx │httpx │httpx
                        ┌────┘      │      └────┐
                        ▼           ▼           ▼
                 ┌──────────┐ ┌──────────┐ ┌──────────┐
                 │Requirement│ │  Match   │ │Evaluation│
                 │  :8001    │ │  :8002   │ │  :8003   │
                 └──────────┘ └────┬─────┘ └──────────┘
                                   │ Bolt
                                   ▼
                            ┌──────────┐
                            │  Neo4j   │
                            │ :7687    │
                            └──────────┘
```

### 通信方式

| 通信链路 | 协议 | 实现 |
|----------|------|------|
| 浏览器 → Nginx | HTTP/1.1 | 标准 HTTP |
| Nginx → Gateway | HTTP (反向代理) | `proxy_pass http://gateway:8000/api/` |
| Gateway → Requirement | HTTP REST | `httpx.Client.post()` |
| Gateway → Match | HTTP REST | `httpx.Client.post()` |
| Gateway → Evaluation | HTTP REST | `httpx.Client.post()` |
| Match → Neo4j | Bolt | `neo4j.GraphDatabase.driver()` |

### 服务发现

全部通过 **Docker Compose DNS** 实现。容器间使用服务名互相访问：
- `http://requirement:8001` / `http://match:8002` / `http://evaluation:8003`
- `bolt://neo4j:7687`

### 启动顺序

通过 `depends_on` + `healthcheck` 保证正确的启动顺序：

```
neo4j ──(健康后)──→ match ──┐
                             │
requirement ──(健康后)───────┼──→ gateway ──→ frontend
                             │
evaluation ──(健康后)────────┘
```

---

## 五、数据流（完整请求链路）

以用户输入 "开发即时通讯系统，万人在线，实时可靠" 为例：

```
用户输入
  │ POST /api/analyze {"requirement": "开发即时通讯系统..."}
  ▼
[Gateway Orchestrator]
  │
  ├── Step 1: POST requirement:8001/api/parse
  │   │  RequirementAgent: LLM 语义分析 → 结构化特征
  │   │  Few-shot 引导 → 输出 keywords/scale/complexity/real_time 等
  │   │  结果: {keywords:["即时通讯","高并发"], scale:"large", real_time:true,
  │   │         requirement_type:"realtime_communication", ...}
  │   └── llm_enabled: true
  │
  ├── Step 2: POST match:8002/api/match
  │   │  MatchAgent: Neo4j 关键词查询 "即时通讯" + "高并发"
  │   │  → 返回匹配架构 → 四维评分算法 → 过滤 <30 分
  │   │  结果: [{name:"事件驱动架构", score:50}, {name:"微服务架构", score:55},
  │   │         {name:"响应式架构", score:46}, {name:"云原生架构", score:40}, ...]
  │   └── total: 5
  │
  ├── Step 3: POST evaluation:8003/api/evaluate
  │   │  RuleEngine.apply(): 遍历 10 条规则，对候选架构 boost/penalize
  │   │    → "微服务架构" +10 (规则2: 大规模) → score: 65
  │   │    → "事件驱动架构" +15 (规则1: 高并发+实时) → score: 65
  │   │    → "事件驱动架构" +12 (规则4: 实时通讯) → score: 77
  │   │    → "响应式架构" +10 (规则5: 实时通讯) → score: 56
  │   │  重新排序: 事件驱动(77) > 微服务(65) > 响应式(56) > ...
  │   │
  │   │  LLMEvaluator.evaluate(): 评估最优架构，生成优缺点+建议
  │   │  结果: {best_architecture:"事件驱动架构", confidence:77,
  │   │         pros:["高并发支持","实时响应","松耦合"...],
  │   │         cons:["开发复杂度高","调试困难"...],
  │   │         recommendations:["建议配置消息队列...","..."]}
  │   └── evaluation_method: "llm+rules"
  │
  ├── Step 4: POST evaluation:8003/api/compare
  │   │  从预定义评分表查每个架构的 6 维度评分 (1-5 分)
  │   │  结果: {dimensions:[可扩展性,可靠性,...], architectures:[...]}
  │   └──  用于前端热力图渲染
  │
  └── 聚合返回
       {analysis, architectures, evaluation, comparison, llm_enabled, pipeline}
```

---

## 六、设计决策与理由

### 6.1 为什么用 Orchestrator 模式？

采用**中心化编排**而非事件驱动的 Choreography：

- **流程固定**: 三个 Agent 的调用顺序是强依赖的（需求分析 → 匹配 → 评估），编排逻辑集中在一处更清晰
- **错误处理简单**: Gateway 统一处理下游失败，做降级返回，不需要每个服务都实现复杂的重试和补偿逻辑
- **调试友好**: Pipeline 追踪（每一步的时间戳记录在响应的 `pipeline` 字段中）让调用链完全透明
- **当前规模适用**: 只有 3 个 Agent 的线性流程，Orchestrator 不会成为瓶颈

如果未来 Agent 数量显著增加或需要并行调用，可考虑引入消息队列实现事件驱动。

### 6.2 为什么用同步 HTTP 而非消息队列？

- **请求-响应模式**: 用户提交需求后等待结果返回，天然适合同步 HTTP
- **部署简单**: 不需要额外的 RabbitMQ/Kafka 基础设施，降低运维复杂度
- **流程短**: 整个分析流程在秒级完成，不需要异步削峰

### 6.3 为什么用 Neo4j 图数据库？

- **天然适合架构关系建模**: 架构之间有替代、组合等关系，图数据库比关系型数据库或 JSON 更直观地表达和查询这些图结构
- **关键词检索高效**: 通过 `TAGGED_WITH` 关系可以快速从关键词定位到架构节点
- **支持知识进化**: 用户可以通过 API 动态添加新架构，自动建立图关系

### 6.4 为什么用 LLM + 规则引擎双驱动？

- **LLM（语义理解）**: 处理模糊、自然语言表达，Few-shot 提高输出稳定性
- **规则引擎（确定性推理）**: 可溯源、可解释、可审计，10 条规则覆盖常见场景
- **协同方式**: 规则引擎对匹配结果做分数调整，`rule_adjustments` 字段记录每一次调整（实现决策溯源）
- **可靠性保障**: LLM 不可用时，系统仍可通过规则 fallback 提供基本服务

### 6.5 为什么 Gateway 做透传代理？

Gateway 除了编排核心 `/api/analyze` 流程外，还直接代理 `/api/architectures` 和 `/api/knowledge-graph` 到 Match Service：

- **统一入口**: 前端只需要知道一个后端地址
- **简化前端配置**: nginx 只需配置一条 `/api/` 反向代理规则
- **避免跨域问题**: 所有 API 请求同源（`/api/` 前缀）

---

## 七、架构知识库

### 10 种已覆盖的架构

| # | 架构 | 规模 | 复杂度 | 实时 | 典型场景 |
|---|------|------|--------|------|----------|
| 1 | 单体架构 | small | low | ✗ | 个人博客、企业官网 |
| 2 | MVC架构 | small | medium | ✗ | Web 应用、CMS |
| 3 | 微服务架构 | large | high | ✗ | 电商平台、ERP |
| 4 | 事件驱动架构 | medium | medium | ✓ | 即时通讯、实时分析、IoT |
| 5 | 分层架构 | medium | medium | ✗ | ERP、内容管理 |
| 6 | CQRS架构 | medium | high | ✗ | 金融交易、电商 |
| 7 | Serverless架构 | small | low | ✗ | AI 推理服务、轻量应用 |
| 8 | 云原生架构 | large | high | ✗ | 电商、AI 服务 |
| 9 | DDD领域驱动设计 | medium | high | ✗ | ERP、金融交易 |
| 10 | 响应式架构 | medium | high | ✓ | 即时通讯、IoT |

### 知识图谱规模

- 架构节点: 10
- 特征节点 (Characteristic): ~40
- 关键词节点 (Keyword): ~50
- 场景节点 (Scenario): 10
- 评估指标 (Metric): 5
- 关系总数: 116（HAS_CHARACTERISTIC / TAGGED_WITH / SUITABLE_FOR / ALTERNATIVE_TO / COMBINES_WITH）

---

## 八、部署与运行

```bash
# 1. 配置 LLM API Key
cp .env.example .env
# 编辑 .env，填入 LLM_API_KEY=sk-xxxxxxxx

# 2. 一键启动所有服务
docker-compose up -d --build

# 3. 初始化知识图谱（仅首次）
pip install neo4j && python scripts/init_neo4j.py

# 4. 访问
#   前端页面:  http://localhost
#   API 文档:  http://localhost:8000/docs
#   Neo4j 管理: http://localhost:7474  (账号 neo4j / 密码 sa_password_2026)
```

---

## 九、与作业要求对照

| 作业要求 | 状态 | 实现方式 |
|----------|------|----------|
| 微服务架构 | ✅ | 5 微服务 + 1 数据库，Docker Compose 编排 |
| ≥3 类智能体 | ✅ | RequirementAgent, MatchAgent, EvaluationAgent |
| 集成大语言模型 | ✅ | 阿里云百炼 qwen-plus（OpenAI 兼容 SDK） |
| 需求理解模块 | ✅ | LLM 语义分析 (Few-shot) + 规则 fallback |
| 知识库（知识图谱） | ✅ | Neo4j 图数据库，10 架构 + 116 关系 |
| 推理决策（规则引擎+LLM协同） | ✅ | 10 条规则引擎 + LLM 定性评估，含 decision trace |
| 可视化（对比矩阵+拓扑图） | ✅ | ECharts 热力图、雷达图、拓扑图、知识图谱浏览 |
| Web API 接口 | ✅ | 各服务独立 REST API + Swagger 文档 |
| 知识进化 | ✅ | POST /api/knowledge/add 动态添加架构 |
| 架构决策溯源 | ✅ | rule_adjustments 字段记录每次规则调整及原因 |
