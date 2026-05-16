"""
功能清单生成节点
基于产品需求生成功能清单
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

from graphs.state import FeatureListGenInput, FeatureListGenOutput


def feature_list_gen_node(
    state: FeatureListGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FeatureListGenOutput:
    """
    title: 功能清单生成
    desc: 基于产品需求生成结构化的功能清单，包含模块划分、优先级、依赖关系和工作量估算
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
    user_prompt = up_renderer.render(parsed_req=state.parsed_req)
    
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
        temperature=model_config.get("temperature", 0.3),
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
        features: List[Dict[str, Any]] = result.get("features", [])
    except json.JSONDecodeError:
        features = []
    
    return FeatureListGenOutput(features=features)
