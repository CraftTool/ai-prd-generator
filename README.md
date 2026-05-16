# AI PRD 生成器

一键生成专业产品需求文档（PRD）的智能工作流系统

## 📖 项目简介

AI PRD 生成器是一个基于大语言模型的工作流系统，能够从一句话需求自动生成包含用户故事、功能清单、技术方案、验收标准的完整PRD文档，并自动评审迭代优化，最终输出专业的Word文档。

## ✨ 核心功能

### 🎯 智能解析
- **需求解析**：将模糊的一句话需求转化为结构化数据
- **目标用户识别**：自动识别产品目标用户和使用场景
- **业务范围划分**：明确MVP范围和版本规划

### 📝 内容生成
- **用户故事**：按角色拆解 As-I-So-That 格式的用户故事
- **功能清单**：按模块划分功能，标注优先级（P0/P1/P2）和工期估算
- **技术方案**：设计技术栈、系统架构、数据库表、API接口
- **验收标准**：为每个功能定义可量化的验收条件（AC）

### 🔄 自动评审
- **5维度评分**：完整性、清晰度、可量化、一致性、可行性
- **迭代优化**：不通过自动重生成，最多3轮迭代
- **质量保障**：确保PRD文档专业、完整、可落地

### 📄 文档输出
- **Markdown源码**：完整的PRD Markdown文档
- **DOCX文档**：专业格式的Word文档，包含封面、目录、页眉页脚
- **统计数据**：用户故事数、功能数、API端点、工期等关键指标

## 🚀 快速开始

### 本地运行

```bash
# 运行完整工作流
bash scripts/local_run.sh -m flow

# 运行单个节点
bash scripts/local_run.sh -m node -n requirement_parse_node
```

### HTTP服务

```bash
# 启动HTTP服务
bash scripts/http_run.sh -m http -p 5000

# 调用API
curl -X POST http://localhost:5000/run \
  -H "Content-Type: application/json" \
  -d '{
    "requirement": "做一个在线点餐系统",
    "context": "面向中小型餐厅，用户可以通过手机点餐，餐厅可以管理菜单和订单"
  }'
```

## 📊 工作流架构

```
输入：一句话需求 + 可选补充信息
         │
         ▼
    需求解析（LLM）
         │
         ├──────────┬──────────┐
         ▼          ▼          ▼
    用户故事生成  功能清单生成  技术方案生成
         │          │          │
         └──────────┼──────────┘
                    ▼
             验收标准生成
                    │
                    ▼
              PRD组装
                    │
                    ▼
          评审循环（最多3轮）
                    │
                    ▼
              DOCX生成
                    │
                    ▼
         输出：完整PRD文档
```

## 📁 项目结构

```
├── config/                    # LLM配置文件
│   ├── req_parse_llm_cfg.json        # 需求解析配置
│   ├── user_story_llm_cfg.json       # 用户故事生成配置
│   ├── feature_list_llm_cfg.json     # 功能清单生成配置
│   ├── tech_solution_llm_cfg.json    # 技术方案生成配置
│   ├── acceptance_criteria_llm_cfg.json  # 验收标准配置
│   └── review_llm_cfg.json           # 评审配置
├── src/
│   ├── graphs/
│   │   ├── state.py                  # 状态定义
│   │   ├── graph.py                  # 主图编排
│   │   ├── loop_graph.py             # 评审循环子图
│   │   └── nodes/                    # 节点实现
│   │       ├── requirement_parse_node.py
│   │       ├── user_story_gen_node.py
│   │       ├── feature_list_gen_node.py
│   │       ├── tech_solution_gen_node.py
│   │       ├── acceptance_criteria_gen_node.py
│   │       ├── prd_assemble_node.py
│   │       ├── review_one_round_node.py
│   │       └── docx_gen_node.py
│   └── main.py                       # 主入口
└── scripts/                          # 运行脚本
```

## 📋 输出示例

### 输入
```json
{
  "requirement": "做一个在线点餐系统",
  "context": "面向中小型餐厅，用户可以通过手机点餐，餐厅可以管理菜单和订单"
}
```

### 输出
```json
{
  "product_name": "中小型餐厅智能点餐系统",
  "docx_url": "https://oss.xxx/prd_document.docx",
  "final_prd": "# 产品需求文档 (PRD) ...",
  "review_scores": {
    "completeness": 9.0,
    "clarity": 8.0,
    "measurability": 9.0,
    "consistency": 9.0,
    "feasibility": 8.0
  },
  "passed": true,
  "statistics": {
    "user_stories": 12,
    "mvp_stories": 7,
    "features": 18,
    "api_endpoints": 18,
    "database_tables": 9,
    "total_effort_days": 45
  }
}
```

### 生成的PRD文档结构

1. **产品概述** - 背景、目标、目标用户
2. **业务范围** - MVP范围、版本规划
3. **用户故事** - 按角色分类的用户故事
4. **功能清单** - 模块化功能列表
5. **技术方案** - 技术栈、架构、数据库、API
6. **验收标准** - 可量化的验收条件
7. **关键指标** - 业务成功指标
8. **附录** - 术语表、文档信息

## 🔧 技术栈

- **框架**: LangGraph 1.0
- **语言**: Python 3.11+
- **LLM**: 豆包 Doubao-Seed (Pro/Lite)
- **文档生成**: coze-coding-dev-sdk

## 📝 开发指南

详细的项目结构、节点说明和开发规范请参考 [AGENTS.md](AGENTS.md)

## 📄 License

MIT
