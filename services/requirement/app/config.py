"""Requirement Service 配置"""
import os

LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen-plus")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")

SERVICE_HOST = os.getenv("REQUIREMENT_SERVICE_HOST", "0.0.0.0")
SERVICE_PORT = int(os.getenv("REQUIREMENT_SERVICE_PORT", "8001"))
