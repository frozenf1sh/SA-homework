"""
FastAPI 主程序
提供需求解析和架构匹配接口
集成大语言模型进行智能分析
"""
import os
from pathlib import Path

# 加载配置文件
config_path = Path(__file__).parent.parent / "config.py"
if config_path.exists():
    with open(config_path) as f:
        exec(f.read())

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agents.requirement_agent import RequirementAgent
from agents.match_agent import MatchAgent
from agents.evaluation_agent import EvaluationAgent
from backend.llm_service import llm_agent

app = FastAPI(
    title="软件体系结构智能助手",
    description="基于大模型的架构风格智能推荐系统",
    version="2.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化 Agents
req_agent = RequirementAgent()
match_agent = MatchAgent()
eval_agent = EvaluationAgent()

# 输入数据模型
class RequirementInput(BaseModel):
    text: str

class AnalyzeRequest(BaseModel):
    requirement: str


# -------------------------------
# 系统状态接口
# -------------------------------
@app.get("/api/status")
def get_status():
    """获取系统状态"""
    return {
        "llm_available": llm_agent.is_available(),
        "llm_model": os.environ.get("LLM_MODEL", "deepseek-chat"),
        "api_key_configured": bool(os.environ.get("DEEPSEEK_API_KEY", "")),
        "knowledge_base_architectures": len(match_agent.get_all_architectures())
    }


# -------------------------------
# API接口 (供前端调用)
# -------------------------------
@app.post("/api/analyze")
def analyze(request: AnalyzeRequest):
    """
    前端调用的综合分析接口
    """
    try:
        # 1. 需求分析
        analysis = req_agent.parse_requirement(request.requirement)

        # 2. 架构匹配
        architectures = match_agent.match(analysis)

        # 3. 评估分析
        evaluation = eval_agent.evaluate(analysis, architectures)

        return {
            "analysis": analysis,
            "architectures": architectures,
            "evaluation": evaluation,
            "llm_enabled": llm_agent.is_available()
        }
    except Exception as e:
        return {"error": str(e)}

# -------------------------------
# 需求解析接口
# -------------------------------
@app.post("/parse_requirement")
def parse_requirement(input: RequirementInput):
    """
    解析用户输入的自然语言需求，返回结构化信息
    """
    try:
        parsed = req_agent.parse_requirement(input.text)
        return {"parsed_features": parsed}
    except Exception as e:
        return {"success": False, "message": str(e)}

# -------------------------------
# 架构匹配接口
# -------------------------------
@app.post("/match_architecture")
def match_architecture(input: RequirementInput, top_k: int = 3):
    """
    根据需求解析结果匹配候选架构
    top_k: 返回候选架构数量
    """
    try:
        # Step 1: 解析需求
        parsed = req_agent.parse_requirement(input.text)

        # Step 2: 匹配架构
        candidates = []

        raw_candidates = match_agent.match(parsed)
        # 计算 reason
        for c in raw_candidates:
            reason = []
            # 关键词匹配
            keywords = parsed.get("keywords", [])
            arch_keywords = match_agent.architectures_dict()[c["id"]]["keywords"]
            matched_kw = list(set(keywords) & set(arch_keywords))
            if matched_kw:
                reason.append(f"匹配关键词: {', '.join(matched_kw)}")
            # scale 匹配
            if match_agent.architectures_dict()[c["id"]]["scale"] == parsed.get("scale"):
                reason.append("规模匹配")
            # complexity 匹配
            if match_agent.architectures_dict()[c["id"]]["complexity"] == parsed.get("complexity"):
                reason.append("复杂度匹配")
            # real_time 匹配
            if match_agent.architectures_dict()[c["id"]]["real_time"] == parsed.get("real_time"):
                reason.append("实时性匹配")

            c["reason"] = "; ".join(reason)
            candidates.append(c)

        # 按 score 排序并取 top_k
        candidates.sort(key=lambda x: x["score"], reverse=True)
        return {"candidates": candidates[:top_k]}
    except Exception as e:
        return {"success": False, "message": str(e)}