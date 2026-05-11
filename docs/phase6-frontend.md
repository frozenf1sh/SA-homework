# Phase 6: 前端重构 + 可视化

## 完成时间
2026-05-11

## 概述
将旧的原生 HTML/JS/CSS 前端重构为 **Vue 3 + ECharts** 单页应用，实现完整的可视化功能，包括架构匹配度对比图、多维雷达图、对比矩阵热力图、架构拓扑关系图和知识图谱浏览器。前端通过 Nginx 容器托管，反向代理 API 到 Gateway。

## 技术选型

| 技术 | 说明 |
|------|------|
| Vue 3 (CDN) | 响应式 UI，无需 Node.js 构建工具链 |
| ECharts 5 (CDN) | 专业图表库，支持力导向图、雷达图、热力图 |
| Nginx | 静态文件服务 + 反向代理 |

## 前端功能（3 个 Tab 页）

### Tab 1: 需求分析
- 需求输入框 + 4 个快速示例按钮
- 系统状态栏（实时显示各微服务状态）
- 需求分析结果展示（关键词标签、规模/复杂度/实时性 badge）
- 技术要点和功能需求列表（LLM 提取）
- 架构匹配结果卡片（匹配度进度条、特征标签）
- 评估报告（推荐架构、优缺点、建议）
- 规则引擎决策溯源面板
- 处理流水线（Pipeline 步骤追踪）

### Tab 2: 可视化
- **匹配度柱状图** — ECharts bar chart，对比各候选架构得分
- **多维雷达图** — 6 维度（可扩展性/可靠性/可维护性/性能/开发效率/部署复杂度）对比
- **对比矩阵热力图** — heatmap，直观展示各架构在各维度的评分
- **架构拓扑关系图** — force graph，展示架构节点、特征、关键词的拓扑关系

### Tab 3: 知识图谱
- **知识图谱全景浏览器** — 从 Neo4j 加载完整图数据，力导向图展示
- 5 种节点类型：架构（蓝）、特征（绿）、关键词（蓝）、场景（粉）、指标（黄）
- 支持缩放、拖拽、邻接高亮

## 新增 / 修改文件

```
frontend/
├── index.html     # 重写: Vue 3 SPA
├── app.js         # 重写: Vue 3 Composition API + ECharts
└── style.css      # 重写: 完整 UI 样式

services/frontend/
├── Dockerfile     # 新增: Nginx 镜像
└── nginx.conf     # 新增: 静态服务 + API 反向代理

services/match/app/agent.py  # 修复: 关键词匹配空结果时 fallback 到全量
docker-compose.yml           # 更新: 加入 frontend 服务
```

## Nginx 配置

```nginx
location /       → 前端静态文件
location /api/   → proxy_pass http://gateway:8000/api/
```

前端通过 Nginx 访问时使用相对路径 `/api`，直接 `file://` 打开时自动切换到 `http://localhost:8000/api`。

## 容器状态（6 个服务全部运行）

```
sa-frontend-1      (:80)   — Nginx 前端
sa-gateway-1       (:8000) — API 网关
sa-requirement-1   (:8001) — 需求分析
sa-match-1         (:8002) — 架构匹配
sa-evaluation-1    (:8003) — 评估决策
sa-neo4j-1         (:7474) — 知识图谱
```

## 对应作业要求

| 要求 | 实现 |
|------|------|
| 可视化模块 | ✅ ECharts 4 种图表 |
| 架构风格对比矩阵可视化 | ✅ 热力图 + 雷达图 |
| 架构拓扑图渲染 | ✅ 力导向关系图 |
| 可运行的演示系统 | ✅ http://localhost 一键访问 |
