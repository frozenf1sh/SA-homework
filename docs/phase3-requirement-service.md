# Phase 3: Requirement Service 需求分析微服务

## 完成时间
2026-05-11

## 工作内容

### 1. 新增 Requirement Service 微服务
将原单体中的 `agents/requirement_agent.py` + `backend/llm_service.py` 拆分为独立微服务 `services/requirement/`。

| 文件 | 职责 |
|------|------|
| `app/main.py` | FastAPI 入口，暴露 REST API |
| `app/agent.py` | RequirementAgent 核心逻辑（LLM 优先 → 规则 fallback） |
| `app/llm_client.py` | LLM 调用封装（OpenAI SDK 兼容阿里云百炼） |
| `app/rule_parser.py` | 规则解析器（关键词/规模/复杂度/实时性/类型） |
| `app/schemas.py` | Pydantic 请求/响应模型 |
| `app/config.py` | 环境变量配置（不再硬编码 API Key） |
| `Dockerfile` | 容器化构建 |
| `requirements.txt` | 独立依赖 |

### 2. 相比旧代码的改进

| 改进点 | 说明 |
|--------|------|
| 环境变量配置 | API Key 通过 `.env` 注入，不再硬编码 `config.py` |
| Few-shot Prompt | LLM 调用增加 Few-shot 示例，提高输出 JSON 的稳定性 |
| 更丰富的规则 | `rule_parser.py` 扩展了关键词库（新增电商/物联网/gRPC 等） |
| 独立可测试 | `RuleParser` 完全独立，无外部依赖，便于单元测试 |
| 类型安全 | 使用 Pydantic 模型替代原有的裸 dict 返回 |

### 3. API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/health` | 健康检查（含 LLM 可用状态） |
| POST | `/api/parse` | 解析需求文本，返回结构化特征 |

### 4. 验证结果

```bash
# 健康检查 ✅
curl http://localhost:8001/health
# {"service":"requirement","status":"ok","llm_available":true}

# 需求解析 ✅ — LLM 模式，返回详细分析
curl -X POST http://localhost:8001/api/parse \
  -H "Content-Type: application/json" \
  -d '{"requirement":"开发一个跨平台的即时通讯系统，要求支持万人同时在线..."}'
# analysis_method: "llm", 含 keywords/technical_points/functional_points/non_functional_requirements
```

### 5. docker-compose 更新
新增 `requirement` 服务，通过 `.env` 文件注入 LLM 配置。

## 当前服务状态
```
NAME               STATUS           PORTS
sa-neo4j-1         healthy          7474, 7687
sa-match-1         healthy          8002
sa-requirement-1   healthy          8001   ← 新增
```

## 新增文件清单
```
services/requirement/
├── Dockerfile
├── requirements.txt
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── agent.py
│   ├── llm_client.py
│   ├── rule_parser.py
│   ├── schemas.py
│   └── config.py
└── tests/
    ├── __init__.py
    └── test_rule_parser.py
```
