## 项目概述
- **名称**: AI PRD生成器
- **功能**: 从一句话需求自动生成专业的产品需求文档（PRD），包含需求解析、用户故事拆分、功能清单、技术方案、验收标准和自动评审迭代

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| requirement_parse | `nodes/requirement_parse_node.py` | agent | 需求解析：将一句话需求解析为结构化需求 | - | `config/req_parse_llm_cfg.json` |
| extract_product_name | `graph.py` | task | 提取产品名称 | - | - |
| user_story_gen | `nodes/user_story_gen_node.py` | agent | 用户故事生成：基于需求拆解用户故事 | - | `config/user_story_llm_cfg.json` |
| feature_list_gen | `nodes/feature_list_gen_node.py` | agent | 功能清单生成：生成功能模块和优先级 | - | `config/feature_list_llm_cfg.json` |
| tech_solution_gen | `nodes/tech_solution_gen_node.py` | agent | 技术方案生成：设计技术栈、架构、API | - | `config/tech_solution_llm_cfg.json` |
| acceptance_criteria_gen | `nodes/acceptance_criteria_gen_node.py` | agent | 验收标准生成：定义可量化的验收条件 | - | `config/acceptance_criteria_llm_cfg.json` |
| prd_assemble | `nodes/prd_assemble_node.py` | task | PRD组装：整合4路结果生成完整文档 | - | - |
| review_loop | `graph.py` | loopcond | 评审循环：调用评审子图迭代优化PRD | - | - |
| docx_gen | `nodes/docx_gen_node.py` | task | DOCX生成：将PRD转为DOCX并上传 | - | - |
| prepare_output | `graph.py` | task | 准备输出：统计最终数据 | - | - |

**类型说明**: task(task节点) / agent(大模型) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 子图清单
| 子图名 | 文件位置 | 功能描述 | 被调用节点 |
|-------|---------|------|---------|-----------|
| review_subgraph | `loop_graph.py` | PRD评审迭代子图：评审、打分、改进，直到通过或达到最大轮次 | review_loop |

## 子图节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| review_one_round | `nodes/review_one_round_node.py` | agent | 单轮评审：评审PRD并给出改进建议 | - | `config/review_llm_cfg.json` |
| update_state | `loop_graph.py` | task | 更新状态：准备下一轮评审 | - | - |
| should_continue_review | `loop_graph.py` | condition | 是否继续评审：判断是否通过或达到最大轮次 | "continue"→update_state, "finish"→END | - |

## 技能使用
- 节点`requirement_parse`使用大语言模型技能（doubao-seed-2-0-pro-260215）
- 节点`user_story_gen`使用大语言模型技能（doubao-seed-2-0-pro-260215）
- 节点`feature_list_gen`使用大语言模型技能（doubao-seed-2-0-pro-260215）
- 节点`tech_solution_gen`使用大语言模型技能（doubao-seed-2-0-pro-260215）
- 节点`acceptance_criteria_gen`使用大语言模型技能（doubao-seed-2-0-lite-260215）
- 节点`review_one_round`使用大语言模型技能（doubao-seed-2-0-pro-260215）
- 节点`docx_gen`使用文档生成技能

## 执行流程
1. **需求解析**（requirement_parse）：解析一句话需求为结构化数据
2. **提取产品名称**（extract_product_name）：从解析结果提取产品名称
3. **功能清单生成**（feature_list_gen）：生成功能模块和优先级
4. **2路并行生成**：
   - 用户故事生成（user_story_gen）
   - 技术方案生成（tech_solution_gen）
5. **验收标准生成**（acceptance_criteria_gen）：基于技术方案生成验收标准
6. **PRD组装**（prd_assemble）：汇聚所有结果生成完整PRD文档
7. **评审循环**（review_loop）：调用子图进行评审迭代，最多3轮
8. **DOCX生成**（docx_gen）：将最终PRD转为DOCX文档
9. **准备输出**（prepare_output）：统计最终数据并返回

## 输入输出
- **输入**：
  - `requirement`：一句话需求描述（必填）
  - `context`：补充信息（可选）
  
- **输出**：
  - `product_name`：产品名称
  - `version`：版本号
  - `requirement`：原始需求
  - `review_scores`：评审分数
  - `review_rounds`：评审轮次
  - `passed`：是否通过评审
  - `docx_url`：DOCX文档下载URL
  - `final_prd`：最终PRD文档（Markdown）
  - `statistics`：统计数据
