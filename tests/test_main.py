"""
测试用例模块
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from agents.requirement_agent import RequirementAgent
from agents.match_agent import MatchAgent
from agents.evaluation_agent import EvaluationAgent


class TestRequirementAgent:
    """
    需求分析 Agent 测试
    """

    def setup_method(self):
        self.agent = RequirementAgent()

    def test_analyze_simple_requirement(self):
        """测试简单需求分析"""
        requirement = "需要开发一个简单的web应用"
        result = self.agent.analyze(requirement)

        assert result is not None
        assert "keywords" in result
        assert "scale" in result
        assert "complexity" in result

    def test_extract_keywords(self):
        """测试关键词提取"""
        requirement = "需要分布式高可用的微服务系统"
        result = self.agent.analyze(requirement)

        assert "微服务" in result["keywords"] or "distributed" in result["keywords"]

    def test_scale_estimation(self):
        """测试规模估算"""
        requirement = "企业级大规模高并发系统"
        result = self.agent.analyze(requirement)

        assert result["scale"] == "large"

    def test_real_time_detection(self):
        """测试实时性检测"""
        requirement = "需要实时数据处理系统"
        result = self.agent.analyze(requirement)

        assert result["real_time"] is True


class TestMatchAgent:
    """
    架构匹配 Agent 测试
    """

    def setup_method(self):
        self.agent = MatchAgent()

    def test_match_microservice(self):
        """测试微服务架构匹配"""
        requirement = {
            "keywords": ["微服务", "分布式"],
            "scale": "large",
            "complexity": "high",
            "real_time": False
        }
        result = self.agent.match(requirement)

        assert len(result) > 0
        assert result[0]["name"] == "微服务架构"

    def test_match_simple_web(self):
        """测试简单Web应用匹配"""
        requirement = {
            "keywords": ["web"],
            "scale": "small",
            "complexity": "low",
            "real_time": False
        }
        result = self.agent.match(requirement)

        assert len(result) > 0

    def test_match_score_calculation(self):
        """测试匹配度计算"""
        requirement = {
            "keywords": ["web", "mvc"],
            "scale": "small",
            "complexity": "medium",
            "real_time": False
        }
        result = self.agent.match(requirement)

        for arch in result:
            assert 0 <= arch["score"] <= 100


class TestEvaluationAgent:
    """
    架构评估 Agent 测试
    """

    def setup_method(self):
        self.agent = EvaluationAgent()

    def test_evaluate_with_match(self):
        """测试有匹配结果的评估"""
        requirement = {
            "keywords": ["微服务"],
            "scale": "large",
            "complexity": "high",
            "real_time": False
        }
        architectures = [
            {"name": "微服务架构", "score": 85, "scale": "large", "complexity": "high", "characteristics": ["高可用"]}
        ]
        result = self.agent.evaluate(requirement, architectures)

        assert result["status"] == "evaluated"
        assert result["best_architecture"] == "微服务架构"
        assert "pros" in result
        assert "cons" in result
        assert "recommendations" in result

    def test_evaluate_no_match(self):
        """测试无匹配结果的评估"""
        requirement = {"keywords": [], "scale": "small", "complexity": "low"}
        architectures = []
        result = self.agent.evaluate(requirement, architectures)

        assert result["status"] == "no_match"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
