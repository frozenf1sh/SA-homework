"""Requirement Service 请求/响应模型"""
from pydantic import BaseModel, Field


class ParseRequest(BaseModel):
    """需求解析请求"""
    requirement: str


class RequirementFeatures(BaseModel):
    """结构化需求特征"""
    original: str = ""
    keywords: list[str] = Field(default_factory=list)
    scale: str = "small"
    complexity: str = "low"
    real_time: bool = False
    requirement_type: str = "general"
    technical_points: list[str] = Field(default_factory=list)
    functional_points: list[str] = Field(default_factory=list)
    non_functional_requirements: dict = Field(default_factory=dict)
    analysis_method: str = "rule_based"


class ParseResponse(BaseModel):
    """需求解析响应"""
    features: RequirementFeatures
    llm_enabled: bool = False
