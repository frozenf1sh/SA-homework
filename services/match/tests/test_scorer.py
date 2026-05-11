"""ArchitectureScorer 单元测试"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.scorer import ArchitectureScorer


class TestArchitectureScorer:
    def setup_method(self):
        self.scorer = ArchitectureScorer()

    def test_perfect_match(self):
        features = {"keywords": ["微服务", "分布式"], "scale": "large", "complexity": "high", "real_time": False}
        arch = {"keywords": ["微服务", "分布式", "高可用"], "scale": "large", "complexity": "high", "real_time": False}
        score = self.scorer.calculate_score(features, arch)
        assert score >= 90

    def test_no_match(self):
        features = {"keywords": ["实时", "流处理"], "scale": "small", "complexity": "low", "real_time": True}
        arch = {"keywords": ["微服务", "分布式"], "scale": "large", "complexity": "high", "real_time": False}
        score = self.scorer.calculate_score(features, arch)
        assert score < 50

    def test_partial_keyword_match(self):
        features = {"keywords": ["web", "mvc", "分层"], "scale": "small", "complexity": "medium", "real_time": False}
        arch = {"keywords": ["web", "mvc"], "scale": "small", "complexity": "medium", "real_time": False}
        score = self.scorer.calculate_score(features, arch)
        assert 50 < score < 100

    def test_empty_keywords(self):
        features = {"keywords": [], "scale": "medium", "complexity": "medium", "real_time": False}
        arch = {"keywords": ["web"], "scale": "medium", "complexity": "medium", "real_time": False}
        score = self.scorer.calculate_score(features, arch)
        assert score == 60  # 25 + 25 + 10

    def test_realtime_mismatch_penalty(self):
        features = {"keywords": [], "scale": "medium", "complexity": "medium", "real_time": True}
        arch = {"keywords": [], "scale": "medium", "complexity": "medium", "real_time": False}
        score = self.scorer.calculate_score(features, arch)
        assert score == 50  # 25 + 25, no realtime bonus

    def test_score_range(self):
        features = {"keywords": ["any"], "scale": "small", "complexity": "low", "real_time": False}
        arch = {"keywords": ["other"], "scale": "large", "complexity": "high", "real_time": True}
        score = self.scorer.calculate_score(features, arch)
        assert 0 <= score <= 100
