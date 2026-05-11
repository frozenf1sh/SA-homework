"""Requirement Service — 需求分析微服务入口"""
import logging
from fastapi import FastAPI
from .agent import RequirementAgent
from .llm_client import llm_client
from .schemas import ParseRequest, ParseResponse
from .config import SERVICE_HOST, SERVICE_PORT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Requirement Service",
    description="需求分析微服务 — LLM 语义理解 + 规则 Fallback",
    version="1.0.0",
)

agent = RequirementAgent()


@app.get("/health")
def health():
    return {
        "service": "requirement",
        "status": "ok",
        "llm_available": llm_client.is_available,
    }


@app.post("/api/parse", response_model=ParseResponse)
def parse_requirement(request: ParseRequest):
    """解析需求文本，返回结构化特征"""
    features = agent.parse(request.requirement)
    return ParseResponse(features=features, llm_enabled=llm_client.is_available)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=SERVICE_HOST, port=SERVICE_PORT)
