"""Evaluation Service 请求/响应模型"""
from pydantic import BaseModel, Field


class ArchitectureCandidate(BaseModel):
    """候选架构"""
    id: str = ""
    name: str
    score: int = 0
    description: str = ""
    characteristics: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    scale: str = ""
    complexity: str = ""
    real_time: bool = False


class RequirementFeatures(BaseModel):
    """需求特征"""
    original: str = ""
    keywords: list[str] = Field(default_factory=list)
    scale: str = "small"
    complexity: str = "low"
    real_time: bool = False
    requirement_type: str = "general"
    technical_points: list[str] = Field(default_factory=list)
    functional_points: list[str] = Field(default_factory=list)
    non_functional_requirements: dict = Field(default_factory=dict)


class EvaluateRequest(BaseModel):
    """评估请求"""
    features: RequirementFeatures
    architectures: list[ArchitectureCandidate]


class EvaluationResult(BaseModel):
    """评估结果"""
    status: str = "evaluated"
    best_architecture: str = ""
    confidence: int = 0
    pros: list[str] = Field(default_factory=list)
    cons: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    reasons: list[str] = Field(default_factory=list)
    rule_adjustments: list[str] = Field(default_factory=list)
    evaluation_method: str = "rule_based"


class CompareRequest(BaseModel):
    """对比矩阵请求"""
    architectures: list[ArchitectureCandidate]
    features: RequirementFeatures


class ComparisonMatrix(BaseModel):
    """架构对比矩阵"""
    dimensions: list[str]
    architectures: list[dict]
