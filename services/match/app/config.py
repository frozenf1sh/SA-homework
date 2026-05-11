"""Match Service 配置"""
import os

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "sa_password_2026")

SERVICE_HOST = os.getenv("MATCH_SERVICE_HOST", "0.0.0.0")
SERVICE_PORT = int(os.getenv("MATCH_SERVICE_PORT", "8002"))
