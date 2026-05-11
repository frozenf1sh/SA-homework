# 软件体系结构智能分析系统

基于多Agent的架构匹配与评估平台

## 项目简介

本项目是一个智能软件架构分析系统，通过多Agent协作，帮助用户根据需求自动匹配最适合的软件架构方案。

## 功能特性

- **需求分析**: 理解并结构化用户输入的软件需求
- **架构匹配**: 基于需求特征匹配最佳架构方案
- **评估分析**: 评估架构方案的优缺点并提供建议
- **可视化展示**: 直观展示匹配结果和架构对比

## 技术栈

- **前端**: HTML5 + CSS3 + JavaScript
- **后端**: Python FastAPI
- **Agent**: 需求分析Agent、架构匹配Agent、评估Agent
- **知识库**: JSON格式的架构知识库

## 目录结构

```
SA/
├── frontend/              # 前端页面
│   ├─ index.html
│   ├─ app.js
│   └─ style.css
├── backend/              # 后端 API 服务
│   ├─ main.py            # FastAPI 主程序入口
│   ├── api/               # API 路由
│   │   └─ router.py
│   └── utils/             # 工具函数
├── agents/                # Agent 层
│   ├─ requirement_agent.py
│   ├─ match_agent.py
│   └─ evaluation_agent.py
├── knowledge_base/        # 架构知识库
│   └─ data.json
├── visualization/         # 可视化模块
│   └─ plot.py
├── tests/                # 测试用例
│   └─ test_main.py
├── README.md
└── requirements.txt      # 项目依赖
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动后端服务

```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. 打开前端页面

直接在浏览器中打开 `frontend/index.html` 文件，或使用任意静态文件服务器。

## API 接口

### POST /api/analyze
分析软件需求并返回架构匹配结果

**请求体**:
```json
{
  "requirement": "需要开发一个企业级高可用的分布式微服务系统"
}
```

**响应**:
```json
{
  "analysis": {...},
  "architectures": [...],
  "evaluation": {...}
}
```

### GET /api/architectures
获取所有可用架构列表

### GET /api/knowledge-base
获取知识库内容

## Agent 说明

### RequirementAgent
负责理解用户需求，提取关键特征（规模、复杂度、实时性要求等）

### MatchAgent
基于需求特征，通过关键词匹配和特征比对，计算与各架构的匹配度

### EvaluationAgent
评估推荐架构的优缺点，生成可行性分析和改进建议

## 测试

```bash
pytest tests/ -v
```

## 架构知识库

知识库位于 `knowledge_base/data.json`，包含：
- 10种常用软件架构
- 4种设计模式
- 5个核心架构指标

## 未来扩展

- [ ] 接入大语言模型增强需求理解
- [ ] 支持更多架构类型
- [ ] 生成架构部署图
- [ ] 支持架构方案对比
- [ ] 添加历史记录功能
