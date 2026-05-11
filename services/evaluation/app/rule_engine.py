"""
规则引擎 — 基于预定义规则校验和调整架构推荐
实现"规则引擎 + LLM 协同推理"
"""
import logging

logger = logging.getLogger(__name__)


class Rule:
    """单条规则"""
    def __init__(self, name: str, priority: int, condition, action, description: str = ""):
        self.name = name
        self.priority = priority
        self.condition = condition
        self.action = action
        self.description = description


class RuleEngine:
    """
    轻量规则引擎
    - 对候选架构列表进行分数调整（boost/penalize）
    - 输出调整说明（决策溯源）
    """

    def __init__(self):
        self.rules = self._build_rules()
        self.rules.sort(key=lambda r: r.priority, reverse=True)

    def apply(self, features: dict, architectures: list[dict]) -> tuple[list[dict], list[str]]:
        """
        对架构列表应用规则引擎，返回调整后的架构列表和调整记录。
        features: 需求特征 dict
        architectures: 候选架构 list[dict]，每个含 name/score 等字段
        返回: (调整后的架构列表, 调整说明列表)
        """
        adjustments = []
        arch_map = {a["name"]: a for a in architectures}

        ctx = {
            "keywords": features.get("keywords", []),
            "scale": features.get("scale", "small"),
            "complexity": features.get("complexity", "low"),
            "real_time": features.get("real_time", False),
            "requirement_type": features.get("requirement_type", "general"),
        }

        for rule in self.rules:
            try:
                if rule.condition(ctx):
                    result = rule.action(ctx, arch_map)
                    if result:
                        adjustments.append(f"[{rule.name}] {result}")
                        logger.info("Rule fired: %s -> %s", rule.name, result)
            except Exception as e:
                logger.warning("Rule %s failed: %s", rule.name, e)

        # 重新排序
        adjusted = sorted(arch_map.values(), key=lambda a: a.get("score", 0), reverse=True)
        return adjusted, adjustments

    @staticmethod
    def _boost(arch_map: dict, name: str, delta: int) -> str | None:
        if name in arch_map:
            old = arch_map[name].get("score", 0)
            arch_map[name]["score"] = min(100, old + delta)
            return f"{name} +{delta}分 ({old} → {arch_map[name]['score']})"
        return None

    @staticmethod
    def _penalize(arch_map: dict, name: str, delta: int) -> str | None:
        if name in arch_map:
            old = arch_map[name].get("score", 0)
            arch_map[name]["score"] = max(0, old - delta)
            return f"{name} -{delta}分 ({old} → {arch_map[name]['score']})"
        return None

    def _build_rules(self) -> list[Rule]:
        return [
            Rule(
                name="高并发场景优选事件驱动",
                priority=10,
                condition=lambda ctx: "高并发" in ctx["keywords"] and ctx["real_time"],
                action=lambda ctx, am: self._boost(am, "事件驱动架构", 15),
                description="高并发+实时场景下事件驱动架构有天然优势",
            ),
            Rule(
                name="大规模系统优选微服务",
                priority=9,
                condition=lambda ctx: ctx["scale"] == "large",
                action=lambda ctx, am: self._boost(am, "微服务架构", 10),
                description="大规模系统适合微服务拆分",
            ),
            Rule(
                name="简单项目抑制过度设计",
                priority=9,
                condition=lambda ctx: ctx["scale"] == "small" and ctx["complexity"] == "low",
                action=lambda ctx, am: self._penalize(am, "微服务架构", 20),
                description="小型简单项目使用微服务是过度设计",
            ),
            Rule(
                name="实时通讯优选事件驱动",
                priority=8,
                condition=lambda ctx: ctx["requirement_type"] == "realtime_communication",
                action=lambda ctx, am: self._boost(am, "事件驱动架构", 12),
                description="即时通讯类需求适合事件驱动架构",
            ),
            Rule(
                name="实时通讯优选响应式",
                priority=7,
                condition=lambda ctx: ctx["requirement_type"] == "realtime_communication",
                action=lambda ctx, am: self._boost(am, "响应式架构", 10),
                description="响应式架构适合异步消息处理",
            ),
            Rule(
                name="复杂业务优选DDD",
                priority=7,
                condition=lambda ctx: ctx["complexity"] == "high" and "复杂业务" in ctx["keywords"],
                action=lambda ctx, am: self._boost(am, "DDD领域驱动设计", 12),
                description="复杂业务逻辑适合DDD建模",
            ),
            Rule(
                name="Web应用优选MVC",
                priority=6,
                condition=lambda ctx: ctx["requirement_type"] == "web_application" and ctx["scale"] != "large",
                action=lambda ctx, am: self._boost(am, "MVC架构", 10),
                description="中小型Web应用适合MVC架构",
            ),
            Rule(
                name="AI应用考虑Serverless",
                priority=5,
                condition=lambda ctx: ctx["requirement_type"] == "ai_application" and ctx["scale"] != "large",
                action=lambda ctx, am: self._boost(am, "Serverless架构", 8),
                description="AI推理服务适合按需执行的Serverless模式",
            ),
            Rule(
                name="数据密集型考虑CQRS",
                priority=5,
                condition=lambda ctx: ctx["requirement_type"] == "data_processing" and ctx["complexity"] == "high",
                action=lambda ctx, am: self._boost(am, "CQRS架构", 10),
                description="高复杂度数据处理适合读写分离",
            ),
            Rule(
                name="容器化关键词优选云原生",
                priority=5,
                condition=lambda ctx: any(k in ctx["keywords"] for k in ["容器化", "kubernetes", "docker", "云原生"]),
                action=lambda ctx, am: self._boost(am, "云原生架构", 12),
                description="明确提到容器化需求时优选云原生",
            ),
        ]
