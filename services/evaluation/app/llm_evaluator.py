"""LLM 评估客户端"""
import json
import logging
from openai import OpenAI
from .config import LLM_API_KEY, LLM_MODEL, LLM_BASE_URL

logger = logging.getLogger(__name__)

EVALUATE_SYSTEM_PROMPT = """你是一个专业的软件架构顾问。基于以下需求分析和候选架构，给出架构评估意见。

请以 JSON 格式输出，包含以下字段：
1. recommended_architecture: 推荐架构名称
2. recommendation_reasons: 推荐理由列表（至少3条）
3. pros: 优点列表（至少3条）
4. cons: 缺点列表（至少2条）
5. suggestions: 改进建议列表（至少2条）

请用 JSON 格式输出，不要包含其他文字。"""


class LLMEvaluator:
    """LLM 评估器"""

    def __init__(self):
        self._client = None
        self._available = False
        if LLM_API_KEY and LLM_API_KEY != "your_api_key_here":
            try:
                self._client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
                self._available = True
                logger.info("LLM evaluator initialized: model=%s", LLM_MODEL)
            except Exception as e:
                logger.error("LLM evaluator init failed: %s", e)

    @property
    def is_available(self) -> bool:
        return self._available

    def evaluate(self, requirement: str, features: dict, architectures: list[dict]) -> dict | None:
        if not self._available:
            return None

        arch_info = "\n".join(
            f"- {a.get('name', '?')} (匹配度{a.get('score', 0)}%): {a.get('description', '')}"
            for a in architectures[:5]
        )

        messages = [
            {"role": "system", "content": EVALUATE_SYSTEM_PROMPT},
            {"role": "user", "content": f"需求描述: {requirement}\n\n需求特征: {json.dumps(features, ensure_ascii=False)}\n\n候选架构:\n{arch_info}"},
        ]

        try:
            resp = self._client.chat.completions.create(
                model=LLM_MODEL, messages=messages,
                temperature=0.3, max_tokens=2000,
            )
            raw = resp.choices[0].message.content.strip()
            if raw.startswith("```json"):
                raw = raw[7:]
            if raw.startswith("```"):
                raw = raw[3:]
            if raw.endswith("```"):
                raw = raw[:-3]
            return json.loads(raw.strip())
        except Exception as e:
            logger.warning("LLM evaluate failed: %s", e)
            return None


llm_evaluator = LLMEvaluator()
