"""架构匹配评分算法"""


class ArchitectureScorer:
    """
    计算需求特征与架构的匹配度
    评分维度：关键词(40%) + 规模(25%) + 复杂度(25%) + 实时性(10%)
    """

    SCALE_ORDER = {"small": 1, "medium": 2, "large": 3}
    COMPLEXITY_ORDER = {"low": 1, "medium": 2, "high": 3}

    def calculate_score(self, features: dict, architecture: dict) -> int:
        score = 0.0

        # 关键词匹配 (40%)
        req_keywords = set(features.get("keywords", []))
        arch_keywords = set(architecture.get("keywords", []))
        if req_keywords:
            matched = len(req_keywords & arch_keywords)
            score += (matched / len(req_keywords)) * 40

        # 规模匹配 (25%)
        score += self._dimension_score(
            features.get("scale", "small"),
            architecture.get("scale", "small"),
            self.SCALE_ORDER
        ) * 25

        # 复杂度匹配 (25%)
        score += self._dimension_score(
            features.get("complexity", "low"),
            architecture.get("complexity", "low"),
            self.COMPLEXITY_ORDER
        ) * 25

        # 实时性匹配 (10%)
        if features.get("real_time", False) == architecture.get("real_time", False):
            score += 10

        return int(min(100, score))

    @staticmethod
    def _dimension_score(req_val: str, arch_val: str, order: dict) -> float:
        req_level = order.get(req_val, 1)
        arch_level = order.get(arch_val, 1)
        diff = abs(req_level - arch_level)
        return max(0.0, 1.0 - diff * 0.3)
