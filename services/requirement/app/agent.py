"""Requirement Agent — 需求分析智能体"""
import logging
from .llm_client import llm_client
from .rule_parser import RuleParser
from .schemas import RequirementFeatures

logger = logging.getLogger(__name__)


class RequirementAgent:
    """
    需求分析 Agent
    策略: LLM 优先 → 规则 fallback
    """

    def __init__(self):
        self.rule_parser = RuleParser()

    def parse(self, requirement: str) -> RequirementFeatures:
        # 1. 尝试 LLM 分析
        if llm_client.is_available:
            llm_result = llm_client.analyze_requirement(requirement)
            if llm_result is not None:
                logger.info("LLM analysis succeeded")
                return RequirementFeatures(
                    original=requirement,
                    keywords=llm_result.get("keywords", []),
                    scale=llm_result.get("scale", "small"),
                    complexity=llm_result.get("complexity", "medium"),
                    real_time=llm_result.get("real_time", False),
                    requirement_type=llm_result.get("requirement_type", "general"),
                    technical_points=llm_result.get("technical_points", []),
                    functional_points=llm_result.get("functional_points", []),
                    non_functional_requirements=llm_result.get("non_functional_requirements", {}),
                    analysis_method="llm",
                )

        # 2. Fallback: 规则解析
        logger.info("Using rule-based parsing")
        rule_result = self.rule_parser.parse(requirement)
        return RequirementFeatures(
            original=requirement,
            keywords=rule_result["keywords"],
            scale=rule_result["scale"],
            complexity=rule_result["complexity"],
            real_time=rule_result["real_time"],
            requirement_type=rule_result["requirement_type"],
            analysis_method="rule_based",
        )
