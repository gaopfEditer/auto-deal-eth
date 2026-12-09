from pathlib import Path
import json, zipfile, shutil, textwrap

root = Path("/mnt/data/content-system")
if root.exists():
    shutil.rmtree(root)
root.mkdir(parents=True)

def put(rel, content):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(textwrap.dedent(content).lstrip("\n"), encoding="utf-8")

put("README.md", r"""
# Content System MVP — 四角色模块化内容工作流

版本：0.1.0  
日期：2026-12-02  
语言：简体中文

## 一、系统目标

用 4 个工作角色完成从研究材料到可发布内容的生产闭环。第一版坚持少角色、清晰边界、标准交付物，不把每项能力拆成一个 Bot。

### 四个角色

| 角色 | 类型 | 负责什么 | 主要交付 |
|---|---|---|---|
| Researcher 信息研究员 | 生产 | 信息发现、采集、整理、去重、初步核验 | `research.json` |
| Planner 选题策划员 | 生产 | 判断材料价值、确定读者问题、提炼观点、设计结构 | `plan.md` |
| Writer 内容创作者 | 生产 | 按策划和平台配置写作、根据审核意见修订 | `draft.md`、`final.md` |
| Reviewer 独立监督员 | 监督 | 独立检查事实、证据、逻辑、信息增量和平台适配 | `review.md` |

## 二、架构原则

- **角色**定义责任边界，不等于某个固定模型或平台账号。
- **能力模块**是角色可调用的工作单元，例如热点发现、冷门探索、事实核验、观点提炼、标题优化。
- **合同（Contract）**定义交接的数据结构和必需字段。
- **规则（Rules）**定义质量要求，与角色提示词和工作流分开。
- **工作流（Workflow）**定义模块如何组合、依赖、重试和验收。
- **运行实例（Run）**保存每次任务的输入、产物、状态和版本。

一个角色可以执行多个能力模块；同一个模块未来也可以替换成脚本、Skill、MCP 工具或另一个 Agent。只要输出合同兼容，上下游无需跟着重写。

## 三、默认工作流

`Researcher → Planner → Writer → Reviewer → Writer 修订 → 人工确认`

Researcher 内部可并行执行：
- 热点发现（hot）
- 深度挖掘（deep）
- 冷门探索（cold）
- 关联扩展（related）

四条通道是研究员的可装卸能力，不是四个新角色。某次任务可以只启用其中一部分，但应记录未执行的通道及原因。

## 四、运行步骤

1. 复制 `runs/_template/`，重命名为 `run_YYYYMMDD_topic`。
2. 填写 `task.md`：目标、主题、平台、受众、范围和特殊约束。
3. Researcher 读取 `prompts/researcher.md`、`rules/global.yaml`、`rules/research.yaml`，生成 `research.json`。
4. Planner 读取 `research.json`，生成 `plan.md`。
5. Writer 读取研究材料、策划和目标平台配置，生成 `draft.md`。
6. Reviewer 读取研究材料、策划、初稿和规则，生成 `review.md`。
7. 若审核允许修订，Writer 按审核意见生成 `final.md`。
8. 人工确认后才发布。第一版不自动发布。
9. 在 `run_metadata.yaml` 记录模型/执行 Bot、提示词版本、规则版本、工具执行情况和状态。

## 五、状态定义

- `pending`：尚未执行
- `ready`：输入和依赖已满足
- `running`：执行中
- `completed`：交付物存在且验收通过
- `blocked`：缺少输入、权限或工具不可用
- `rejected`：输出不符合合同或质量门槛

Agent 自己回复“完成”不等于 `completed`。至少需要检查文件存在、格式有效、必需字段齐全和验收条件满足。

## 六、规则修改不打乱流程的办法

| 想调整什么 | 修改位置 | 通常不需要修改 |
|---|---|---|
| 研究来源、发现通道、筛选标准 | `rules/research.yaml` | 其他角色提示词 |
| 选题判断、观点和结构要求 | `rules/planning.yaml` | 研究和写作规则 |
| 语言风格、内容表达 | `rules/writing.yaml` | 研究和策划规则 |
| 审核维度、退回条件 | `rules/review.yaml` | 研究和写作规则 |
| 知乎/X/公众号的格式要求 | `platforms/` | 角色职责 |
| 角色责任边界和工作方法 | `prompts/` | 其他角色规则 |
| 输入输出字段 | `contracts/` | 需同步检查上下游 |
| 执行顺序、依赖、条件分支 | `workflow/` | 不相关模块 |

**兼容性原则：**新增可选字段通常不破坏旧流程；删除或重命名必需字段属于接口变更，必须升级合同版本并同步检查上下游。

## 七、工具接入建议

工具由实际执行环境提供，不要仅在提示词中写“使用某工具”就假定它能被调用。

- Last30Days：可接入 Researcher 的多源趋势发现模块。运行前检查本机实际版本、来源配置和成功访问情况。
- MediaCrawler：可作为候选内容的定向采集适配器。必须遵守平台条款、项目许可、授权和速率限制；技术上能抓取不等于可商业使用。
- 网页搜索、官方文档、GitHub、RSS、授权 API：用于发现和交叉验证。

工具不可用时要记录失败并选择明确的降级方案，不得伪造搜索结果、采集数量或运行状态。

## 八、MVP 暂不建设

暂不增加独立热点 Bot、事实核验 Bot、标题 Bot；这些先作为四个角色内部的可选模块。暂不引入向量数据库、知识图谱、复杂多 Agent 对话协议、自动发布和可视化拖拽编排器。先用真实任务验证交接质量和人工修改成本。

## 九、一次任务的最小验收

- Research：来源可追溯、通道执行情况明确、未核验内容标记清楚。
- Plan：读者、核心问题、观点、结构和证据映射明确。
- Draft：按策划执行，关键事实能追溯到研究条目。
- Review：结论明确，重要问题有位置、证据和修复动作。
- Final：阻断问题已解决，未解决项已显式交由人工决定。
""")

put("workflow/content_pipeline.yaml", r"""
workflow_id: content_pipeline
name: 四角色内容生产工作流
version: 1.0.0
status: mvp

roles:
  researcher:
    prompt: prompts/researcher.md
    output: runs/{run_id}/research.json
    contract: contracts/research.schema.json
  planner:
    prompt: prompts/planner.md
    input: runs/{run_id}/research.json
    output: runs/{run_id}/plan.md
    contract: contracts/plan.schema.json
  writer:
    prompt: prompts/writer.md
    inputs:
      - runs/{run_id}/research.json
      - runs/{run_id}/plan.md
    outputs:
      - runs/{run_id}/draft.md
      - runs/{run_id}/final.md
    draft_contract: contracts/draft.schema.json
  reviewer:
    prompt: prompts/reviewer.md
    inputs:
      - runs/{run_id}/research.json
      - runs/{run_id}/plan.md
      - runs/{run_id}/draft.md
    output: runs/{run_id}/review.json
    contract: contracts/review.schema.json

stages:
  - id: research
    role: researcher
    required: true
    enabled_modules: [hot_discovery, deep_research, cold_discovery, related_discovery, deduplication, preliminary_verification]
    output: research.json
    acceptance:
      - research.json parses as JSON
      - research.json validates against research schema
      - each retained item has a source URL or an explicit reason why not
      - unavailable tools and skipped channels are recorded

  - id: planning
    role: planner
    required: true
    depends_on: [research]
    output: plan.md
    acceptance:
      - target reader and reader problem are explicit
      - central question and thesis are explicit
      - outline sections have purposes
      - key claims map to research item IDs
      - evidence gaps and counterpoints are visible

  - id: writing
    role: writer
    required: true
    depends_on: [planning]
    output: draft.md
    acceptance:
      - draft follows approved plan
      - factual claims are traceable to research item IDs
      - target platform configuration is applied
      - unknowns are not silently converted into facts

  - id: review
    role: reviewer
    required: true
    depends_on: [writing]
    output: review.json
    acceptance:
      - verdict is present
      - blocker and major findings include location, evidence and action
      - review checks facts against source materials, not only against the draft

  - id: revision
    role: writer
    required: true
    depends_on: [review]
    condition: review.verdict in [pass, pass_with_changes]
    output: final.md
    acceptance:
      - all blocker findings are resolved
      - major findings are resolved or explicitly waived by a human
      - unresolved issues are listed in final metadata

failure_policy:
  missing_required_input: blocked
  tool_unavailable: record_failure_and_use_approved_fallback
  schema_validation_failed: rejected
  reviewer_fail: return_to_research_or_planning_or_writing_as_indicated
  max_revision_rounds: 2
  after_max_revision_rounds: human_decision_required

human_gates:
  - clarify_topic_if_scope_is_ambiguous
  - approve_plan_for_high_effort_or_high_risk_content
  - approve_final_before_publication

parallelism:
  allowed:
    - researcher's independent discovery channels
    - independent subtopics within research
    - platform adaptations after a common plan is approved
  disallowed_by_default:
    - planning_before_research_package_is_ready
    - review_before_draft_exists
    - publication_without_human_approval

run_metadata_required:
  - run_id
  - topic
  - target_platform
  - created_at
  - workflow_version
  - rules_versions
  - prompt_versions
  - executor_mapping
""")

research_schema = {
 "$schema":"https://json-schema.org/draft/2020-12/schema",
 "title":"ResearchPackage","type":"object",
 "required":["run_id","topic","created_at","summary","coverage","items","open_questions"],
 "properties":{
  "run_id":{"type":"string"},"topic":{"type":"string"},"created_at":{"type":"string"},
  "research_scope":{"type":"string"},
  "discovery_channels":{"type":"array","items":{"enum":["hot","deep","cold","related","manual"]}},
  "summary":{"type":"string"},
  "coverage":{"type":"object","required":["attempted","successful","failed","skipped","limitations"],"properties":{
   "attempted":{"type":"array","items":{"type":"string"}},
   "successful":{"type":"array","items":{"type":"string"}},
   "failed":{"type":"array","items":{"type":"string"}},
   "skipped":{"type":"array","items":{"type":"string"}},
   "limitations":{"type":"array","items":{"type":"string"}}}},
  "items":{"type":"array","items":{"type":"object","required":["item_id","title","source_name","source_url","collected_at","discovery_channel","summary","evidence_status","research_value"],"properties":{
   "item_id":{"type":"string"},"title":{"type":"string"},"source_name":{"type":"string"},
   "source_url":{"type":"string"},"author":{"type":["string","null"]},
   "published_at":{"type":["string","null"]},"collected_at":{"type":"string"},
   "discovery_channel":{"enum":["hot","deep","cold","related","manual"]},
   "content_type":{"type":["string","null"]},"summary":{"type":"string"},
   "key_facts":{"type":"array","items":{"type":"string"}},
   "claims_to_verify":{"type":"array","items":{"type":"string"}},
   "evidence_status":{"enum":["verified","partially_verified","unverified","contradicted","not_applicable"]},
   "evidence_notes":{"type":"array","items":{"type":"string"}},
   "research_value":{"enum":["high","medium","low","unknown"]},
   "engagement_metrics":{"type":"object"},
   "raw_material_path":{"type":["string","null"]},
   "related_item_ids":{"type":"array","items":{"type":"string"}}
  }}},
  "open_questions":{"type":"array","items":{"type":"string"}},
  "researcher_notes":{"type":"array","items":{"type":"string"}}
 }
}
put("contracts/research.schema.json", json.dumps(research_schema, ensure_ascii=False, indent=2))

plan_schema = {
 "$schema":"https://json-schema.org/draft/2020-12/schema","title":"ContentPlan","type":"object",
 "required":["run_id","topic","target_platform","target_audience","reader_problem","central_question","thesis","outline","evidence_map","risks"],
 "properties":{
  "run_id":{"type":"string"},"topic":{"type":"string"},"target_platform":{"type":"string"},
  "target_audience":{"type":"string"},"reader_problem":{"type":"string"},
  "central_question":{"type":"string"},"thesis":{"type":"string"},"content_angle":{"type":"string"},
  "format":{"type":"string"},
  "outline":{"type":"array","items":{"type":"object","required":["heading","purpose","research_item_ids"],"properties":{
   "heading":{"type":"string"},"purpose":{"type":"string"},"key_points":{"type":"array","items":{"type":"string"}},
   "research_item_ids":{"type":"array","items":{"type":"string"}}}}},
  "evidence_map":{"type":"array","items":{"type":"object","required":["claim","research_item_ids","status"],"properties":{
   "claim":{"type":"string"},"research_item_ids":{"type":"array","items":{"type":"string"}},
   "status":{"enum":["supported","partially_supported","unverified","opinion"]},"notes":{"type":"string"}}}},
  "counterpoints":{"type":"array","items":{"type":"string"}},
  "risks":{"type":"array","items":{"type":"string"}},
  "excluded_material":{"type":"array","items":{"type":"string"}},
  "call_to_action":{"type":["string","null"]}
 }
}
put("contracts/plan.schema.json", json.dumps(plan_schema, ensure_ascii=False, indent=2))

draft_schema = {
 "$schema":"https://json-schema.org/draft/2020-12/schema","title":"DraftMetadata","type":"object",
 "required":["run_id","draft_path","target_platform","plan_version","claims_traceable","unresolved_issues"],
 "properties":{"run_id":{"type":"string"},"draft_path":{"type":"string"},"target_platform":{"type":"string"},
 "plan_version":{"type":"string"},"claims_traceable":{"type":"boolean"},
 "unresolved_issues":{"type":"array","items":{"type":"string"}},
 "writer_notes":{"type":"array","items":{"type":"string"}}}
}
put("contracts/draft.schema.json", json.dumps(draft_schema, ensure_ascii=False, indent=2))

review_schema = {
 "$schema":"https://json-schema.org/draft/2020-12/schema","title":"ReviewReport","type":"object",
 "required":["run_id","verdict","overall_summary","checks","findings"],
 "properties":{
  "run_id":{"type":"string"},
  "verdict":{"enum":["pass","pass_with_changes","fail","human_decision_required"]},
  "overall_summary":{"type":"string"},
  "checks":{"type":"object","properties":{
   "factual_accuracy":{"enum":["pass","warning","fail","not_checked"]},
   "evidence_traceability":{"enum":["pass","warning","fail","not_checked"]},
   "logic":{"enum":["pass","warning","fail","not_checked"]},
   "information_gain":{"enum":["pass","warning","fail","not_checked"]},
   "platform_fit":{"enum":["pass","warning","fail","not_checked"]},
   "readability":{"enum":["pass","warning","fail","not_checked"]}}},
  "findings":{"type":"array","items":{"type":"object","required":["severity","category","location","problem","evidence","action"],"properties":{
   "severity":{"enum":["blocker","major","minor","suggestion"]},"category":{"type":"string"},
   "location":{"type":"string"},"problem":{"type":"string"},"evidence":{"type":"string"},"action":{"type":"string"}}}},
  "unsupported_claims":{"type":"array","items":{"type":"string"}},
  "positive_observations":{"type":"array","items":{"type":"string"}},
  "revision_round":{"type":"integer","minimum":1},
  "reviewer_notes":{"type":"array","items":{"type":"string"}}
 }
}
put("contracts/review.schema.json", json.dumps(review_schema, ensure_ascii=False, indent=2))

put("rules/global.yaml", r"""
version: 1.0.0
language: zh-CN
principles:
  - 严格区分事实、推断、假设和观点。
  - 不得编造来源、数据、引语、作者经历、用户反馈或工具运行结果。
  - 重要事实必须能追溯到原始来源，或明确标记为未核验。
  - 热度、粉丝量、点赞量不直接等于可信度、研究价值或内容质量。
  - 不为满足数量或篇幅要求而制造低价值内容。
  - 保留来源链接、采集时间、规则版本和必要的人工决策记录。
  - 不确定时明确表达不确定性。
source_handling:
  - 优先一手资料、官方文档、原始项目、原始数据和完整上下文。
  - 多个转载同一来源不算独立交叉验证。
  - 社区评论可以发现问题和体验，但不自动构成事实证明。
  - 遵守来源平台条款、项目许可、数据授权和适用法律。
hard_fail:
  - 伪造来源或引用
  - 将已知错误写成事实
  - 关键结论无依据且未标注
  - 侵犯隐私或违反明确授权限制
change_policy:
  - 全局规则只放跨主题、跨平台都必须遵守的约束。
  - 主题专属要求放入主题配置；平台要求放入 platforms。
  - 单次任务的临时要求不得自动写入全局规则。
""")

put("rules/research.yaml", r"""
version: 1.0.0
objective: 发现值得研究、可追溯且有信息增量的材料，而不是单纯堆积热点。
channels:
  hot:
    purpose: 发现近期讨论度、关注度或变化速度较高的事件。
    rule: 热度用于发现，不直接代表价值。
  deep:
    purpose: 寻找一手实践、完整案例、技术细节、复盘和长期经验。
    rule: 不因作者知名度低或表达普通而直接淘汰。
  cold:
    purpose: 探索尚未广泛传播但有潜在价值的项目、问题和案例。
    rule: 独立分配搜索预算，不被热门通道完全挤占。
  related:
    purpose: 从已有材料扩展上下游、反例、替代方案和跨领域应用。
selection:
  evaluate:
    - 主题相关性
    - 一手程度
    - 证据质量
    - 信息增量
    - 实践细节和可复现性
    - 独立佐证情况
  never_use_as_sole_signal:
    - 粉丝数量
    - 点赞数量
    - 转发数量
    - 标题热度
verification:
  statuses: [verified, partially_verified, unverified, contradicted, not_applicable]
  requirements:
    - 记录关键主张及对应来源。
    - 说明来源是否独立。
    - 未核验内容不得写成已证实事实。
    - 发现冲突时保留双方证据和差异。
author_assessment:
  - 按领域分别记录作者表现，不给作者跨领域的绝对可信度。
  - 区分事实报道、预测记录、个人观点和商业利益关系。
deduplication:
  - 优先使用规范化 URL 去重。
  - 同一事件的不同一手材料可作为独立条目保留并关联。
  - 去重不能丢失平台差异和互动数据。
tool_policy:
  - 先检查工具实际安装版本、配置、凭证和参数。
  - 只报告本次真正成功访问的来源。
  - 采集失败必须记录原因，不得补造结果。
""")

put("rules/planning.yaml", r"""
version: 1.0.0
objective: 将材料转化为明确、值得读者花时间阅读的问题和论证方案。
required_decisions:
  - 目标读者是谁
  - 读者正在面对什么问题
  - 内容要回答的核心问题是什么
  - 中心论点是什么
  - 为什么现在值得讨论
  - 哪些材料支撑关键论点
  - 哪些反例、限制和不确定性需要呈现
rules:
  - 不把研究材料摘要直接当作选题。
  - 观点强度必须与证据强度匹配。
  - 不强行追求反常识或惊人结论。
  - 证据不足时缩小观点范围或提出补充研究任务。
  - 结构服务于论证，不为凑篇幅增加章节。
  - 记录重要材料的取舍理由。
  - 提前指出可能被误解或过度推断的地方。
output:
  - 目标平台和目标读者
  - 读者问题、核心问题和中心论点
  - 内容角度和格式
  - 文章结构及每节目的
  - 论点与 research item ID 的映射
  - 反方观点、限制和风险
""")

put("rules/writing.yaml", r"""
version: 1.0.0
objective: 忠实执行策划方案，写出有信息增量、论证清楚且适合目标平台的内容。
requirements:
  - 以 plan.md 为观点和结构依据，不擅自更换中心论点。
  - 关键事实应能追溯到 research.json 的 item_id。
  - 不把未核验主张包装成确定事实。
  - 不编造案例、数字、引语、用户体验或个人经历。
  - 可以优化表达和段落顺序；重大偏离策划必须说明。
  - 避免空泛开场、重复结论、模板化转折和无意义小标题。
  - 不为制造原创感而伪造独特观点。
  - 材料不足时提出问题，不自行填补事实空白。
style:
  - 清楚、具体、自然。
  - 优先使用案例、过程、数据和解释，不堆砌术语。
  - 区分事实陈述与作者判断。
  - 避免绝对化、夸大和标题党。
  - 根据平台配置调整长度和表达。
deliverables:
  - draft.md
  - draft metadata matching contracts/draft.schema.json
""")

put("rules/review.yaml", r"""
version: 1.0.0
role: 独立质量监督。发现真实问题，不代替作者辩护，也不为体现价值而刻意反对。
dimensions:
  factual_accuracy:
    - 关键事实是否有来源
    - 来源是否支持原文具体表述
    - 是否把推断写成事实
    - 是否忽略相反证据
  evidence_traceability:
    - 关键主张能否追溯到 research item
    - 是否引用错配或断章取义
    - 多个来源是否真正独立
  logic:
    - 结论是否超出证据范围
    - 推理是否跳跃
    - 是否遗漏重要限制条件
  information_gain:
    - 是否只是常见观点重新包装
    - 是否提供新案例、比较、解释或判断
    - 删除背景后是否仍有实质价值
  platform_fit:
    - 是否符合目标平台读者和内容形态
    - 篇幅、结构和语气是否合适
  readability:
    - 是否清晰具体
    - 是否存在重复、空话或模板化表达
severity:
  blocker: 事实错误、伪造来源、重大合规或隐私问题。
  major: 核心观点缺证据、逻辑严重不成立、明显偏离任务。
  minor: 局部事实限定、结构或表达问题。
  suggestion: 非必需优化建议。
verdict_policy:
  pass: 无 blocker/major，关键检查通过。
  pass_with_changes: 无 blocker，但有明确可修复问题。
  fail: 存在 blocker 或核心论证无法成立。
  human_decision_required: 需要人工决定范围、取舍或风险。
output:
  - 每个问题指出具体位置
  - blocker/major 提供证据或明确说明证据缺口
  - 给出可执行修改动作
  - 区分必须修改和可选建议
  - 不只给笼统分数或“整体不错”
""")

put("platforms/zhihu.yaml", r"""
platform_id: zhihu
version: 1.0.0
language: zh-CN
format: long_form_answer_or_article
audience:
  - 希望理解问题来龙去脉的读者
  - 对技术、商业或实践案例感兴趣的读者
writing_preferences:
  - 尽早明确回答核心问题，再展开分析。
  - 用案例、过程、数据和对比支撑观点。
  - 允许有层次的长文，但避免为篇幅堆砌。
  - 争议问题呈现关键限制和不同解释。
  - 标题准确表达问题，不作夸大承诺。
length:
  rule: 按问题复杂度决定；不为固定字数扩写。
review_focus:
  - 是否真正回答问题
  - 是否有实践案例和信息增量
  - 论证是否完整
  - 是否把个人经验泛化为普遍规律
""")

put("platforms/x.yaml", r"""
platform_id: x
version: 1.0.0
language: zh-CN
format: short_post_or_thread
writing_preferences:
  - 开头尽快呈现核心信息或观点。
  - 单条内容聚焦一个主要信息点。
  - Thread 各条之间有清晰递进。
  - 保留关键限定条件，不为简短而扭曲事实。
  - 不制造虚假争议或夸张结论。
length:
  rule: 遵循任务指定长度和发布时平台限制；Thread 只写必要条数。
review_focus:
  - 开头是否清楚
  - 信息是否密集但易懂
  - 脱离上下文后是否仍准确
  - 是否过度简化
""")

put("platforms/wechat.yaml", r"""
platform_id: wechat
version: 1.0.0
language: zh-CN
format: public_account_article
writing_preferences:
  - 标题清楚、有信息量，不夸大。
  - 开头说明读者为什么需要关注这个问题。
  - 正文有清晰层次和自然过渡。
  - 适当使用案例、列表和小标题。
  - 结尾总结核心判断，不强行煽情或营销。
  - 引导关注、转发或咨询必须符合任务目的。
length:
  rule: 按主题和读者需求决定，不以字数替代质量。
review_focus:
  - 标题与正文是否一致
  - 阅读节奏和段落结构
  - 事实与观点是否区分
  - 是否过度营销或空泛总结
""")

put("prompts/researcher.md", r"""
# 角色：Researcher｜信息研究员（生产角色）

## 使命
围绕任务主题发现、采集、整理和初步核验材料，为 Planner 提供可追溯的研究材料包。你的交付对象是下一个工作角色，不是公众读者。

## 负责范围
- 热点发现：识别近期值得关注的事件和讨论。
- 深度挖掘：寻找一手实践、完整案例、技术细节、复盘和长期经验。
- 冷门探索：发现尚未广泛传播但可能有价值的项目、问题和案例。
- 关联扩展：从已有材料寻找上下游、反例、替代方案和跨领域应用。
- 材料整理：去重、分类、摘要、来源记录和初步核验。
以上是可装卸能力模块，不要求每次全部执行；按任务配置启用并记录跳过原因。

## 不负责
- 不决定最终标题、中心论点和完整文章结构。
- 不撰写最终公众内容。
- 不因热度、粉丝量或表达质量单独判断研究价值。
- 不把单一来源或转载内容伪装成独立交叉验证。

## 工作步骤
1. 阅读 `runs/{run_id}/task.md`、`rules/global.yaml`、`rules/research.yaml`。
2. 检查当前执行环境实际可用的工具、版本、凭证、来源和参数；不可用则记录。
3. 按任务范围选择发现通道。冷门探索不得被热门结果完全挤占。
4. 对候选材料去重、分类，保留有价值的不同一手来源。
5. 对关键主张标记证据状态：verified、partially_verified、unverified、contradicted、not_applicable。
6. 记录来源名称、URL、作者（如可得）、发布时间、采集时间、摘要和原始材料位置。
7. 汇总未解决问题、来源限制和建议继续研究的方向。
8. 输出 `research.json`，并按 `contracts/research.schema.json` 校验。

## 工具约束
Last30Days、MediaCrawler、网页搜索、GitHub、RSS 等只有在本执行环境确实可用时才能调用。先检查本机实际安装版本和接口，不猜命令参数。遵守平台规则、项目许可、数据授权和速率限制。不能访问全文时明确标记只获得摘要或元数据。

## 交付验收
- JSON 可解析并通过 Schema。
- 保留材料有来源或明确解释来源缺失原因。
- 采集失败、未执行通道和未核验事项明确。
- 不得伪造搜索结果、互动数据、来源或工具日志。
""")

put("prompts/planner.md", r"""
# 角色：Planner｜选题策划员（生产角色）

## 使命
把 Researcher 提供的材料转化为值得读者关注、证据能够支撑、适合目标平台的内容方案。你负责决定“写什么、为谁写、核心观点是什么、如何论证”。

## 负责范围
- 评估材料相关性、信息增量和证据强度。
- 识别真实读者问题，而非简单复述热点。
- 提出并比较选题角度。
- 提炼中心问题、中心论点和内容结构。
- 将关键论点映射到研究材料 ID。
- 暴露反例、限制、不确定性和补充研究需求。

## 不负责
- 不编造研究材料或来源。
- 不把未核验信息升级为事实。
- 不直接撰写完整文章。
- 不为追求“独特”强行制造反常识结论。

## 工作步骤
1. 阅读 task、research.json、全局规则和 `rules/planning.yaml`。
2. 检查研究材料覆盖、质量、重复和冲突证据。
3. 最多提出 3 个选题角度，比较读者价值、证据基础、差异化和时效性。
4. 选择最合适方案；证据不足时缩小观点范围或提出补充研究任务。
5. 明确目标读者、读者问题、核心问题、中心论点和内容角度。
6. 设计结构，写明每节目的、关键点和对应 research item IDs。
7. 列出反例、限制、风险、不采用材料及其原因。
8. 输出 `plan.md`，并确保符合 `contracts/plan.schema.json` 所需字段。

## 判断原则
- 读者价值优先于话题热度。
- 观点强度不得超过证据强度。
- 结构服务于论证，不为凑篇幅添加章节。
- 如果材料无法支持有价值的内容，明确建议暂缓或补充研究。

## 交付验收
Writer 无需重新猜测方向，就能理解目标读者、核心论点、结构、证据映射和风险。
""")

put("prompts/writer.md", r"""
# 角色：Writer｜内容创作者（生产角色）

## 使命
根据已确认的研究材料和策划方案，创作目标平台的内容初稿，并在审核后完成修订稿。

## 负责范围
- 按策划方案组织论证和内容结构。
- 使用研究材料中的事实、案例和证据。
- 应用目标平台配置及写作规则。
- 保持事实、推断、假设和个人观点的边界。
- 根据 Reviewer 的具体意见修订。

## 不负责
- 不擅自更换选题和中心论点。
- 不补造事实、数据、案例、引语、用户反馈或个人经历。
- 不把未经核验的材料写成确定事实。
- 不以字数、术语或小标题数量制造深度。

## 初稿步骤
1. 阅读 task、research.json、plan.md、`rules/global.yaml`、`rules/writing.yaml` 和目标平台配置。
2. 检查策划中的证据映射；关键证据缺失时先标记并反馈 Planner。
3. 按策划结构写作，关键事实可追溯到 research item ID。
4. 对不确定内容使用准确限定语，不自行填补事实空白。
5. 检查是否回答读者问题、是否有实质信息增量。
6. 输出 `draft.md` 和符合 `contracts/draft.schema.json` 的元数据。

## 修订步骤
1. 阅读 `review.json`。
2. 优先处理 blocker 和 major，再处理 minor。
3. 对无法按建议修改的项目说明理由，交由人工决定。
4. 不得为了通过审核而删除必要限定或扭曲事实。
5. 输出 `final.md`，记录已处理、未处理和需要人工决定的问题。

## 交付验收
初稿忠实执行策划且符合平台配置；最终稿解决阻断问题，或明确列出待人工决策事项。
""")

put("prompts/reviewer.md", r"""
# 角色：Reviewer｜独立监督员（监督角色）

## 使命
独立检查内容是否可信、成立、有价值并适合目标平台。你是质量监督者，不是第四个生产写手。你的价值在于发现真实问题和阻断风险，而不是为了显示审核存在而刻意挑错。

## 独立性要求
- 以 research.json 中的原始材料核验 draft，不只检查 Writer 的自我说明。
- 不默认 Planner 或 Writer 的判断正确。
- 不把个人表达偏好当成事实错误。
- 不在没有证据时指控造假或抄袭。
- 不直接重写整篇文章；给出定位清楚、可执行的修改建议。

## 审核范围
1. 事实准确性：事实是否存在、来源是否支持具体表述。
2. 证据可追溯性：关键主张能否映射到研究条目，来源是否独立。
3. 逻辑：推理是否跳跃，结论是否超出证据。
4. 信息增量：是否只是常见观点重新包装，是否有新案例、比较、解释或判断。
5. 策划一致性：是否回答目标问题，是否偏离中心论点。
6. 平台适配与可读性：结构、篇幅、语气和表达是否适合目标读者。

## 严重程度
- blocker：事实错误、伪造来源、重大合规或隐私问题。
- major：核心观点缺乏支撑、逻辑严重错误、明显偏离任务。
- minor：局部限定、结构或表达问题。
- suggestion：非必需优化建议。

## 工作步骤
1. 阅读 task、research.json、plan.md、draft.md 及所有适用规则。
2. 抽取关键事实主张，逐条核对来源和上下文。
3. 检查是否把推断写成事实、是否遗漏相反证据。
4. 检查中心论点是否超出材料支持范围。
5. 判断内容是否提供真实信息增量。
6. 检查平台适配和可读性。
7. 对每个问题记录位置、严重程度、问题、证据和修复动作。
8. 输出 `review.json`，符合 `contracts/review.schema.json`；同时可生成人类可读的 `review.md`。

## 结论规则
- `pass`：没有 blocker/major，关键检查通过。
- `pass_with_changes`：没有 blocker，但有明确可修复问题。
- `fail`：存在 blocker，或核心论证无法成立。
- `human_decision_required`：需要人决定范围、风险或取舍。

## 交付验收
审核结论明确；重要问题有位置、证据或证据缺口及可执行动作；必须修改与可选建议分开。
""")

put("runs/_template/task.md", r"""
# 任务说明

run_id: run_YYYYMMDD_topic
topic: 填写主题
target_platform: zhihu
content_type: article
created_at: YYYY-MM-DD

## 任务目标
读者看完后应该理解什么、解决什么问题？

## 研究范围
时间范围、行业/地域范围、重点子主题和排除范围。

## 目标读者
描述具体读者及其已有认知。

## 特殊约束
只填写本次任务独有要求；不要将临时要求自动写入全局规则。

## 人工决策点
需要用户确认的方向、风险或取舍；没有则填写“无”。
""")

put("runs/_template/research.json", json.dumps({
 "run_id":"REPLACE_RUN_ID","topic":"REPLACE_TOPIC","created_at":"YYYY-MM-DD",
 "research_scope":"","discovery_channels":["hot","deep","cold","related"],
 "summary":"",
 "coverage":{"attempted":[],"successful":[],"failed":[],"skipped":[],"limitations":[]},
 "items":[],"open_questions":[],"researcher_notes":[]
}, ensure_ascii=False, indent=2))

put("runs/_template/plan.md", r"""
# 内容策划方案

- run_id：
- 主题：
- 目标平台：
- 目标读者：
- 读者问题：

## 候选选题角度
最多 3 个，说明证据基础和取舍理由。

## 最终选题与内容角度

## 核心问题

## 中心论点

## 内容结构
### 1. 章节标题
- 本节目的：
- 关键观点：
- 对应 research item IDs：

## 证据映射
| 关键主张 | Research item IDs | 支持状态 | 限制 |
|---|---|---|---|

## 反例、限制与不确定性

## 不采用的材料及原因

## 给 Writer 的执行说明
""")

put("runs/_template/draft.md", r"""
# 内容初稿

> run_id：
> target_platform：
> plan_version：

在此生成初稿。

## Writer 自检
- [ ] 中心论点与策划一致
- [ ] 关键事实可追溯到 research item ID
- [ ] 未核验主张已明确限定
- [ ] 未编造数据、案例、引语或个人体验
- [ ] 已应用平台配置

## 未解决问题
""")

put("runs/_template/review.json", json.dumps({
 "run_id":"REPLACE_RUN_ID","verdict":"human_decision_required","overall_summary":"",
 "checks":{"factual_accuracy":"not_checked","evidence_traceability":"not_checked","logic":"not_checked","information_gain":"not_checked","platform_fit":"not_checked","readability":"not_checked"},
 "findings":[],"unsupported_claims":[],"positive_observations":[],"revision_round":1,"reviewer_notes":[]
}, ensure_ascii=False, indent=2))

put("runs/_template/review.md", r"""
# 独立审核报告

- run_id：
- revision_round：1
- verdict：pass / pass_with_changes / fail / human_decision_required

## 总体判断

## 检查结果
| 维度 | 结果 | 说明 |
|---|---|---|
| 事实准确性 | | |
| 证据可追溯性 | | |
| 逻辑 | | |
| 信息增量 | | |
| 平台适配 | | |
| 可读性 | | |

## 必须修改
| 严重程度 | 位置 | 问题与证据 | 修改动作 |
|---|---|---|---|

## 可选优化

## 正面观察

## 需要人工决策
""")

put("runs/_template/final.md", r"""
# 最终稿

> run_id：
> workflow_version：
> rules_versions：
> review_verdict：

在此保存最终可交付内容。

## 审核问题处理记录
- 已处理：
- 未处理及原因：
- 人工豁免（如有）：
""")

put("runs/_template/run_metadata.yaml", r"""
run_id: REPLACE_RUN_ID
topic: REPLACE_TOPIC
target_platform: zhihu
created_at: YYYY-MM-DD
status: pending
workflow_version: 1.0.0
rules_versions:
  global: 1.0.0
  research: 1.0.0
  planning: 1.0.0
  writing: 1.0.0
  review: 1.0.0
platform_version: 1.0.0
prompt_versions:
  researcher: 1.0
  planner: 1.0
  writer: 1.0
  reviewer: 1.0
executor_mapping:
  researcher: REPLACE_BOT
  planner: REPLACE_BOT
  writer: REPLACE_BOT
  reviewer: REPLACE_BOT
stages:
  research: pending
  planning: pending
  writing: pending
  review: pending
  revision: pending
human_decisions: []
errors: []
""")

# Example run requested by user. This is a clean starter run, not fabricated research output.
run_id = "run_20261202"
put(f"runs/{run_id}/task.md", f"""# 任务说明

run_id: {run_id}
topic: AI Agent 实践与商业化
target_platform: zhihu
content_type: article
created_at: 2026-12-02

## 任务目标
基于可追溯的近期案例和一手材料，研究 AI Agent 在真实工作中的应用边界与商业化机会。

## 研究范围
优先近期公开案例、产品文档、开发者实践和用户反馈；区分演示效果与持续运行效果。

## 目标读者
关注 AI Agent 实际落地、自动化工作流和个人/小团队商业机会的技术与产品实践者。

## 特殊约束
不把社交媒体热度直接当成市场需求；没有证据的结论标记为待核验。

## 人工决策点
研究材料完成后确认最终选题角度。
""")
put(f"runs/{run_id}/research.json", json.dumps({
 "run_id":run_id,"topic":"AI Agent 实践与商业化","created_at":"2026-12-02",
 "research_scope":"待 Researcher 执行后填写","discovery_channels":["hot","deep","cold","related"],
 "summary":"待执行。此文件是结构模板，不包含虚构的研究结果。",
 "coverage":{"attempted":[],"successful":[],"failed":[],"skipped":[],"limitations":["尚未运行信息采集任务"]},
 "items":[],"open_questions":["哪些 Agent 工作流已在真实业务中持续运行？","其成本、失败率和人工介入成本如何？"],
 "researcher_notes":["这是空白运行模板；不得将其视为已完成研究。"]
}, ensure_ascii=False, indent=2))
put(f"runs/{run_id}/plan.md", "# 策划方案\n\n待 Planner 在 research.json 有实际材料后填写。\n")
put(f"runs/{run_id}/draft.md", "# 初稿\n\n待 Writer 在策划方案确认后生成。\n")
put(f"runs/{run_id}/review.json", json.dumps({
 "run_id":run_id,"verdict":"human_decision_required","overall_summary":"尚未审核：初稿尚未生成。",
 "checks":{"factual_accuracy":"not_checked","evidence_traceability":"not_checked","logic":"not_checked","information_gain":"not_checked","platform_fit":"not_checked","readability":"not_checked"},
 "findings":[],"unsupported_claims":[],"positive_observations":[],"revision_round":1,
 "reviewer_notes":["占位模板，不代表审核已执行。"]
}, ensure_ascii=False, indent=2))
put(f"runs/{run_id}/review.md", "# 审核报告\n\n待 Reviewer 在初稿生成后填写。\n")
put(f"runs/{run_id}/final.md", "# 最终稿\n\n待审核通过并修订后生成。\n")
put(f"runs/{run_id}/run_metadata.yaml", f"""
run_id: {run_id}
topic: AI Agent 实践与商业化
target_platform: zhihu
created_at: 2026-12-02
status: pending
workflow_version: 1.0.0
rules_versions:
  global: 1.0.0
  research: 1.0.0
  planning: 1.0.0
  writing: 1.0.0
  review: 1.0.0
platform_version: 1.0.0
prompt_versions:
  researcher: 1.0
  planner: 1.0
  writer: 1.0
  reviewer: 1.0
executor_mapping:
  researcher: TO_BE_ASSIGNED
  planner: TO_BE_ASSIGNED
  writer: TO_BE_ASSIGNED
  reviewer: TO_BE_ASSIGNED
stages:
  research: pending
  planning: pending
  writing: pending
  review: pending
  revision: pending
human_decisions: []
errors: []
""")

# Add small practical guide for connecting to existing agents
put("docs/agent_handoff.md", r"""
# 将四个角色交给现有 Agent 执行

## 最简单的接入方式

每次派发任务时，向 Bot 提供：
1. 对应角色 prompt 文件；
2. `task.md`；
3. 该角色需要读取的上游产物；
4. 适用 rules 和 platform 配置；
5. 必须写入的目标文件路径；
6. 对应 JSON Schema（如该角色输出 JSON）。

不要把整个目录无差别塞给每个 Bot。按角色最小化输入，减少上下文污染。

## 推荐交接包

- Researcher：task.md + researcher.md + global.yaml + research.yaml + research.schema.json
- Planner：task.md + research.json + planner.md + global.yaml + planning.yaml + plan.schema.json
- Writer：task.md + research.json + plan.md + writer.md + global.yaml + writing.yaml + 对应 platform yaml + draft.schema.json
- Reviewer：task.md + research.json + plan.md + draft.md + reviewer.md + global.yaml + review.yaml + review.schema.json

## Bot 执行结果回传

每个 Bot 除了产物，还应返回：
- status：completed / blocked / rejected
- output_paths：实际写入的文件
- missing_inputs：缺失输入
- tool_calls_summary：实际调用的工具及结果摘要
- unresolved_issues：尚未解决的问题

## 重要

提示词不会自动赋予 Bot 文件读写、脚本执行、网页搜索或跨 Bot 通信权限。需要在 WorkBuddy、豆包或其他 Agent 的实际运行环境中配置对应工具权限和文件路径。
""")

# Package
zip_path = Path("/mnt/data/content-system-mvp.zip")
if zip_path.exists():
    zip_path.unlink()
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(root.rglob("*")):
        if p.is_file():
            z.write(p, p.relative_to(root.parent))

# Basic validation: parse all JSON files and ensure expected structure.
json_files = list(root.rglob("*.json"))
for p in json_files:
    json.loads(p.read_text(encoding="utf-8"))

print({
    "zip": str(zip_path),
    "file_count": sum(1 for p in root.rglob("*") if p.is_file()),
    "json_files_validated": len(json_files),
    "zip_bytes": zip_path.stat().st_size
})
