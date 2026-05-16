"""
PRD组装节点
将4路结果组装成完整的PRD文档
"""
import json
from datetime import datetime
from typing import Any, Dict, List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import PrdAssembleInput, PrdAssembleOutput


def _format_user_stories(user_stories: List[Dict[str, Any]]) -> str:
    """格式化用户故事为Markdown"""
    if not user_stories:
        return "暂无用户故事"
    
    md = ""
    for story in user_stories:
        story_id = story.get("id", "N/A")
        as_a = story.get("as_a", "")
        i_want = story.get("i_want", "")
        so_that = story.get("so_that", "")
        priority = story.get("priority", "P1")
        acceptance = story.get("acceptance", "")
        story_points = story.get("story_points", 0)
        
        md += f"""
#### {story_id} - {as_a}

**需求**：作为{as_a}，我希望{i_want}，以便{so_that}

**优先级**：{priority} | **故事点**：{story_points}

**验收条件**：{acceptance}

"""
    return md


def _format_features(features: List[Dict[str, Any]]) -> str:
    """格式化功能清单为Markdown"""
    if not features:
        return "暂无功能清单"
    
    # 按模块分组
    modules: Dict[str, List[Dict[str, Any]]] = {}
    for feature in features:
        module = feature.get("module", "其他")
        if module not in modules:
            modules[module] = []
        modules[module].append(feature)
    
    md = ""
    for module_name, module_features in modules.items():
        md += f"\n### {module_name}\n\n"
        md += "| 功能ID | 功能名称 | 描述 | 优先级 | 工作量 |\n"
        md += "|--------|---------|------|--------|--------|\n"
        
        for feature in module_features:
            feature_id = feature.get("id", "N/A")
            name = feature.get("name", "")
            desc = feature.get("description", "")
            priority = feature.get("priority", "P1")
            effort = feature.get("effort", "")
            
            md += f"| {feature_id} | {name} | {desc} | {priority} | {effort} |\n"
    
    return md


def _format_tech_solutions(tech_solutions: Dict[str, Any]) -> str:
    """格式化技术方案为Markdown"""
    if not tech_solutions:
        return "暂无技术方案"
    
    md = ""
    
    # 技术栈
    tech_stack = tech_solutions.get("tech_stack", {})
    if tech_stack:
        md += "### 5.1 技术栈\n\n"
        md += "| 层级 | 技术选型 |\n"
        md += "|------|----------|\n"
        for key, value in tech_stack.items():
            md += f"| {key} | {value} |\n"
        md += "\n"
    
    # 系统架构
    architecture = tech_solutions.get("system_architecture", {})
    if architecture:
        md += "### 5.2 系统架构\n\n"
        md += f"**架构类型**：{architecture.get('diagram_type', 'N/A')}\n\n"
        
        services = architecture.get("services", [])
        if services:
            md += "**核心服务**：\n\n"
            md += "| 服务名 | 职责 | API数量 |\n"
            md += "|--------|------|--------|\n"
            for service in services:
                md += f"| {service.get('name', '')} | {service.get('responsibility', '')} | {service.get('api_count', 0)} |\n"
            md += "\n"
        
        md += f"**数据流**：{architecture.get('data_flow', 'N/A')}\n\n"
    
    # 数据库设计
    db_design = tech_solutions.get("database_design", {})
    if db_design:
        md += "### 5.3 数据库设计\n\n"
        tables = db_design.get("tables", [])
        if tables:
            md += "| 表名 | 核心字段 |\n"
            md += "|------|----------|\n"
            for table in tables:
                fields = ", ".join(table.get("fields", []))
                md += f"| {table.get('name', '')} | {fields} |\n"
            md += "\n"
    
    # API设计
    api_design = tech_solutions.get("api_design", {})
    if api_design:
        md += "### 5.4 API设计\n\n"
        endpoints = api_design.get("endpoints", [])
        if endpoints:
            md += "| 方法 | 路径 | 描述 |\n"
            md += "|------|------|------|\n"
            for endpoint in endpoints:
                md += f"| {endpoint.get('method', '')} | {endpoint.get('path', '')} | {endpoint.get('description', '')} |\n"
            md += f"\n**总计**：{api_design.get('total_endpoints', 0)}个端点\n\n"
    
    # 风险评估
    risks = tech_solutions.get("risks", [])
    if risks:
        md += "### 5.5 风险评估\n\n"
        md += "| 风险 | 缓解方案 |\n"
        md += "|------|----------|\n"
        for risk in risks:
            md += f"| {risk.get('risk', '')} | {risk.get('mitigation', '')} |\n"
        md += "\n"
    
    return md


def _format_acceptance_criteria(acceptance_criteria: List[Dict[str, Any]]) -> str:
    """格式化验收标准为Markdown"""
    if not acceptance_criteria:
        return "暂无验收标准"
    
    md = ""
    for item in acceptance_criteria:
        feature_id = item.get("feature_id", "")
        criteria_list = item.get("criteria", [])
        
        md += f"\n### {feature_id} 验收标准\n\n"
        for criteria in criteria_list:
            md += f"- {criteria}\n"
    
    return md


def prd_assemble_node(
    state: PrdAssembleInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> PrdAssembleOutput:
    """
    title: PRD组装
    desc: 将需求解析、用户故事、功能清单、技术方案、验收标准组装成完整的PRD文档
    integrations: 无
    """
    ctx = runtime.context
    
    # 提取数据
    parsed_req = state.parsed_req
    user_stories = state.user_stories
    features = state.features
    tech_solutions = state.tech_solutions
    acceptance_criteria = state.acceptance_criteria
    
    # 提取产品信息
    product_info = parsed_req.get("parsed", {})
    product_name = product_info.get("product_name", "未命名产品")
    core_purpose = product_info.get("core_purpose", "")
    target_users = product_info.get("target_users", [])
    business_scope = product_info.get("business_scope", [])
    priorities = product_info.get("priorities", [])
    key_metrics = product_info.get("key_metrics", [])
    
    # 当前日期
    current_date = datetime.now().strftime("%Y-%m-%d")
    
    # 统计数据
    total_stories = len(user_stories)
    mvp_stories = len([s for s in user_stories if s.get("priority") == "P0"])
    total_features = len(features)
    total_effort = sum(
        int(f.get("effort", "0").replace("人天", ""))
        for f in features
        if "人天" in f.get("effort", "")
    )
    
    # 构建PRD文档
    prd_content = f"""# 产品需求文档 (PRD)

**产品名称**：{product_name}  
**版本**：V1.0  
**日期**：{current_date}  
**状态**：待评审

---

## 目录

1. [产品概述](#1-产品概述)
2. [业务范围](#2-业务范围)
3. [用户故事](#3-用户故事)
4. [功能清单](#4-功能清单)
5. [技术方案](#5-技术方案)
6. [验收标准](#6-验收标准)
7. [关键指标](#7-关键指标)
8. [附录](#8-附录)

---

## 1. 产品概述

### 1.1 产品背景

{parsed_req.get("original_requirement", "")}

### 1.2 产品目标

{core_purpose}

### 1.3 目标用户

"""
    
    for user in target_users:
        prd_content += f"- {user}\n"
    
    prd_content += f"""

---

## 2. 业务范围

### 2.1 范围划分

"""
    
    for scope in business_scope:
        prd_content += f"- {scope}\n"
    
    prd_content += """

### 2.2 优先级规划

"""
    
    for priority in priorities:
        prd_content += f"- {priority}\n"
    
    prd_content += f"""

---

## 3. 用户故事

**统计**：共{total_stories}个故事，其中MVP故事{mvp_stories}个

{_format_user_stories(user_stories)}

---

## 4. 功能清单

**统计**：共{total_features}个功能，预估工作量{total_effort}人天

{_format_features(features)}

---

## 5. 技术方案

{_format_tech_solutions(tech_solutions)}

---

## 6. 验收标准

{_format_acceptance_criteria(acceptance_criteria)}

---

## 7. 关键指标

"""
    
    for metric in key_metrics:
        prd_content += f"- {metric}\n"
    
    prd_content += """

---

## 8. 附录

### 8.1 术语表

| 术语 | 定义 |
|------|------|
| MVP | 最小可行产品 |
| AC | 验收标准 |
| P0/P1/P2 | 优先级：必须/重要/可选 |

### 8.2 文档信息

- **创建时间**：{current_date}
- **文档版本**：V1.0
- **用户故事数**：{total_stories}
- **功能数**：{total_features}
- **预估工期**：{total_effort}人天

---

*本文档由AI PRD生成器自动生成*
"""
    
    return PrdAssembleOutput(draft_prd=prd_content)
