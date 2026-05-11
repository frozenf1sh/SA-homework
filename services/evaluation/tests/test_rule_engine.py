"""RuleEngine 单元测试"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.rule_engine import RuleEngine


class TestRuleEngine:
    def setup_method(self):
        self.engine = RuleEngine()

    def test_high_concurrency_boosts_event_driven(self):
        features = {"keywords": ["高并发"], "scale": "medium", "complexity": "medium", "real_time": True, "requirement_type": "general"}
        archs = [
            {"name": "事件驱动架构", "score": 60},
            {"name": "微服务架构", "score": 50},
        ]
        adjusted, adjustments = self.engine.apply(features, archs)
        ed = next(a for a in adjusted if a["name"] == "事件驱动架构")
        assert ed["score"] == 75  # 60 + 15
        assert any("事件驱动架构" in a for a in adjustments)

    def test_large_scale_boosts_microservice(self):
        features = {"keywords": [], "scale": "large", "complexity": "high", "real_time": False, "requirement_type": "general"}
        archs = [{"name": "微服务架构", "score": 50}]
        adjusted, adjustments = self.engine.apply(features, archs)
        assert adjusted[0]["score"] == 60  # 50 + 10

    def test_small_simple_penalizes_microservice(self):
        features = {"keywords": [], "scale": "small", "complexity": "low", "real_time": False, "requirement_type": "general"}
        archs = [{"name": "微服务架构", "score": 50}, {"name": "单体架构", "score": 40}]
        adjusted, adjustments = self.engine.apply(features, archs)
        ms = next(a for a in adjusted if a["name"] == "微服务架构")
        assert ms["score"] == 30  # 50 - 20

    def test_realtime_comm_boosts_event_and_reactive(self):
        features = {"keywords": [], "scale": "medium", "complexity": "medium", "real_time": False, "requirement_type": "realtime_communication"}
        archs = [
            {"name": "事件驱动架构", "score": 50},
            {"name": "响应式架构", "score": 50},
        ]
        adjusted, adjustments = self.engine.apply(features, archs)
        ed = next(a for a in adjusted if a["name"] == "事件驱动架构")
        rx = next(a for a in adjusted if a["name"] == "响应式架构")
        assert ed["score"] == 62  # +12
        assert rx["score"] == 60  # +10

    def test_score_capped_at_100(self):
        features = {"keywords": ["高并发"], "scale": "large", "complexity": "high", "real_time": True, "requirement_type": "realtime_communication"}
        archs = [{"name": "事件驱动架构", "score": 95}]
        adjusted, _ = self.engine.apply(features, archs)
        assert adjusted[0]["score"] <= 100

    def test_no_rules_fire_on_neutral_input(self):
        features = {"keywords": [], "scale": "medium", "complexity": "medium", "real_time": False, "requirement_type": "general"}
        archs = [{"name": "分层架构", "score": 50}]
        adjusted, adjustments = self.engine.apply(features, archs)
        assert adjusted[0]["score"] == 50
        assert len(adjustments) == 0
