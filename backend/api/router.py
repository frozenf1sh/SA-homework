"""
API 路由模块
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from fastapi import APIRouter
from pydantic import BaseModel
from agents.requirement_agent import RequirementAgent
from agents.match_agent import MatchAgent
from agents.evaluation_agent import EvaluationAgent

router = APIRouter()

# 初始化 Agent
requirement_agent = RequirementAgent()
match_agent = MatchAgent()
evaluation_agent = EvaluationAgent()


class AnalyzeRequest(BaseModel):
    requirement: str


class AnalyzeResponse(BaseModel):
    analysis: str
    architectures: list
    evaluation: dict


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_requirement(request: AnalyzeRequest):
    """
    分析软件需求并返回架构匹配结果
    """
    # 1. 需求分析
    analysis = requirement_agent.analyze(request.requirement)

    # 2. 架构匹配
    architectures = match_agent.match(analysis)

    # 3. 评估分析
    evaluation = evaluation_agent.evaluate(analysis, architectures)

    return AnalyzeResponse(
        analysis=analysis,
        architectures=architectures,
        evaluation=evaluation
    )


@router.get("/architectures")
async def get_architectures():
    """
    获取所有可用架构
    """
    return match_agent.get_all_architectures()


@router.get("/knowledge-base")
async def get_knowledge_base():
    """
    获取知识库内容
    """
    return requirement_agent.get_knowledge_base()
