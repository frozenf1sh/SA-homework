"""
工具函数模块
"""
import json
from pathlib import Path


def load_knowledge_base() -> dict:
    """
    加载知识库数据
    """
    kb_path = Path(__file__).parent.parent.parent / "knowledge_base" / "data.json"
    with open(kb_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_knowledge_base(data: dict) -> None:
    """
    保存知识库数据
    """
    kb_path = Path(__file__).parent.parent.parent / "knowledge_base" / "data.json"
    with open(kb_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def format_response(success: bool, message: str, data: any = None) -> dict:
    """
    格式化响应
    """
    return {
        "success": success,
        "message": message,
        "data": data
    }
