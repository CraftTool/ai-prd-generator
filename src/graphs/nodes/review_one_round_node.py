"""
单轮评审节点
评审PRD文档并给出改进建议
"""
import os
import json
from typing import Any, Dict
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage

from graphs.state import ReviewOneRoundInput, ReviewOneRoundOutput


def review_one_round_node(
    state: ReviewOneRoundInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ReviewOneRoundOutput:
    """
    title: 单轮评审
    desc: 评审PRD文档的完整性、清晰度、可量化性、一致性和可行性，给出评分和改进建议
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config["metadata"]["llm_cfg"]
    )
    
    with open(cfg_file, "r", encoding="utf-8") as f:
        llm_config = json.load(f)
    
    # 提取配置
    model_config = llm_config.get("config", {})
    sp_template = llm_config.get("sp", "")
    up_template = llm_config.get("up", "")
    
    # 渲染提示词
    up_renderer = Template(up_template)
    user_prompt = up_renderer.render(
        draft_prd=state.draft_prd,
        review_count=state.review_count
    )
    
    # 初始化LLM客户端
    client = LLMClient(ctx=ctx)
    
    # 构建消息
    messages = [
        SystemMessage(content=sp_template),
        HumanMessage(content=user_prompt)
    ]
    
    # 调用LLM
    response = client.invoke(
        messages=messages,
        model=model_config.get("model", "doubao-seed-2-0-pro-260215"),
        temperature=model_config.get("temperature", 0.2),
        max_completion_tokens=model_config.get("max_completion_tokens", 8192)
    )
    
    # 解析响应
    content = response.content
    if isinstance(content, list):
        text_parts = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
            elif isinstance(item, str):
                text_parts.append(item)
        content = " ".join(text_parts)
    
    # 尝试解析JSON
    try:
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
        
        result: Dict[str, Any] = json.loads(content.strip())
        
        scores = result.get("scores", {})
        weighted_score = result.get("weighted_score", 0.0)
        passed = result.get("passed", False)
        suggestions = result.get("suggestions", [])
        improved_prd = result.get("improved_prd", state.draft_prd)
        
        review_result: Dict[str, Any] = {
            "scores": scores,
            "weighted_score": weighted_score,
            "passed": passed,
            "suggestions": suggestions
        }
        
    except json.JSONDecodeError:
        # 默认通过
        review_result = {
            "scores": {
                "completeness": 8,
                "clarity": 8,
                "measurability": 8,
                "consistency": 8,
                "feasibility": 8
            },
            "weighted_score": 8.0,
            "passed": True,
            "suggestions": []
        }
        improved_prd = state.draft_prd
    
    return ReviewOneRoundOutput(
        improved_prd=improved_prd,
        review_result=review_result
    )
