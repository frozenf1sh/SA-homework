"""Evaluation Service — 评估决策微服务入口"""
import logging
from fastapi import FastAPI
from .agent import EvaluationAgent
from .comparison import generate_comparison_matrix
from .llm_evaluator import llm_evaluator
from .schemas import (
    EvaluateRequest, EvaluationResult,
    CompareRequest, ComparisonMatrix,
)
from .config import SERVICE_HOST, SERVICE_PORT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Evaluation Service",
    description="评估决策微服务 — 规则引擎 + LLM 协同推理",
    version="1.0.0",
)

agent = EvaluationAgent()


@app.get("/health")
def health():
    return {
        "service": "evaluation",
        "status": "ok",
        "llm_available": llm_evaluator.is_available,
    }


@app.post("/api/evaluate", response_model=EvaluationResult)
def evaluate(request: EvaluateRequest):
    """生成评估报告（规则引擎 + LLM 协同）"""
    return agent.evaluate(request)


@app.post("/api/compare", response_model=ComparisonMatrix)
def compare(request: CompareRequest):
    """生成架构对比矩阵"""
    archs = [a.model_dump() for a in request.architectures]
    return generate_comparison_matrix(archs)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=SERVICE_HOST, port=SERVICE_PORT)
