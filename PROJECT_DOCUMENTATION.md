# 软件体系结构智能助手 - 项目文档

## 一、项目概述

### 1.1 项目目标
设计并实现一个基于大模型的软件架构风格智能助手，结合大语言模型、智能体（Agent）和微服务技术，实现需求分析、架构推荐和决策支持功能。

### 1.2 核心功能
1. **需求分析** - 接收自然语言需求，进行语义理解与特征提取
2. **架构推荐** - 根据需求推荐候选架构风格（≥3种）
3. **决策支持** - 多维度对比分析，给出优缺点评估报告
4. **知识进化（进阶）** - 支持知识库扩展

---

## 二、技术架构

### 2.1 技术栈
| 类别 | 技术 |
|------|------|
| 后端框架 | FastAPI + Uvicorn |
| 前端 | HTML5 + CSS3 + JavaScript |
| 大模型 | 阿里云百炼 (Qwen-plus) |
| 知识库 | JSON 文件 |
| Agent | 自定义 Python 类 |

### 2.2 项目结构
```
SA/
├── backend/
│   ├── main.py              # FastAPI 主程序入口
│   ├── llm_service.py       # LLM 服务模块（集成阿里云百炼）
│   ├── api/
│   │   └── router.py        # API 路由
│   └── utils/
│       └── __init__.py      # 工具函数
├── agents/
│   ├── requirement_agent.py # 需求分析 Agent
│   ├── match_agent.py       # 架构匹配 Agent
│   └── evaluation_agent.py  # 评估 Agent
├── frontend/
│   ├── index.html           # 前端页面
│   ├── app.js               # 前端逻辑
│   └── style.css            # 样式
├── knowledge_base/
│   └── data.json            # 架构知识库（10种架构）
├── visualization/
│   └── plot.py              # 可视化模块
├── tests/
│   └── test_main.py         # 测试用例
├── config.py                # 配置文件（API Key等）
├── requirements.txt         # 项目依赖
└── PROJECT_DOCUMENTATION.md # 本文档
```

### 2.3 Agent 协作流程
```
用户输入需求
     │
     ▼
┌─────────────────────────┐
│  RequirementAgent       │ ◄── LLM 语义分析 + 规则匹配
│  (需求分析智能体)         │
└─────────────────────────┘
     │ 分析结果
     ▼
┌─────────────────────────┐
│  MatchAgent             │ ◄── 基于知识库的架构匹配
│  (架构匹配智能体)         │
└─────────────────────────┘
     │ 匹配结果
     ▼
┌─────────────────────────┐
│  EvaluationAgent        │ ◄── LLM 生成评估 + 规则评估
│  (评估智能体)             │
└─────────────────────────┘
     │
     ▼
  返回结果给前端
```

---

## 三、API 接口

### 3.1 主要接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/analyze` | POST | 综合分析（需求分析+架构匹配+评估） |
| `/api/status` | GET | 获取系统状态（LLM是否可用等） |
| `/parse_requirement` | POST | 单独解析需求 |
| `/match_architecture` | POST | 单独匹配架构 |

### 3.2 请求示例
```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"requirement": "需要一个web系统"}'
```

### 3.3 响应示例
```json
{
  "analysis": {
    "original": "需要一个web系统",
    "keywords": ["web"],
    "scale": "small",
    "complexity": "medium",
    "real_time": false,
    "analysis_method": "llm"
  },
  "architectures": [...],
  "evaluation": {...},
  "llm_enabled": true
}
```

---

## 四、知识库

### 4.1 已实现的架构（10种）
1. 单体架构
2. MVC架构
3. 微服务架构
4. 事件驱动架构
5. 分层架构
6. CQRS架构
7. Serverless架构
8. 云原生架构
9. DDD领域驱动设计
10. 响应式架构

### 4.2 架构属性
每个架构包含：id、name、description、characteristics、keywords、scale、complexity、real_time

---

## 五、运行与测试

### 5.1 环境配置
```bash
# 1. 安装依赖
./venv/bin/pip install -r requirements.txt

# 2. 配置 API Key（编辑 config.py）
DEEPSEEK_API_KEY = "your_api_key"
LLM_MODEL = "qwen-plus"
LLM_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
```

### 5.2 启动服务
```bash
cd /Users/zhangshuhan/Code/SA
./venv/bin/uvicorn backend.main:app --reload --port 8000
```

### 5.3 运行测试
```bash
./venv/bin/pytest -v tests/test_main.py
```

### 5.4 访问前端
浏览器打开：`/Users/zhangshuhan/Code/SA/frontend/index.html`

---

## 六、与项目要求对比

### 6.1 已完成 ✓

| 要求 | 状态 | 说明 |
|------|------|------|
| 需求分析 | ✅ 完成 | LLM语义理解 + 规则匹配 |
| 架构推荐 ≥3种 | ✅ 完成 | 知识库包含10种架构 |
| 决策支持 | ✅ 完成 | EvaluationAgent 生成评估报告 |
| Agent ≥3类 | ✅ 完成 | RequirementAgent、MatchAgent、EvaluationAgent |
| 集成大模型 | ✅ 完成 | 阿里云百炼 Qwen-plus |
| Web API接口 | ✅ 完成 | FastAPI 提供 REST API |
| 可运行演示系统 | ✅ 完成 | 前端 + 后端完整流程 |
| 架构知识库 | ✅ 完成 | JSON格式，包含10种架构 |

### 6.2 未完成 ❌

| 要求 | 状态 | 说明 |
|------|------|------|
| 微服务架构 | ❌ 未实现 | 当前为单体架构 |
| 知识图谱 (Neo4j) | ❌ 未实现 | 当前使用 JSON 文件 |
| LangChain框架 | ❌ 未实现 | 直接调用 OpenAI SDK |
| 规则引擎+LLM协同推理 | ⚠️ 部分实现 | 有fallback机制，但无独立规则引擎 |
| 架构拓扑图渲染 | ❌ 未实现 | 可视化模块功能简单 |
| 测试数据集 ≥20个 | ❌ 未完成 | 仅有基础单元测试 |
| 需求规格说明书 | ❌ 未完成 | 仅有基础README |
| 架构设计文档 | ❌ 未完成 | - |
| 系统测试报告 | ❌ 未完成 | - |

### 6.3 进阶功能（未实现）

| 功能 | 说明 |
|------|------|
| LLM+知识图谱双驱动 | 需要集成 Neo4j |
| 架构决策溯源 | 记录推荐依据 |
| 架构模式组合推荐 | 多架构组合推荐 |
| 架构重构建议 | 分析现有架构问题 |

---

## 七、改进建议

### 7.1 高优先级
1. **集成 Neo4j 知识图谱** - 替换 JSON，实现图关系查询
2. **完善前端可视化** - 架构对比图、拓扑图
3. **补充测试数据** - 20+ 典型需求场景

### 7.2 中优先级
1. **添加开发文档** - 需求规格说明书、架构设计文档
2. **实现缓存机制** - LLM 结果缓存，加快响应
3. **增加日志系统** - 记录分析过程

### 7.3 低优先级（可选）
1. **微服务化改造** - 拆分独立服务
2. **LangChain 集成** - 使用框架统一管理
3. **架构决策溯源** - 详细记录推荐理由

---

## 八、参考资源

- [FastAPI 文档](https://fastapi.tiangolo.com/)
- [阿里云百炼](https://bailian.console.aliyun.com/)
- [LangChain 文档](https://docs.langchain.com/)
- [Neo4j 知识图谱](https://neo4j.com/)

---

*文档更新时间: 2026-05-07*
