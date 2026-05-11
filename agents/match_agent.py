"""
架构匹配 Agent
负责根据需求匹配最适合的软件架构
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.utils import load_knowledge_base


class MatchAgent:
    """
    架构匹配代理
    """

    def __init__(self):
        self.name = "MatchAgent"
        self.knowledge_base = load_knowledge_base()
        self.architectures = self.knowledge_base.get("architectures", [])

    def match(self, requirement_analysis: dict) -> list:
        """
        根据需求分析结果匹配架构

        Args:
            requirement_analysis: 需求分析结果

        Returns:
            list: 匹配的架构列表，按匹配度排序
        """
        matched_architectures = []

        for arch in self.architectures:
            score = self._calculate_match_score(requirement_analysis, arch)
            if score > 30:  # 只返回匹配度 > 30% 的架构
                matched_architectures.append({
                    "id": arch.get("id"),
                    "name": arch.get("name"),
                    "score": score,
                    "description": arch.get("description"),
                    "characteristics": arch.get("characteristics", [])
                })

        # 按匹配度排序
        matched_architectures.sort(key=lambda x: x["score"], reverse=True)
        return matched_architectures

    def _calculate_match_score(self, requirement: dict, architecture: dict) -> int:
        """
        计算需求与架构的匹配度分数

        Args:
            requirement: 需求分析结果
            architecture: 架构信息

        Returns:
            int: 匹配度分数 (0-100)
        """
        score = 0
        keywords = requirement.get("keywords", [])
        scale = requirement.get("scale", "small")
        complexity = requirement.get("complexity", "low")
        is_real_time = requirement.get("real_time", False)

        arch_keywords = architecture.get("keywords", [])
        arch_scale = architecture.get("scale", "small")
        arch_complexity = architecture.get("complexity", "low")
        arch_realtime = architecture.get("real_time", False)

        # 关键词匹配
        keyword_matches = len(set(keywords) & set(arch_keywords))
        if keywords:
            score += (keyword_matches / len(keywords)) * 40

        # 规模匹配
        scale_match = self._scale_match_score(scale, arch_scale)
        score += scale_match * 25

        # 复杂度匹配
        complexity_match = self._complexity_match_score(complexity, arch_complexity)
        score += complexity_match * 25

        # 实时性匹配
        if is_real_time == arch_realtime:
            score += 10

        return int(min(100, score))

    def _scale_match_score(self, req_scale: str, arch_scale: str) -> float:
        """
        计算规模匹配分数
        """
        scale_order = {"small": 1, "medium": 2, "large": 3}
        req_level = scale_order.get(req_scale, 1)
        arch_level = scale_order.get(arch_scale, 1)

        diff = abs(req_level - arch_level)
        return max(0, 1 - diff * 0.3)

    def _complexity_match_score(self, req_complexity: str, arch_complexity: str) -> float:
        """
        计算复杂度匹配分数
        """
        complexity_order = {"low": 1, "medium": 2, "high": 3}
        req_level = complexity_order.get(req_complexity, 1)
        arch_level = complexity_order.get(arch_complexity, 1)

        diff = abs(req_level - arch_level)
        return max(0, 1 - diff * 0.3)

    def get_all_architectures(self) -> list:
        """
        获取所有可用架构
        """
        return self.architectures

    def architectures_dict(self) -> dict:
        """
        获取架构字典（id -> 架构信息）
        """
        return {arch["id"]: arch for arch in self.architectures}
