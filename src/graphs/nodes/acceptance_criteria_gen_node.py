"""
验收标准生成节点
为功能清单定义验收标准
"""
import os
import json
from typing import Any, Dict, List
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage

from graphs.state import AcceptanceCriteriaGenInput, AcceptanceCriteriaGenOutput


def acceptance_criteria_gen_node(
    state: AcceptanceCriteriaGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AcceptanceCriteriaGenOutput:
    """
    title: 验收标准生成
    desc: 为功能清单定义具体的验收标准（AC）和非功能性需求，确保可量化、可测试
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
    user_prompt = up_renderer.render(features=state.features)
    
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
        model=model_config.get("model", "doubao-seed-2-0-lite-260215"),
        temperature=model_config.get("temperature", 0.2),
        max_completion_tokens=model_config.get("max_completion_tokens", 4096)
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
        acceptance_criteria: List[Dict[str, Any]] = result.get("acceptance_criteria", [])
    except json.JSONDecodeError:
        acceptance_criteria = []
    
    return AcceptanceCriteriaGenOutput(acceptance_criteria=acceptance_criteria)
