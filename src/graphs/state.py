"""
PRD Generator - 状态定义
定义全局状态、图的输入输出以及各个节点的独立输入输出
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


# ==================== 全局状态 ====================
class GlobalState(BaseModel):
    """PRD生成工作流的全局状态"""
    # 需求解析结果
    parsed_req: Dict[str, Any] = Field(default={}, description="解析后的结构化需求")
    
    # 4路并行生成结果
    user_stories: List[Dict[str, Any]] = Field(default=[], description="用户故事列表")
    features: List[Dict[str, Any]] = Field(default=[], description="功能清单列表")
    tech_solutions: Dict[str, Any] = Field(default={}, description="技术方案")
    acceptance_criteria: List[Dict[str, Any]] = Field(default=[], description="验收标准")
    
    # PRD文档
    draft_prd: str = Field(default="", description="草稿PRD文档（Markdown）")
    final_prd: str = Field(default="", description="最终PRD文档（Markdown）")
    
    # 评审信息
    review_count: int = Field(default=0, description="评审轮次")
    review_scores: Dict[str, float] = Field(default={}, description="评审分数")
    passed: bool = Field(default=False, description="是否通过评审")
    
    # 最终输出
    docx_url: str = Field(default="", description="DOCX文档URL")
    product_name: str = Field(default="", description="产品名称")


# ==================== 图的输入输出 ====================
class GraphInput(BaseModel):
    """工作流输入"""
    requirement: str = Field(..., description="一句话需求描述")
    context: str = Field(default="", description="补充信息：目标用户/背景/竞品等")


class GraphOutput(BaseModel):
    """工作流输出"""
    product_name: str = Field(..., description="产品名称")
    version: str = Field(default="V1.0", description="版本号")
    requirement: str = Field(..., description="原始需求")
    review_scores: Dict[str, float] = Field(default={}, description="评审分数")
    review_rounds: int = Field(default=0, description="评审轮次")
    passed: bool = Field(default=False, description="是否通过评审")
    docx_url: str = Field(..., description="DOCX文档下载URL")
    final_prd: str = Field(..., description="最终PRD文档（Markdown）")
    statistics: Dict[str, int] = Field(default={}, description="统计数据")


# ==================== 节点输入输出定义 ====================

# ① 需求解析节点
class RequirementParseInput(BaseModel):
    """需求解析节点输入"""
    requirement: str = Field(..., description="一句话需求描述")
    context: str = Field(default="", description="补充信息")


class RequirementParseOutput(BaseModel):
    """需求解析节点输出"""
    parsed_req: Dict[str, Any] = Field(..., description="解析后的结构化需求")


# ② 用户故事生成节点
class UserStoryGenInput(BaseModel):
    """用户故事生成节点输入"""
    parsed_req: Dict[str, Any] = Field(..., description="解析后的需求")


class UserStoryGenOutput(BaseModel):
    """用户故事生成节点输出"""
    user_stories: List[Dict[str, Any]] = Field(..., description="用户故事列表")


# ③ 功能清单生成节点
class FeatureListGenInput(BaseModel):
    """功能清单生成节点输入"""
    parsed_req: Dict[str, Any] = Field(..., description="解析后的需求")


class FeatureListGenOutput(BaseModel):
    """功能清单生成节点输出"""
    features: List[Dict[str, Any]] = Field(..., description="功能清单列表")


# ④ 技术方案生成节点
class TechSolutionGenInput(BaseModel):
    """技术方案生成节点输入"""
    parsed_req: Dict[str, Any] = Field(..., description="解析后的需求")
    features: List[Dict[str, Any]] = Field(..., description="功能清单")


class TechSolutionGenOutput(BaseModel):
    """技术方案生成节点输出"""
    tech_solutions: Dict[str, Any] = Field(..., description="技术方案")


# ⑤ 验收标准生成节点
class AcceptanceCriteriaGenInput(BaseModel):
    """验收标准生成节点输入"""
    features: List[Dict[str, Any]] = Field(..., description="功能清单")


class AcceptanceCriteriaGenOutput(BaseModel):
    """验收标准生成节点输出"""
    acceptance_criteria: List[Dict[str, Any]] = Field(..., description="验收标准列表")


# ⑥ PRD组装节点
class PrdAssembleInput(BaseModel):
    """PRD组装节点输入"""
    parsed_req: Dict[str, Any] = Field(..., description="解析后的需求")
    user_stories: List[Dict[str, Any]] = Field(..., description="用户故事列表")
    features: List[Dict[str, Any]] = Field(..., description="功能清单")
    tech_solutions: Dict[str, Any] = Field(..., description="技术方案")
    acceptance_criteria: List[Dict[str, Any]] = Field(..., description="验收标准")


class PrdAssembleOutput(BaseModel):
    """PRD组装节点输出"""
    draft_prd: str = Field(..., description="草稿PRD文档（Markdown）")


# ⑦ 评审循环节点（主图中）
class ReviewLoopInput(BaseModel):
    """评审循环节点输入"""
    draft_prd: str = Field(..., description="草稿PRD文档")


# ⑧ DOCX生成节点
class DocxGenInput(BaseModel):
    """DOCX生成节点输入"""
    final_prd: str = Field(..., description="最终PRD文档（Markdown）")
    product_name: str = Field(..., description="产品名称")


class DocxGenOutput(BaseModel):
    """DOCX生成节点输出"""
    docx_url: str = Field(..., description="DOCX文档下载URL")


# ==================== 子图状态定义 ====================

# 评审子图状态
class ReviewSubgraphState(BaseModel):
    """评审子图的全局状态"""
    draft_prd: str = Field(default="", description="待评审的PRD")
    review_count: int = Field(default=0, description="评审轮次")
    improved_prd: str = Field(default="", description="改进后的PRD")
    review_result: Dict[str, Any] = Field(default={}, description="评审结果")


class ReviewSubgraphInput(BaseModel):
    """评审子图输入"""
    draft_prd: str = Field(..., description="草稿PRD文档")
    review_count: int = Field(default=0, description="评审轮次")


class ReviewSubgraphOutput(BaseModel):
    """评审子图输出"""
    final_prd: str = Field(..., description="最终PRD文档")
    review_count: int = Field(..., description="评审轮次")
    review_result: Dict[str, Any] = Field(..., description="评审结果")


# ⑨ 单轮评审节点（子图中）
class ReviewOneRoundInput(BaseModel):
    """单轮评审节点输入"""
    draft_prd: str = Field(..., description="待评审的PRD")
    review_count: int = Field(default=0, description="评审轮次")


class ReviewOneRoundOutput(BaseModel):
    """单轮评审节点输出"""
    improved_prd: str = Field(..., description="改进后的PRD")
    review_result: Dict[str, Any] = Field(..., description="评审结果")


# 评审条件判断输入
class ShouldContinueReviewInput(BaseModel):
    """评审条件判断输入"""
    review_result: Dict[str, Any] = Field(..., description="评审结果")
    review_count: int = Field(..., description="评审轮次")


# ==================== 主图中的辅助节点 ====================

# 提取产品名称节点
class ExtractProductNameInput(BaseModel):
    """提取产品名称节点输入"""
    parsed_req: Dict[str, Any] = Field(..., description="解析后的需求")


class ExtractProductNameOutput(BaseModel):
    """提取产品名称节点输出"""
    product_name: str = Field(..., description="产品名称")


# 评审循环节点输出（在主图中）
class ReviewLoopOutput(BaseModel):
    """评审循环节点输出"""
    final_prd: str = Field(..., description="最终PRD文档")
    review_count: int = Field(..., description="评审轮次")
    review_scores: Dict[str, float] = Field(..., description="评审分数")
    passed: bool = Field(..., description="是否通过评审")


# 准备输出节点
class PrepareOutputInput(BaseModel):
    """准备输出节点输入"""
    user_stories: List[Dict[str, Any]] = Field(..., description="用户故事列表")
    features: List[Dict[str, Any]] = Field(..., description="功能清单")
    tech_solutions: Dict[str, Any] = Field(..., description="技术方案")


class PrepareOutputOutput(BaseModel):
    """准备输出节点输出"""
    statistics: Dict[str, int] = Field(..., description="统计数据")


# 汇聚节点（用于等待所有并行节点完成）
class MergeNodeInput(BaseModel):
    """汇聚节点输入"""
    user_stories: List[Dict[str, Any]] = Field(..., description="用户故事列表")
    features: List[Dict[str, Any]] = Field(..., description="功能清单")
    tech_solutions: Dict[str, Any] = Field(..., description="技术方案")
    acceptance_criteria: List[Dict[str, Any]] = Field(..., description="验收标准")


class MergeNodeOutput(BaseModel):
    """汇聚节点输出"""
    merged: bool = Field(default=True, description="已汇聚")
