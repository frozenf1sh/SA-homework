"""
需求分析 Agent
负责理解和分析用户输入的软件需求
集成大语言模型进行语义理解
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.utils import load_knowledge_base
from backend.llm_service import llm_agent


class RequirementAgent:
    """
    需求分析代理
    支持 LLM 语义理解和规则匹配两种模式
    """

    def __init__(self):
        self.name = "RequirementAgent"
        self.knowledge_base = load_knowledge_base()
        self.use_llm = llm_agent.is_available()

        # 中文功能关键词，用于匹配用户输入的功能点
        self.functional_keywords = [
            "即时通讯", "视频通话", "多人在线", "支付", "数据存储", "聊天", "通知",
            "微服务", "分布式", "高可用", "高并发", "企业级", "大规模", "容错"
        ]

        # 英文技术关键词，用于匹配技术点
        self.technology_keywords = [
            "web", "api", "database", "cache", "microservice",
            "distributed", "realtime", "batch", "ai", "ml", "mqtt", "websocket"
        ]

    def analyze(self, requirement: str) -> dict:
        """
        分析需求文本，返回结构化的需求信息
        优先使用 LLM，fallback 到规则匹配
        """
        # 尝试使用 LLM 分析
        if self.use_llm:
            try:
                llm_result = llm_agent.analyze_requirement_with_llm(requirement)
                if "error" not in llm_result:
                    # LLM 分析成功，补充原始需求字段
                    return {
                        "original": requirement,
                        "keywords": llm_result.get("keywords", []),
                        "scale": llm_result.get("scale", "small"),
                        "complexity": llm_result.get("complexity", "medium"),
                        "real_time": llm_result.get("real_time", False),
                        "type": llm_result.get("requirement_type", "general"),
                        "technical_points": llm_result.get("technical_points", []),
                        "functional_points": llm_result.get("functional_points", []),
                        "non_functional_requirements": llm_result.get("non_functional_requirements", {}),
                        "analysis_method": "llm"
                    }
            except Exception as e:
                print(f"LLM analysis failed, fallback to rule-based: {e}")

        # Fallback: 使用规则匹配
        keywords = self._extract_keywords(requirement)
        scale = self._estimate_scale(requirement)
        complexity = self._estimate_complexity(requirement)
        real_time = self._check_real_time(requirement)

        return {
            "original": requirement,
            "keywords": keywords,
            "scale": scale,
            "complexity": complexity,
            "real_time": real_time,
            "type": self._classify_requirement_type(requirement),
            "analysis_method": "rule_based"
        }

    def parse_requirement(self, requirement: str) -> dict:
        """
        解析需求文本 (analyze 的别名)
        """
        return self.analyze(requirement)

    def explain_architecture(self, architecture_name: str, requirement: str) -> str:
        """
        使用 LLM 解释为什么适合某个架构
        """
        if self.use_llm:
            return llm_agent.explain_architecture(architecture_name, requirement)
        return "LLM 未启用，无法提供详细解释"

    def _extract_keywords(self, text: str) -> list:
        """
        提取关键词（包含中文功能词和英文技术词）
        """
        keywords = []

        # 中文功能关键词匹配
        for kw in self.functional_keywords:
            if kw in text:
                keywords.append(kw)

        # 英文技术关键词匹配（小写匹配）
        text_lower = text.lower()
        for kw in self.technology_keywords:
            if kw in text_lower:
                keywords.append(kw)

        return keywords

    def _estimate_scale(self, text: str) -> str:
        """
        估算系统规模
        """
        text_lower = text.lower()
        if any(w in text_lower for w in ["企业", "大规模", "百万", "高并发", "万人"]):
            return "large"
        elif any(w in text_lower for w in ["中等", "团队", "数千"]):
            return "medium"
        return "small"

    def _estimate_complexity(self, text: str) -> str:
        """
        估算复杂度
        """
        text_lower = text.lower()
        if any(w in text_lower for w in ["复杂", "多层", "分布式", "高可用", "容错"]):
            return "high"
        elif any(w in text_lower for w in ["简单", "基础", "单层"]):
            return "low"
        return "medium"

    def _check_real_time(self, text: str) -> bool:
        """
        检查是否需要实时处理
        """
        text_lower = text.lower()
        return any(w in text_lower for w in ["实时", "realtime", "即时", "流处理", "即时通讯"])

    def _classify_requirement_type(self, text: str) -> str:
        """
        分类需求类型
        """
        text_lower = text.lower()
        if "web" in text_lower or "网站" in text_lower:
            return "web_application"
        elif "api" in text_lower or "服务" in text_lower:
            return "api_service"
        elif "数据" in text_lower or "分析" in text_lower:
            return "data_processing"
        elif "ai" in text_lower or "机器学习" in text_lower:
            return "ai_application"
        elif "即时通讯" in text_lower or "聊天" in text_lower:
            return "realtime_communication"
        return "general"

    def get_knowledge_base(self) -> dict:
        """
        获取知识库内容
        """
        return self.knowledge_base