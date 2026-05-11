"""规则解析器 — LLM 不可用时的 fallback"""


class RuleParser:
    """基于规则的需求文本分析"""

    FUNCTIONAL_KEYWORDS = [
        "即时通讯", "视频通话", "多人在线", "支付", "数据存储", "聊天", "通知",
        "微服务", "分布式", "高可用", "高并发", "企业级", "大规模", "容错",
        "电商", "物联网", "流处理", "搜索", "推荐", "监控",
    ]

    TECH_KEYWORDS = [
        "web", "api", "database", "cache", "microservice",
        "distributed", "realtime", "batch", "ai", "ml",
        "mqtt", "websocket", "grpc", "graphql", "rest",
    ]

    SCALE_LARGE = ["企业", "大规模", "百万", "高并发", "万人", "海量"]
    SCALE_MEDIUM = ["中等", "团队", "数千", "中型"]

    COMPLEXITY_HIGH = ["复杂", "多层", "分布式", "高可用", "容错", "多模块"]
    COMPLEXITY_LOW = ["简单", "基础", "单层", "轻量"]

    REALTIME_KEYWORDS = ["实时", "realtime", "即时", "流处理", "即时通讯", "低延迟"]

    TYPE_RULES = [
        (["web", "网站", "前端", "页面"], "web_application"),
        (["api", "接口", "服务", "后端"], "api_service"),
        (["数据", "分析", "报表", "ETL"], "data_processing"),
        (["ai", "机器学习", "模型", "深度学习"], "ai_application"),
        (["即时通讯", "聊天", "消息", "IM"], "realtime_communication"),
    ]

    def parse(self, text: str) -> dict:
        text_lower = text.lower()
        return {
            "keywords": self._extract_keywords(text, text_lower),
            "scale": self._estimate_scale(text_lower),
            "complexity": self._estimate_complexity(text_lower),
            "real_time": self._check_realtime(text_lower),
            "requirement_type": self._classify_type(text_lower),
        }

    def _extract_keywords(self, text: str, text_lower: str) -> list[str]:
        kws = []
        for k in self.FUNCTIONAL_KEYWORDS:
            if k in text:
                kws.append(k)
        for k in self.TECH_KEYWORDS:
            if k in text_lower:
                kws.append(k)
        return kws

    def _estimate_scale(self, t: str) -> str:
        if any(w in t for w in self.SCALE_LARGE):
            return "large"
        if any(w in t for w in self.SCALE_MEDIUM):
            return "medium"
        return "small"

    def _estimate_complexity(self, t: str) -> str:
        if any(w in t for w in self.COMPLEXITY_HIGH):
            return "high"
        if any(w in t for w in self.COMPLEXITY_LOW):
            return "low"
        return "medium"

    def _check_realtime(self, t: str) -> bool:
        return any(w in t for w in self.REALTIME_KEYWORDS)

    def _classify_type(self, t: str) -> str:
        for keywords, rtype in self.TYPE_RULES:
            if any(k in t for k in keywords):
                return rtype
        return "general"
