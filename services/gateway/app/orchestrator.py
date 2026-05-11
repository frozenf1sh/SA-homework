"""
Orchestrator — Agent 编排器
实现 Gateway 核心逻辑：按顺序调用三个 Agent 微服务，聚合结果
流程: Requirement Service → Match Service → Evaluation Service
"""
import logging
import time
import httpx

from .config import (
    REQUIREMENT_SERVICE_URL,
    MATCH_SERVICE_URL,
    EVALUATION_SERVICE_URL,
    REQUEST_TIMEOUT,
)
from .schemas import (
    AnalyzeResponse, RequirementFeatures, ArchitectureCandidate,
    EvaluationResult, ComparisonMatrix,
)

logger = logging.getLogger(__name__)


class Orchestrator:
    """
    Agent 编排器（Orchestrator 模式）
    按顺序调用 Requirement → Match → Evaluation 三个 Agent 服务
    """

    def __init__(self):
        self.client = httpx.Client(timeout=REQUEST_TIMEOUT)

    def close(self):
        self.client.close()

    def analyze(self, requirement: str) -> AnalyzeResponse:
        """
        完整分析流程编排
        """
        pipeline = []
        t0 = time.time()

        # ── Step 1: 需求分析 ──
        logger.info("[Orchestrator] Step 1: 需求分析")
        pipeline.append("step1:requirement_parse:start")
        features, llm_enabled = self._call_requirement_service(requirement)
        pipeline.append(f"step1:requirement_parse:done:{features.analysis_method}")

        # ── Step 2: 架构匹配 ──
        logger.info("[Orchestrator] Step 2: 架构匹配")
        pipeline.append("step2:architecture_match:start")
        architectures = self._call_match_service(features)
        pipeline.append(f"step2:architecture_match:done:found_{len(architectures)}")

        # ── Step 3: 评估决策 ──
        logger.info("[Orchestrator] Step 3: 评估决策")
        pipeline.append("step3:evaluation:start")
        evaluation = self._call_evaluation_service(features, architectures)
        pipeline.append(f"step3:evaluation:done:{evaluation.evaluation_method}")

        # ── Step 4: 对比矩阵（可选） ──
        comparison = None
        if architectures:
            pipeline.append("step4:comparison:start")
            comparison = self._call_comparison(features, architectures)
            pipeline.append("step4:comparison:done")

        elapsed = round(time.time() - t0, 2)
        pipeline.append(f"total_time:{elapsed}s")
        logger.info("[Orchestrator] 完成, 耗时 %ss", elapsed)

        return AnalyzeResponse(
            analysis=features,
            architectures=architectures,
            evaluation=evaluation,
            comparison=comparison,
            llm_enabled=llm_enabled,
            pipeline=pipeline,
        )

    # ── 调用下游服务 ──

    def _call_requirement_service(self, requirement: str) -> tuple[RequirementFeatures, bool]:
        """调用需求分析服务"""
        try:
            resp = self.client.post(
                f"{REQUIREMENT_SERVICE_URL}/api/parse",
                json={"requirement": requirement},
            )
            resp.raise_for_status()
            data = resp.json()
            features = RequirementFeatures(**data["features"])
            return features, data.get("llm_enabled", False)
        except Exception as e:
            logger.error("Requirement Service 调用失败: %s", e)
            # 降级: 返回最基本的特征
            return RequirementFeatures(original=requirement), False

    def _call_match_service(self, features: RequirementFeatures) -> list[ArchitectureCandidate]:
        """调用架构匹配服务"""
        try:
            resp = self.client.post(
                f"{MATCH_SERVICE_URL}/api/match",
                json={"features": {
                    "keywords": features.keywords,
                    "scale": features.scale,
                    "complexity": features.complexity,
                    "real_time": features.real_time,
                }},
            )
            resp.raise_for_status()
            data = resp.json()
            return [ArchitectureCandidate(**a) for a in data.get("architectures", [])]
        except Exception as e:
            logger.error("Match Service 调用失败: %s", e)
            return []

    def _call_evaluation_service(
        self, features: RequirementFeatures, architectures: list[ArchitectureCandidate]
    ) -> EvaluationResult:
        """调用评估决策服务"""
        try:
            resp = self.client.post(
                f"{EVALUATION_SERVICE_URL}/api/evaluate",
                json={
                    "features": features.model_dump(),
                    "architectures": [a.model_dump() for a in architectures],
                },
            )
            resp.raise_for_status()
            return EvaluationResult(**resp.json())
        except Exception as e:
            logger.error("Evaluation Service 调用失败: %s", e)
            return EvaluationResult(
                status="error",
                recommendations=[f"评估服务不可用: {e}"],
            )

    def _call_comparison(
        self, features: RequirementFeatures, architectures: list[ArchitectureCandidate]
    ) -> ComparisonMatrix | None:
        """调用对比矩阵接口"""
        try:
            resp = self.client.post(
                f"{EVALUATION_SERVICE_URL}/api/compare",
                json={
                    "features": features.model_dump(),
                    "architectures": [a.model_dump() for a in architectures],
                },
            )
            resp.raise_for_status()
            return ComparisonMatrix(**resp.json())
        except Exception as e:
            logger.warning("Comparison 调用失败: %s", e)
            return None

    def check_services(self) -> dict:
        """检查所有下游服务健康状态"""
        services = [
            ("requirement", REQUIREMENT_SERVICE_URL),
            ("match", MATCH_SERVICE_URL),
            ("evaluation", EVALUATION_SERVICE_URL),
        ]
        results = []
        for name, url in services:
            try:
                resp = self.client.get(f"{url}/health", timeout=5.0)
                resp.raise_for_status()
                results.append({"service": name, "status": "ok", "details": resp.json()})
            except Exception as e:
                results.append({"service": name, "status": "error", "details": {"error": str(e)}})
        return {
            "gateway": "ok",
            "services": results,
            "all_healthy": all(s["status"] == "ok" for s in results),
        }
