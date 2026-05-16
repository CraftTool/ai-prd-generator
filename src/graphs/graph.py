"""
PRD生成器主图 - 简化版
实现从一句话需求到专业PRD文档的完整流程
采用顺序执行以避免并行汇聚问题
"""
from typing import Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from langgraph.graph import StateGraph, END

from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    RequirementParseInput,
    UserStoryGenInput,
    FeatureListGenInput,
    TechSolutionGenInput,
    AcceptanceCriteriaGenInput,
    PrdAssembleInput,
    ReviewLoopInput,
    ReviewLoopOutput,
    DocxGenInput,
    ExtractProductNameInput,
    ExtractProductNameOutput,
    PrepareOutputInput,
    PrepareOutputOutput
)
from graphs.nodes.requirement_parse_node import requirement_parse_node
from graphs.nodes.user_story_gen_node import user_story_gen_node
from graphs.nodes.feature_list_gen_node import feature_list_gen_node
from graphs.nodes.tech_solution_gen_node import tech_solution_gen_node
from graphs.nodes.acceptance_criteria_gen_node import acceptance_criteria_gen_node
from graphs.nodes.prd_assemble_node import prd_assemble_node
from graphs.nodes.docx_gen_node import docx_gen_node
from graphs.loop_graph import review_subgraph


def review_loop_node(
    state: ReviewLoopInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ReviewLoopOutput:
    """
    title: 评审循环
    desc: 调用评审子图，对PRD文档进行评审和迭代优化，直到通过或达到最大轮次
    integrations: 无
    """
    ctx = runtime.context
    
    # 调用子图
    result = review_subgraph.invoke({
        "draft_prd": state.draft_prd,
        "review_count": 0
    })
    
    return ReviewLoopOutput(
        final_prd=result.get("final_prd", state.draft_prd),
        review_count=result.get("review_count", 0),
        review_scores=result.get("review_result", {}).get("scores", {}),
        passed=result.get("review_result", {}).get("passed", True)
    )


def extract_product_name_node(
    state: ExtractProductNameInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ExtractProductNameOutput:
    """
    title: 提取产品名称
    desc: 从解析后的需求中提取产品名称
    integrations: 无
    """
    ctx = runtime.context
    
    parsed_data = state.parsed_req.get("parsed", {})
    product_name = parsed_data.get("product_name", "未命名产品")
    
    return ExtractProductNameOutput(product_name=product_name)


def prepare_output_node(
    state: PrepareOutputInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> PrepareOutputOutput:
    """
    title: 准备输出
    desc: 准备最终输出数据，包括统计数据
    integrations: 无
    """
    ctx = runtime.context
    
    # 统计数据
    user_stories = state.user_stories
    features = state.features
    tech_solutions = state.tech_solutions
    
    total_stories = len(user_stories)
    mvp_stories = len([s for s in user_stories if isinstance(s, dict) and s.get("priority") == "P0"])
    total_features = len(features)
    
    # 估算工作量
    total_effort = 0
    for f in features:
        if not isinstance(f, dict):
            continue
        effort_str = f.get("effort", "0")
        if isinstance(effort_str, str) and "人天" in effort_str:
            try:
                effort_val = int(effort_str.replace("人天", "").strip())
                total_effort += effort_val
            except (ValueError, AttributeError):
                pass
    
    # API端点数
    api_endpoints = 0
    api_design = tech_solutions.get("api_design", {})
    if isinstance(api_design, dict):
        api_endpoints = api_design.get("total_endpoints", 0)
    
    # 数据表数
    db_tables = 0
    db_design = tech_solutions.get("database_design", {})
    if isinstance(db_design, dict):
        tables = db_design.get("tables", [])
        db_tables = len(tables) if isinstance(tables, list) else 0
    
    # 风险数
    risk_count = 0
    risks = tech_solutions.get("risks", [])
    if isinstance(risks, list):
        risk_count = len(risks)
    
    statistics = {
        "user_stories": total_stories,
        "mvp_stories": mvp_stories,
        "features": total_features,
        "api_endpoints": api_endpoints,
        "database_tables": db_tables,
        "total_effort_days": total_effort,
        "risk_count": risk_count
    }
    
    return PrepareOutputOutput(statistics=statistics)


# 构建主图
builder = StateGraph(
    GlobalState,
    input_schema=GraphInput,
    output_schema=GraphOutput
)

# 添加节点
builder.add_node("requirement_parse", requirement_parse_node, metadata={
    "type": "agent",
    "llm_cfg": "config/req_parse_llm_cfg.json"
})
builder.add_node("extract_product_name", extract_product_name_node)
builder.add_node("user_story_gen", user_story_gen_node, metadata={
    "type": "agent",
    "llm_cfg": "config/user_story_llm_cfg.json"
})
builder.add_node("feature_list_gen", feature_list_gen_node, metadata={
    "type": "agent",
    "llm_cfg": "config/feature_list_llm_cfg.json"
})
builder.add_node("tech_solution_gen", tech_solution_gen_node, metadata={
    "type": "agent",
    "llm_cfg": "config/tech_solution_llm_cfg.json"
})
builder.add_node("acceptance_criteria_gen", acceptance_criteria_gen_node, metadata={
    "type": "agent",
    "llm_cfg": "config/acceptance_criteria_llm_cfg.json"
})
builder.add_node("prd_assemble", prd_assemble_node)
builder.add_node("review_loop", review_loop_node, metadata={
    "type": "loopcond"
})
builder.add_node("docx_gen", docx_gen_node)
builder.add_node("prepare_output", prepare_output_node)

# 设置入口点
builder.set_entry_point("requirement_parse")

# 添加边：顺序执行流程
builder.add_edge("requirement_parse", "extract_product_name")
builder.add_edge("extract_product_name", "feature_list_gen")
builder.add_edge("feature_list_gen", "user_story_gen")
builder.add_edge("feature_list_gen", "tech_solution_gen")
builder.add_edge("tech_solution_gen", "acceptance_criteria_gen")

# 汇聚到prd_assemble
# 等待user_story_gen和acceptance_criteria_gen都完成
builder.add_edge(["user_story_gen", "acceptance_criteria_gen"], "prd_assemble")

# 后续流程
builder.add_edge("prd_assemble", "review_loop")
builder.add_edge("review_loop", "docx_gen")
builder.add_edge("docx_gen", "prepare_output")
builder.add_edge("prepare_output", END)

# 编译主图
main_graph = builder.compile()
