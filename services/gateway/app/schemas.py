"""Gateway Service 请求/响应模型"""
from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    """用户分析请求"""
    requirement: str


class RequirementFeatures(BaseModel):
    """需求特征（来自 Requirement Service）"""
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


class ArchitectureCandidate(BaseModel):
    """架构候选（来自 Match Service）"""
    id: str = ""
    name: str = ""
    score: int = 0
    description: str = ""
    characteristics: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    scale: str = ""
    complexity: str = ""
    real_time: bool = False


class EvaluationResult(BaseModel):
    """评估结果（来自 Evaluation Service）"""
    status: str = "evaluated"
    best_architecture: str = ""
    confidence: int = 0
    pros: list[str] = Field(default_factory=list)
    cons: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    reasons: list[str] = Field(default_factory=list)
    rule_adjustments: list[str] = Field(default_factory=list)
    evaluation_method: str = "rule_based"


class ComparisonMatrix(BaseModel):
    """对比矩阵"""
    dimensions: list[str] = Field(default_factory=list)
    architectures: list[dict] = Field(default_factory=list)


class AnalyzeResponse(BaseModel):
    """完整分析响应（聚合三个服务结果）"""
    analysis: RequirementFeatures
    architectures: list[ArchitectureCandidate]
    evaluation: EvaluationResult
    comparison: ComparisonMatrix | None = None
    llm_enabled: bool = False
    pipeline: list[str] = Field(default_factory=list)


class ServiceHealth(BaseModel):
    """单个服务健康状态"""
    service: str
    status: str
    details: dict = Field(default_factory=dict)


class SystemStatus(BaseModel):
    """系统总状态"""
    gateway: str = "ok"
    services: list[ServiceHealth] = Field(default_factory=list)
    all_healthy: bool = False
