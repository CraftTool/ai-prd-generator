"""
需求解析节点
将一句话需求解析为结构化的产品需求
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

from graphs.state import RequirementParseInput, RequirementParseOutput


def requirement_parse_node(
    state: RequirementParseInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> RequirementParseOutput:
    """
    title: 需求解析
    desc: 将一句话需求解析为结构化的产品需求，包含产品名称、核心目标、目标用户、业务范围等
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
        requirement=state.requirement,
        context=state.context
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
        max_completion_tokens=model_config.get("max_completion_tokens", 4096)
    )
    
    # 解析响应
    content = response.content
    if isinstance(content, list):
        # 处理多模态响应
        text_parts = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
            elif isinstance(item, str):
                text_parts.append(item)
        content = " ".join(text_parts)
    
    # 尝试解析JSON
    try:
        # 移除可能的markdown代码块标记
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
        
        parsed_data: Dict[str, Any] = json.loads(content.strip())
    except json.JSONDecodeError:
        # 如果解析失败，构造默认结构
        parsed_data = {
            "original_requirement": state.requirement,
            "parsed": {
                "product_name": "未命名产品",
                "core_purpose": state.requirement,
                "target_users": ["用户"],
                "business_scope": [state.requirement],
                "priorities": ["MVP: 核心功能"],
                "key_metrics": [],
                "risks": [],
                "clarifications_needed": ["需求描述不够清晰，需要进一步澄清"]
            }
        }
    
    return RequirementParseOutput(parsed_req=parsed_data)
