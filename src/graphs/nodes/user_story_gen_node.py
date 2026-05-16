"""
用户故事生成节点
基于产品需求拆解用户故事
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

from graphs.state import UserStoryGenInput, UserStoryGenOutput


def user_story_gen_node(
    state: UserStoryGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> UserStoryGenOutput:
    """
    title: 用户故事生成
    desc: 基于产品需求拆解用户故事，按照As a...I want...So that...格式生成，并标注优先级和故事点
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
        temperature=model_config.get("temperature", 0.4),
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
        user_stories: List[Dict[str, Any]] = result.get("user_stories", [])
    except json.JSONDecodeError:
        user_stories = []
    
    return UserStoryGenOutput(user_stories=user_stories)
