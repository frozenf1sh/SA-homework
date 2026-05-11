"""
API Gateway — 微服务网关入口
编排三个 Agent 微服务，对外提供统一 API
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .orchestrator import Orchestrator
from .schemas import AnalyzeRequest, AnalyzeResponse, SystemStatus
from .config import SERVICE_HOST, SERVICE_PORT, REQUIREMENT_SERVICE_URL, MATCH_SERVICE_URL, EVALUATION_SERVICE_URL

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

orchestrator = Orchestrator()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Gateway starting — downstream services:")
    logger.info("  Requirement: %s", REQUIREMENT_SERVICE_URL)
    logger.info("  Match:       %s", MATCH_SERVICE_URL)
    logger.info("  Evaluation:  %s", EVALUATION_SERVICE_URL)
    yield
    orchestrator.close()
    logger.info("Gateway shutdown")


app = FastAPI(
    title="Architecture Advisor Gateway",
    description="软件体系结构智能助手 — API 网关\n\n编排三个 Agent 微服务（需求分析、架构匹配、评估决策），对外提供统一接口。",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — 允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── 健康检查 ──

@app.get("/health")
def health():
    return {"service": "gateway", "status": "ok"}


@app.get("/api/status", response_model=SystemStatus)
def system_status():
    """聚合所有微服务的健康状态"""
    return orchestrator.check_services()


# ── 核心分析接口 ──

@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest):
    """
    完整分析流程（编排三个 Agent 服务）

    流程: 需求文本 → Requirement Service (解析)
                   → Match Service (匹配)
                   → Evaluation Service (评估+对比)
                   → 聚合返回
    """
    return orchestrator.analyze(request.requirement)


# ── 代理接口：透传到下游 ──

@app.get("/api/architectures")
def list_architectures():
    """代理到 Match Service: 获取所有架构"""
    import httpx
    try:
        resp = httpx.get(f"{MATCH_SERVICE_URL}/api/architectures", timeout=10.0)
        return resp.json()
    except Exception as e:
        return {"error": str(e)}


@app.get("/api/knowledge-graph")
def get_knowledge_graph():
    """代理到 Match Service: 获取知识图谱"""
    import httpx
    try:
        resp = httpx.get(f"{MATCH_SERVICE_URL}/api/knowledge-graph", timeout=10.0)
        return resp.json()
    except Exception as e:
        return {"error": str(e)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=SERVICE_HOST, port=SERVICE_PORT)
