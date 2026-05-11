"""
可视化模块
用于生成架构匹配结果的可视化图表
"""
import json
from pathlib import Path


def plot_architecture_comparison(architectures: list) -> dict:
    """
    生成架构比较图表数据

    Args:
        architectures: 架构列表

    Returns:
        dict: 图表数据
    """
    labels = [arch["name"] for arch in architectures]
    scores = [arch["score"] for arch in architectures]

    return {
        "type": "bar",
        "data": {
            "labels": labels,
            "datasets": [{
                "label": "匹配度",
                "data": scores,
                "backgroundColor": [
                    "rgba(255, 99, 132, 0.6)",
                    "rgba(54, 162, 235, 0.6)",
                    "rgba(255, 206, 86, 0.6)",
                    "rgba(75, 192, 192, 0.6)",
                    "rgba(153, 102, 255, 0.6)"
                ]
            }]
        },
        "options": {
            "responsive": True,
            "scales": {
                "y": {
                    "beginAtZero": True,
                    "max": 100
                }
            }
        }
    }


def plot_metrics_radar(architecture: dict) -> dict:
    """
    生成架构指标雷达图数据

    Args:
        architecture: 架构信息

    Returns:
        dict: 雷达图数据
    """
    metrics = ["可扩展性", "可靠性", "可用性", "可维护性", "性能"]
    # 模拟指标分数
    scores = [75, 80, 85, 70, 90]

    return {
        "type": "radar",
        "data": {
            "labels": metrics,
            "datasets": [{
                "label": architecture.get("name", "架构"),
                "data": scores,
                "backgroundColor": "rgba(54, 162, 235, 0.2)",
                "borderColor": "rgba(54, 162, 235, 1)"
            }]
        }
    }


def generate_architecture_diagram(architecture_name: str) -> str:
    """
    生成架构图的ASCII表示

    Args:
        architecture_name: 架构名称

    Returns:
        str: ASCII架构图
    """
    diagrams = {
        "微服务架构": """
        ┌─────────┐     ┌─────────┐     ┌─────────┐
        │ Service │     │ Service │     │ Service │
        │    A    │     │    B    │     │    C    │
        └────┬────┘     └────┬────┘     └────┬────┘
             │              │              │
        ┌────┴──────────────┴──────────────┴────┐
        │           API Gateway                │
        └────────────────┬────────────────────┘
                         │
                  ┌──────┴──────┐
                  │   Database  │
                  └─────────────┘
        """,
        "分层架构": """
        ┌─────────────────┐
        │    表示层        │
        ├─────────────────┤
        │   业务逻辑层     │
        ├─────────────────┤
        │   数据访问层     │
        ├─────────────────┤
        │     数据库       │
        └─────────────────┘
        """,
        "MVC架构": """
        ┌─────────┐
        │  View   │◄────┐
        └────┬────┘     │
             │          │
        ┌────┴────┐     │
        │Controller│────┤
        └────┬────┘     │
             │          │
        ┌────┴────┐     │
        │  Model   │────┘
        └─────────┘
        """
    }

    return diagrams.get(architecture_name, "架构图暂未定义")
