# Phase 5: Gateway 编排服务

## 完成时间
2026-05-11

## 概述
实现 API 网关微服务（`:8000`），作为系统唯一入口，采用 **Orchestrator 模式** 编排三个 Agent 微服务的协作流程。

## 新增文件

```
services/gateway/
├── Dockerfile
├── requirements.txt
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI 入口: 统一 API
│   ├── orchestrator.py   # Agent 编排器（核心）
│   ├── schemas.py        # 聚合请求/响应模型
│   └── config.py         # 下游服务 URL 配置
└── tests/
    └── __init__.py
```

## 编排流程

```
用户 POST /api/analyze {"requirement": "..."}
     │
     ├─ Step 1 ──→ Requirement Service (:8001)  POST /api/parse
     │              → 返回结构化需求特征 (LLM语义分析/规则fallback)
     │
     ├─ Step 2 ──→ Match Service (:8002)  POST /api/match
     │              → Neo4j 知识图谱查询 + 评分算法
     │              → 返回候选架构列表
     │
     ├─ Step 3 ──→ Evaluation Service (:8003)  POST /api/evaluate
     │              → 规则引擎调整分数 + LLM 生成评估报告
     │              → 返回评估结果 + 决策溯源
     │
     ├─ Step 4 ──→ Evaluation Service (:8003)  POST /api/compare
     │              → 生成架构对比矩阵 (6维度)
     │
     └─ 聚合所有结果 → 返回 AnalyzeResponse
```

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/analyze` | **核心接口** — 编排完整分析流程 |
| GET  | `/api/status` | 聚合所有微服务健康状态 |
| GET  | `/api/architectures` | 代理到 Match Service |
| GET  | `/api/knowledge-graph` | 代理到 Match Service |
| GET  | `/health` | 网关自身健康检查 |

## 关键设计

### Orchestrator 模式
- Gateway 不包含业务逻辑，仅负责**编排和聚合**
- 通过 `httpx.Client` 同步调用下游服务
- 每步调用失败时优雅降级（返回空结果而非报错）

### Pipeline 追踪
响应中包含 `pipeline` 字段，记录每个步骤的执行情况：
```json
{
  "pipeline": [
    "step1:requirement_parse:start",
    "step1:requirement_parse:done:llm",
    "step2:architecture_match:start",
    "step2:architecture_match:done:found_2",
    "step3:evaluation:start",
    "step3:evaluation:done:llm+rules",
    "step4:comparison:start",
    "step4:comparison:done",
    "total_time:24.6s"
  ]
}
```

### 服务健康聚合
`GET /api/status` 同时检查三个下游服务，返回：
```json
{
  "gateway": "ok",
  "services": [...],
  "all_healthy": true
}
```

## 验证结果（使用作业参考案例）

输入：
> "开发一个跨平台的即时通讯系统，要求支持万人同时在线，需要保证消息的实时性和可靠性，后期可能需要快速扩展视频通话功能"

输出：
- 推荐架构：**事件驱动架构**（与作业预期输出一致）
- 评估方法：`llm+rules`
- 规则引擎触发 3 条规则：
  - `[高并发场景优选事件驱动] 事件驱动架构 +15分`
  - `[大规模系统优选微服务] 微服务架构 +10分`
  - `[实时通讯优选事件驱动] 事件驱动架构 +12分`

## 当前系统容器状态

```
sa-gateway-1       (:8000) healthy  — API 网关
sa-requirement-1   (:8001) healthy  — 需求分析 Agent
sa-match-1         (:8002) healthy  — 架构匹配 Agent + Neo4j
sa-evaluation-1    (:8003) healthy  — 评估决策 Agent + 规则引擎
sa-neo4j-1         (:7474) healthy  — 知识图谱数据库
```

## 对应作业要求

| 要求 | 实现 |
|------|------|
| 微服务架构实现系统主体 | ✅ 5 个 Docker 容器独立运行 |
| 智能体协作机制 | ✅ Orchestrator 顺序编排三个 Agent |
| Web API 接口 | ✅ Gateway 统一入口 + 各服务独立 API |
| 可运行的演示系统 | ✅ docker-compose up 一键启动 |
