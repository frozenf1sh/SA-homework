"""RuleParser 单元测试"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.rule_parser import RuleParser


class TestRuleParser:
    def setup_method(self):
        self.parser = RuleParser()

    def test_large_scale_detection(self):
        result = self.parser.parse("企业级大规模高并发系统")
        assert result["scale"] == "large"

    def test_small_scale_default(self):
        result = self.parser.parse("一个简单的工具")
        assert result["scale"] == "small"

    def test_high_complexity(self):
        result = self.parser.parse("需要分布式高可用容错机制")
        assert result["complexity"] == "high"

    def test_low_complexity(self):
        result = self.parser.parse("简单的基础应用")
        assert result["complexity"] == "low"

    def test_realtime_true(self):
        result = self.parser.parse("需要实时数据处理的即时通讯系统")
        assert result["real_time"] is True

    def test_realtime_false(self):
        result = self.parser.parse("一个普通的管理后台")
        assert result["real_time"] is False

    def test_keyword_extraction_chinese(self):
        result = self.parser.parse("需要分布式高可用的微服务系统")
        assert "微服务" in result["keywords"]
        assert "分布式" in result["keywords"]
        assert "高可用" in result["keywords"]

    def test_keyword_extraction_english(self):
        result = self.parser.parse("Build a web API with database caching")
        assert "web" in result["keywords"]
        assert "api" in result["keywords"]
        assert "database" in result["keywords"]
        assert "cache" in result["keywords"]

    def test_type_web(self):
        result = self.parser.parse("开发一个web网站")
        assert result["requirement_type"] == "web_application"

    def test_type_realtime(self):
        result = self.parser.parse("开发即时通讯聊天系统")
        assert result["requirement_type"] == "realtime_communication"

    def test_type_data(self):
        result = self.parser.parse("数据分析报表平台")
        assert result["requirement_type"] == "data_processing"

    def test_type_ai(self):
        result = self.parser.parse("机器学习模型训练平台")
        assert result["requirement_type"] == "ai_application"

    def test_type_general(self):
        result = self.parser.parse("一个工具")
        assert result["requirement_type"] == "general"
