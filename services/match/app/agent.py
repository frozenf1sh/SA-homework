"""Match Agent — 架构匹配智能体"""
import logging
from .neo4j_client import neo4j_client
from .scorer import ArchitectureScorer
from .schemas import RequirementFeatures, ArchitectureResult

logger = logging.getLogger(__name__)


class MatchAgent:
    """
    架构匹配 Agent
    从 Neo4j 知识图谱查询架构，计算匹配度
    """

    def __init__(self):
        self.scorer = ArchitectureScorer()

    def match(self, features: RequirementFeatures) -> list[ArchitectureResult]:
        features_dict = features.model_dump()

        # 优先用关键词从图中检索，无结果则 fallback 到全量
        architectures = []
        if not neo4j_client.is_connected:
            logger.warning("Neo4j not connected, returning empty results")
            return []

        if features.keywords:
            architectures = neo4j_client.search_by_keywords(features.keywords)

        if not architectures:
            architectures = neo4j_client.get_all_architectures()

        results = []
        for arch in architectures:
            score = self.scorer.calculate_score(features_dict, arch)
            if score > 30:
                results.append(ArchitectureResult(
                    id=arch["id"],
                    name=arch["name"],
                    score=score,
                    description=arch.get("description", ""),
                    characteristics=arch.get("characteristics", []),
                    keywords=arch.get("keywords", []),
                    scale=arch.get("scale", ""),
                    complexity=arch.get("complexity", ""),
                    real_time=arch.get("real_time", False),
                ))

        results.sort(key=lambda x: x.score, reverse=True)
        return results

    def get_all_architectures(self) -> list[dict]:
        if not neo4j_client.is_connected:
            return []
        return neo4j_client.get_all_architectures()

    def get_related(self, arch_id: str) -> list[dict]:
        if not neo4j_client.is_connected:
            return []
        return neo4j_client.get_related_architectures(arch_id)
