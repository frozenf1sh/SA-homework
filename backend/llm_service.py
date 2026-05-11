"""
LLM 服务模块
集成大语言模型，提供需求分析和架构推荐能力
使用 OpenAI SDK 连接 DeepSeek API
"""
import os
import json
from pathlib import Path
from typing import Optional
from openai import OpenAI


class RequirementFeatures:
    """需求特征结构"""
    keywords: list
    scale: str
    complexity: str
    real_time: bool
    requirement_type: str
    technical_points: list
    functional_points: list
    non_functional_requirements: dict


class LLMAgent:
    """
    大语言模型智能体
    负责语义理解和智能推理
    支持 DeepSeek / 阿里云百炼 等 OpenAI 兼容 API
    """

    def __init__(self):
        # 默认值
        self.api_key = ""
        self.model_name = "qwen-plus"
        self.base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"

        # 从 config.py 读取配置
        try:
            config_path = Path(__file__).parent.parent / "config.py"
            if config_path.exists():
                with open(config_path) as f:
                    content = f.read()
                for line in content.split('\n'):
                    line = line.strip()
                    if line.startswith('DEEPSEEK_API_KEY') and '=' in line:
                        key = line.split('=', 1)[1].strip().strip('"').strip("'")
                        if key and key != "your_api_key_here":
                            self.api_key = key
                    elif line.startswith('LLM_MODEL') and '=' in line:
                        model = line.split('=', 1)[1].strip().strip('"').strip("'")
                        if model:
                            self.model_name = model
                    elif line.startswith('LLM_BASE_URL') and '=' in line:
                        url = line.split('=', 1)[1].strip().strip('"').strip("'")
                        if url:
                            self.base_url = url
        except Exception as e:
            print(f"Failed to load config: {e}")

        if self.api_key:
            self.client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url
            )
            self._initialized = True
        else:
            self._initialized = False

    def is_available(self) -> bool:
        """检查 LLM 是否可用"""
        return self._initialized

    def _call_llm(self, messages: list, temperature: float = 0.3) -> str:
        """
        调用 LLM 获取响应

        Args:
            messages: 消息列表
            temperature: 温度参数

        Returns:
            str: LLM 响应文本
        """
        if not self.is_available():
            return ""

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"LLM call failed: {e}")
            return ""

    def analyze_requirement_with_llm(self, requirement: str) -> dict:
        """
        使用 LLM 分析需求，提取结构化特征

        Args:
            requirement: 自然语言需求描述

        Returns:
            dict: 结构化的需求分析结果
        """
        if not self.is_available():
            return {"error": "LLM not configured", "fallback": True}

        system_prompt = """你是一个专业的软件架构顾问。请分析用户需求，提取以下结构化信息：

1. keywords: 技术关键词列表（如微服务、分布式、实时等）
2. scale: 系统规模 (small/medium/large)
3. complexity: 复杂度 (low/medium/high)
4. real_time: 是否需要实时处理 (true/false)
5. requirement_type: 需求类型 (web_application/api_service/data_processing/ai_application/realtime_communication/general)
6. technical_points: 技术要点列表
7. functional_points: 功能需求列表
8. non_functional_requirements: 非功能需求字典（性能、安全、可用性等）

请用 JSON 格式输出，不要包含其他文字。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"需求描述: {requirement}"}
        ]

        try:
            response = self._call_llm(messages)
            # 尝试解析 JSON
            json_str = response.strip()
            if json_str.startswith("```json"):
                json_str = json_str[7:]
            if json_str.endswith("```"):
                json_str = json_str[:-3]
            result = json.loads(json_str.strip())
            return result
        except json.JSONDecodeError as e:
            print(f"JSON parse failed: {e}, response: {response}")
            return {"error": "JSON parse failed", "fallback": True}
        except Exception as e:
            return {"error": str(e), "fallback": True}

    def generate_architecture_recommendation(self, requirement: str, analysis: dict) -> dict:
        """
        使用 LLM 生成架构推荐理由

        Args:
            requirement: 原始需求
            analysis: 需求分析结果

        Returns:
            dict: 包含推荐理由和建议的字典
        """
        if not self.is_available():
            return {"error": "LLM not configured", "fallback": True}

        system_prompt = """你是一个专业的软件架构顾问。基于以下需求分析，给出架构推荐和评估意见。

请以 JSON 格式输出，包含以下字段：
1. recommended_architecture: 推荐架构名称
2. recommendation_reasons: 推荐理由列表
3. pros: 优点列表
4. cons: 缺点列表
5. suggestions: 改进建议列表

请用 JSON 格式输出，不要包含其他文字。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"需求描述: {requirement}\n\n需求分析: {str(analysis)}"}
        ]

        try:
            response = self._call_llm(messages)
            json_str = response.strip()
            if json_str.startswith("```json"):
                json_str = json_str[7:]
            if json_str.endswith("```"):
                json_str = json_str[:-3]
            result = json.loads(json_str.strip())
            return result
        except json.JSONDecodeError as e:
            print(f"JSON parse failed: {e}, response: {response}")
            return {"error": "JSON parse failed", "fallback": True}
        except Exception as e:
            return {"error": str(e), "fallback": True}

    def explain_architecture(self, architecture_name: str, requirement: str) -> str:
        """
        使用 LLM 解释为什么适合某个架构

        Args:
            architecture_name: 架构名称
            requirement: 需求描述

        Returns:
            str: 解释文本
        """
        if not self.is_available():
            return "LLM not configured"

        system_prompt = f"""你是一个专业的软件架构顾问。请解释为什么 {architecture_name} 架构适合这个需求。
请用简洁的语言解释，100字以内。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"需求: {requirement}"}
        ]

        try:
            return self._call_llm(messages, temperature=0.5)
        except Exception as e:
            return f"解释生成失败: {str(e)}"


# 全局 LLM 实例
llm_agent = LLMAgent()
