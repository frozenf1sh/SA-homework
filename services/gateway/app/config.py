"""Gateway Service 配置"""
import os

REQUIREMENT_SERVICE_URL = os.getenv("REQUIREMENT_SERVICE_URL", "http://localhost:8001")
MATCH_SERVICE_URL = os.getenv("MATCH_SERVICE_URL", "http://localhost:8002")
EVALUATION_SERVICE_URL = os.getenv("EVALUATION_SERVICE_URL", "http://localhost:8003")

SERVICE_HOST = os.getenv("GATEWAY_HOST", "0.0.0.0")
SERVICE_PORT = int(os.getenv("GATEWAY_PORT", "8000"))

# httpx 请求超时（秒）
REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "30.0"))
