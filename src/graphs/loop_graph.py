"""
评审循环子图
实现PRD文档的评审和迭代优化
"""
from typing import Literal
from langgraph.graph import StateGraph, END

from graphs.state import (
    ReviewSubgraphState,
    ReviewSubgraphInput,
    ReviewSubgraphOutput,
    ReviewOneRoundInput,
    ShouldContinueReviewInput
)
from graphs.nodes.review_one_round_node import review_one_round_node


def should_continue_review(state: ShouldContinueReviewInput) -> Literal["continue", "finish"]:
    """
    title: 是否继续评审
    desc: 根据评审结果和轮次判断是否继续评审循环。总分>=8或轮次>=3时结束循环
    """
    review_result = state.review_result
    review_count = state.review_count
    
    # 提取评审分数
    weighted_score = review_result.get("weighted_score", 0.0)
    passed = review_result.get("passed", False)
    
    # 通过条件：总分>=8 或 已标记为passed
    if passed or weighted_score >= 8.0:
        return "finish"
    
    # 强制结束：评审轮次>=3
    if review_count >= 3:
        return "finish"
    
    # 继续评审
    return "continue"


def review_entry_node(state: ReviewSubgraphInput) -> ReviewOneRoundInput:
    """子图入口：转换输入状态"""
    return ReviewOneRoundInput(
        draft_prd=state.draft_prd,
        review_count=state.review_count
    )


def review_exit_node(state: ReviewSubgraphState) -> ReviewSubgraphOutput:
    """子图出口：转换输出状态"""
    return ReviewSubgraphOutput(
        final_prd=state.improved_prd,
        review_count=state.review_count + 1,
        review_result=state.review_result
    )


def update_state_node(state: ReviewSubgraphState) -> ReviewSubgraphState:
    """更新状态节点：将improved_prd更新到draft_prd"""
    return ReviewSubgraphState(
        draft_prd=state.improved_prd,
        review_count=state.review_count + 1,
        improved_prd=state.improved_prd,
        review_result=state.review_result
    )


# 构建评审子图
review_subgraph_builder = StateGraph(
    ReviewSubgraphState,
    input_schema=ReviewSubgraphInput,
    output_schema=ReviewSubgraphOutput
)

# 添加节点
review_subgraph_builder.add_node("review_one_round", review_one_round_node, metadata={
    "type": "agent",
    "llm_cfg": "config/review_llm_cfg.json"
})
review_subgraph_builder.add_node("update_state", update_state_node)

# 设置入口点
review_subgraph_builder.set_entry_point("review_one_round")

# 添加条件边
review_subgraph_builder.add_conditional_edges(
    source="review_one_round",
    path=should_continue_review,
    path_map={
        "continue": "update_state",
        "finish": END
    }
)

# 添加循环边
review_subgraph_builder.add_edge("update_state", "review_one_round")

# 编译子图
review_subgraph = review_subgraph_builder.compile()
