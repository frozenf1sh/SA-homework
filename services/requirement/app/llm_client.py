"""LLM 客户端 — 封装大语言模型调用"""
import json
import logging
from openai import OpenAI

from .config import LLM_API_KEY, LLM_MODEL, LLM_BASE_URL

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """你是一个专业的软件架构顾问。请分析用户需求，提取以下结构化信息：

1. keywords: 技术关键词列表（如微服务、分布式、实时等）
2. scale: 系统规模 (small/medium/large)
3. complexity: 复杂度 (low/medium/high)
4. real_time: 是否需要实时处理 (true/false)
5. requirement_type: 需求类型 (web_application/api_service/data_processing/ai_application/realtime_communication/general)
6. technical_points: 技术要点列表
7. functional_points: 功能需求列表
8. non_functional_requirements: 非功能需求字典（性能、安全、可用性等）

请用 JSON 格式输出，不要包含其他文字。"""

# Few-shot 示例，提高 LLM 输出稳定性
FEW_SHOT_EXAMPLE = {
    "role": "user",
    "content": """需求描述: 开发一个跨平台的即时通讯系统，要求支持万人同时在线，需要保证消息的实时性和可靠性，后期可能需要快速扩展视频通话功能"""
}

FEW_SHOT_RESPONSE = {
    "role": "assistant",
    "content": json.dumps({
        "keywords": ["即时通讯", "高并发", "实时", "可扩展", "视频通话"],
        "scale": "large",
        "complexity": "high",
        "real_time": True,
        "requirement_type": "realtime_communication",
        "technical_points": ["WebSocket/长连接", "消息队列", "音视频编解码", "跨平台框架"],
        "functional_points": ["即时消息收发", "万人同时在线", "消息可靠投递", "视频通话扩展"],
        "non_functional_requirements": {
            "性能": "支持万人并发，消息延迟<200ms",
            "可靠性": "消息不丢失，支持离线消息",
            "可扩展性": "模块化设计，便于扩展视频通话",
            "跨平台": "支持多端适配"
        }
    }, ensure_ascii=False)
}


class LLMClient:
    """大语言模型客户端"""

    def __init__(self):
        self._client = None
        self._available = False
        if LLM_API_KEY and LLM_API_KEY != "your_api_key_here":
            try:
                self._client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
                self._available = True
                logger.info("LLM client initialized: model=%s", LLM_MODEL)
            except Exception as e:
                logger.error("LLM client init failed: %s", e)

    @property
    def is_available(self) -> bool:
        return self._available

    def _call(self, messages: list, temperature: float = 0.3) -> str:
        if not self._available:
            return ""
        try:
            resp = self._client.chat.completions.create(
                model=LLM_MODEL,
                messages=messages,
                temperature=temperature,
                max_tokens=2000,
            )
            return resp.choices[0].message.content
        except Exception as e:
            logger.error("LLM call failed: %s", e)
            return ""

    def analyze_requirement(self, requirement: str) -> dict | None:
        """
        使用 LLM 分析需求，返回结构化 dict。
        使用 Few-shot 提高输出稳定性。
        失败返回 None。
        """
        if not self._available:
            return None

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            FEW_SHOT_EXAMPLE,
            FEW_SHOT_RESPONSE,
            {"role": "user", "content": f"需求描述: {requirement}"},
        ]

        raw = self._call(messages)
        if not raw:
            return None

        try:
            text = raw.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            return json.loads(text.strip())
        except json.JSONDecodeError as e:
            logger.warning("LLM JSON parse failed: %s | raw: %s", e, raw[:200])
            return None


llm_client = LLMClient()
