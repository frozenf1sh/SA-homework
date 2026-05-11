"""Evaluation Agent — 评估决策智能体"""
import logging
from .llm_evaluator import llm_evaluator
from .rule_engine import RuleEngine
from .comparison import generate_comparison_matrix
from .schemas import EvaluateRequest, EvaluationResult

logger = logging.getLogger(__name__)

SCALE_ORDER = {"small": 1, "medium": 2, "large": 3}
COMPLEXITY_ORDER = {"low": 1, "medium": 2, "high": 3}


class EvaluationAgent:
    """
    评估 Agent
    策略: LLM 生成初始评估 → 规则引擎校验/调整 → 合并输出
    """

    def __init__(self):
        self.rule_engine = RuleEngine()

    def evaluate(self, request: EvaluateRequest) -> EvaluationResult:
        features = request.features.model_dump()
        archs = [a.model_dump() for a in request.architectures]

        if not archs:
            return EvaluationResult(
                status="no_match",
                recommendations=["未找到匹配的架构方案，请尝试调整需求描述"],
            )

        # Step 1: 规则引擎调整分数
        adjusted_archs, rule_adjustments = self.rule_engine.apply(features, archs)
        best = adjusted_archs[0] if adjusted_archs else archs[0]

        # Step 2: LLM 评估
        if llm_evaluator.is_available:
            llm_result = llm_evaluator.evaluate(
                features.get("original", ""), features, adjusted_archs[:5]
            )
            if llm_result:
                return EvaluationResult(
                    status="evaluated",
                    best_architecture=llm_result.get("recommended_architecture", best.get("name", "")),
                    confidence=best.get("score", 0),
                    pros=llm_result.get("pros", []),
                    cons=llm_result.get("cons", []),
                    recommendations=llm_result.get("suggestions", []),
                    reasons=llm_result.get("recommendation_reasons", []),
                    rule_adjustments=rule_adjustments,
                    evaluation_method="llm+rules",
                )

        # Step 3: Fallback 规则评估
        pros = self._extract_pros(best, features)
        cons = self._extract_cons(best, features)
        recommendations = self._generate_recommendations(best, features)

        return EvaluationResult(
            status="evaluated",
            best_architecture=best.get("name", ""),
            confidence=best.get("score", 0),
            pros=pros,
            cons=cons,
            recommendations=recommendations,
            rule_adjustments=rule_adjustments,
            evaluation_method="rules",
        )

    @staticmethod
    def _extract_pros(arch: dict, features: dict) -> list[str]:
        pros = []
        if arch.get("scale") == features.get("scale"):
            pros.append("规模匹配度高")
        if arch.get("complexity") == features.get("complexity"):
            pros.append("复杂度适中")
        if features.get("real_time") and arch.get("real_time"):
            pros.append("支持实时处理")
        for c in arch.get("characteristics", [])[:3]:
            pros.append(c)
        return pros

    @staticmethod
    def _extract_cons(arch: dict, features: dict) -> list[str]:
        cons = []
        sd = abs(SCALE_ORDER.get(features.get("scale", "small"), 1) - SCALE_ORDER.get(arch.get("scale", "small"), 1))
        cd = abs(COMPLEXITY_ORDER.get(features.get("complexity", "low"), 1) - COMPLEXITY_ORDER.get(arch.get("complexity", "low"), 1))
        if sd > 1:
            cons.append("架构规模可能超出实际需求")
        if cd > 1:
            cons.append("架构复杂度较高，维护成本增加")
        return cons

    @staticmethod
    def _generate_recommendations(arch: dict, features: dict) -> list[str]:
        recs = [f"推荐使用 {arch.get('name', '?')} 架构，匹配度为 {arch.get('score', 0)}%"]
        if features.get("scale") == "large":
            recs.append("建议采用分布式部署方案")
        if features.get("real_time"):
            recs.append("建议配置消息队列和缓存层以提高响应速度")
        if features.get("complexity") == "high":
            recs.append("建议引入自动化测试和CI/CD流程")
        return recs
