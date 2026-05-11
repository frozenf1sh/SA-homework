"""Match Service 请求/响应模型"""
from pydantic import BaseModel, Field


class RequirementFeatures(BaseModel):
    """需求分析特征（由 Requirement Service 产出）"""
    keywords: list[str] = Field(default_factory=list)
    scale: str = "small"
    complexity: str = "low"
    real_time: bool = False


class ArchitectureResult(BaseModel):
    """单个架构匹配结果"""
    id: str
    name: str
    score: int
    description: str
    characteristics: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    scale: str = ""
    complexity: str = ""
    real_time: bool = False


class MatchRequest(BaseModel):
    """匹配请求"""
    features: RequirementFeatures


class MatchResponse(BaseModel):
    """匹配响应"""
    architectures: list[ArchitectureResult]
    total: int


class ArchitectureInput(BaseModel):
    """新增架构请求"""
    name: str
    description: str
    characteristics: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    scale: str = "medium"
    complexity: str = "medium"
    real_time: bool = False
    suitable_scenarios: list[str] = Field(default_factory=list)


class KnowledgeGraphData(BaseModel):
    """知识图谱数据"""
    nodes: list[dict]
    relationships: list[dict]
