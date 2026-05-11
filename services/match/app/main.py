"""Match Service — 架构匹配微服务入口"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from .agent import MatchAgent
from .neo4j_client import neo4j_client
from .schemas import (
    MatchRequest, MatchResponse, ArchitectureInput, KnowledgeGraphData
)
from .config import SERVICE_HOST, SERVICE_PORT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    neo4j_client.connect()
    yield
    neo4j_client.close()


app = FastAPI(
    title="Match Service",
    description="架构匹配微服务 — 基于 Neo4j 知识图谱的架构风格匹配",
    version="1.0.0",
    lifespan=lifespan,
)

agent = MatchAgent()


@app.get("/health")
def health():
    return {
        "service": "match",
        "status": "ok",
        "neo4j_connected": neo4j_client.is_connected,
    }


@app.post("/api/match", response_model=MatchResponse)
def match_architectures(request: MatchRequest):
    """根据需求特征匹配架构"""
    results = agent.match(request.features)
    return MatchResponse(architectures=results, total=len(results))


@app.get("/api/architectures")
def list_architectures():
    """获取所有架构列表"""
    archs = agent.get_all_architectures()
    return {"architectures": archs, "total": len(archs)}


@app.get("/api/architectures/{arch_id}")
def get_architecture(arch_id: str):
    """获取单个架构详情"""
    arch = neo4j_client.get_architecture_by_id(arch_id)
    if not arch:
        raise HTTPException(status_code=404, detail="Architecture not found")
    return arch


@app.get("/api/architectures/{arch_id}/related")
def get_related(arch_id: str):
    """获取相关架构"""
    return {"related": agent.get_related(arch_id)}


@app.get("/api/knowledge-graph", response_model=KnowledgeGraphData)
def get_knowledge_graph():
    """获取知识图谱数据（用于前端可视化）"""
    data = neo4j_client.get_knowledge_graph()
    return data


@app.post("/api/knowledge/add")
def add_architecture(arch: ArchitectureInput):
    """向知识库添加新架构（知识进化）"""
    arch_id = neo4j_client.add_architecture(arch.model_dump())
    return {"id": arch_id, "message": "Architecture added"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=SERVICE_HOST, port=SERVICE_PORT)
