"""
评估 Agent
负责评估架构方案的可行性和优缺点
集成大语言模型生成智能评估
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.utils import load_knowledge_base
from backend.llm_service import llm_agent


class EvaluationAgent:
    """
    架构评估代理
    支持 LLM 智能评估和规则评估两种模式
    """

    def __init__(self):
        self.name = "EvaluationAgent"
        self.knowledge_base = load_knowledge_base()
        self.use_llm = llm_agent.is_available()

    def evaluate(self, requirement_analysis: dict, architectures: list) -> dict:
        """
        评估架构方案
        优先使用 LLM 生成评估，fallback 到规则评估

        Args:
            requirement_analysis: 需求分析结果
            architectures: 匹配的架构列表

        Returns:
            dict: 评估结果
        """
        if not architectures:
            return {
                "status": "no_match",
                "recommendation": "未找到匹配的架构方案，请尝试调整需求描述"
            }

        best_architecture = architectures[0]
        requirement_text = requirement_analysis.get("original", "")

        # 尝试使用 LLM 评估
        if self.use_llm:
            try:
                llm_result = llm_agent.generate_architecture_recommendation(
                    requirement_text,
                    requirement_analysis
                )
                if "error" not in llm_result:
                    return {
                        "status": "evaluated",
                        "best_architecture": llm_result.get("recommended_architecture", best_architecture.get("name")),
                        "confidence": best_architecture.get("score"),
                        "pros": llm_result.get("pros", []),
                        "cons": llm_result.get("cons", []),
                        "recommendations": llm_result.get("suggestions", []),
                        "reasons": llm_result.get("recommendation_reasons", []),
                        "evaluation_method": "llm"
                    }
            except Exception as e:
                print(f"LLM evaluation failed, fallback to rule-based: {e}")

        # Fallback: 使用规则评估
        pros = self._extract_pros(best_architecture, requirement_analysis)
        cons = self._extract_cons(best_architecture, requirement_analysis)
        recommendations = self._generate_recommendations(best_architecture, requirement_analysis)

        return {
            "status": "evaluated",
            "best_architecture": best_architecture.get("name"),
            "confidence": best_architecture.get("score"),
            "pros": pros,
            "cons": cons,
            "recommendations": recommendations,
            "evaluation_method": "rule_based"
        }

    def explain_architecture(self, architecture_name: str, requirement: str) -> str:
        """
        使用 LLM 解释为什么适合某个架构
        """
        if self.use_llm:
            return llm_agent.explain_architecture(architecture_name, requirement)
        return "LLM 未启用，无法提供详细解释"

    def _extract_pros(self, architecture: dict, requirement: dict) -> list:
        """
        提取架构优点
        """
        pros = []
        scale = requirement.get("scale", "small")
        complexity = requirement.get("complexity", "low")

        if architecture.get("scale") == scale:
            pros.append("规模匹配度高")

        if architecture.get("complexity") == complexity:
            pros.append("复杂度适中")

        if requirement.get("real_time") and architecture.get("real_time"):
            pros.append("支持实时处理")

        pros.extend(architecture.get("characteristics", [])[:3])
        return pros

    def _extract_cons(self, architecture: dict, requirement: dict) -> list:
        """
        提取架构缺点
        """
        cons = []
        scale_diff = self._scale_difference(requirement.get("scale"), architecture.get("scale"))
        complexity_diff = self._complexity_difference(requirement.get("complexity"), architecture.get("complexity"))

        if scale_diff > 1:
            cons.append("架构规模可能超出实际需求")

        if complexity_diff > 1:
            cons.append("架构复杂度较高，维护成本增加")

        return cons

    def _scale_difference(self, req_scale: str, arch_scale: str) -> int:
        """
        计算规模差异
        """
        scale_order = {"small": 1, "medium": 2, "large": 3}
        return abs(scale_order.get(req_scale, 1) - scale_order.get(arch_scale, 1))

    def _complexity_difference(self, req_complexity: str, arch_complexity: str) -> int:
        """
        计算复杂度差异
        """
        complexity_order = {"low": 1, "medium": 2, "high": 3}
        return abs(complexity_order.get(req_complexity, 1) - complexity_order.get(arch_complexity, 1))

    def _generate_recommendations(self, architecture: dict, requirement: dict) -> list:
        """
        生成架构选择建议
        """
        recommendations = []

        recommendations.append(
            f"推荐使用 {architecture.get('name')} 架构，匹配度为 {architecture.get('score')}%"
        )

        if requirement.get("scale") == "large":
            recommendations.append("建议采用分布式部署方案")

        if requirement.get("real_time"):
            recommendations.append("建议配置消息队列和缓存层以提高响应速度")

        if requirement.get("complexity") == "high":
            recommendations.append("建议引入自动化测试和CI/CD流程")

        return recommendations
