# Execution Guards

本文件承接 `paper-write-sci` 的细则。`SKILL.md` 保留主流程，遇到章节职责、数字、缩写、主张边界或逻辑审查时按需读取本文件和对应模板。

## 读取条件

- 章节串位、Discussion 重写、全文终审
- `.tex` 可读性、数字、缩写或逻辑树审查
- 比较主张、情态漂移、证据角色、镜像或 humanization 回归

## 章节职责

- `Introduction` 提出问题、界定空白、给出目标，核心观点/痛点/问题各有唯一主展开位置。
- `Methods` 说明如何回答问题，不写结果或解释。
- `Results` 报告事实、比较、图表锚点和验证，不提前完成 Discussion 的意义阐释。
- `Discussion` 解释意义、文献关系、机制/临床价值、局限和未来方向，不压缩重写 Results。
- `Conclusion` 收束贡献与边界，不引入新证据。

`section-role-check` 每轮回答章节职能、上一节压缩复述、数字与章节错位、遗漏任务和 Discussion 解释比例。使用 `references/templates/section-role-check-template.md`。用户聚焦 Discussion 或表达“讨论像结果/减少重复/更像人写的 discussion”时，必须额外使用 `discussion-role-check-template.md`。

### Discussion audit

输出复述句、空心评论、缺失解释任务和应保留的定量锚点。每段默认最多一个服务于解释的定量锚点，不追求覆盖所有主图。除复述检查外，填写段落任务卡，记录核心思想/思想转变、证据支撑、可泛化含义和适用边界。只写“开发了一种新方法”不能完成思想任务。

## 科学主张护栏

### 比较方向

按 `config.yaml:comparison_claim_check` 建立比较主张表，至少填写对象、任务/读出、指标、参照标准、允许结论范围和不能推出的结论。`improve`、`superior`、`optimal` 等方向性词没有同时绑定任务和参照标准时保持 `block`，直到作者或 AI 完成语义确认。运行 `scripts/check_claim_direction.py` 只做定位，不替代语义判断。

### 情态与因果

运行 `scripts/check_modality_drift.py` 比较改写前后文本。`associated with -> leads to`、`suggests -> demonstrates` 等是可能的证据强化，`reduce -> can reduce` 等是可能的证据弱化。任何变化都要在 `modality-check-template.md` 记录是否授权。

### 证据角色

在写作前按 `config.yaml:evidence_role_map` 区分 derivation、candidate_selection、internal_evaluation、external_evaluation、independent_validation、exploratory_mechanism 和 clinical_interpretation。外部评价不得写成训练参与或候选选择。

### Results—Discussion bridge

用 `result-discussion-bridge-template.md` 记录“Results 观察—不能直接推出的结论—可讨论的高层含义—适用边界—后续证据”。技术评价、临床解释和生物学机制没有独立证据时不能互相替代。

### Limitations 与读者记忆点

Limitations audit 同时记录有效范围、具体边界、可修复性、基础性失效误读风险、与主体 Discussion 的重复风险和后续路径。Reader takeaway 分别记录 Results 观察、Discussion 思想和 Conclusion 收束，检查是否有多个竞争性的第一贡献。

## 写作节奏与 `.tex` 可读性

- 少用无结构的 `X: Y`、`This suggests: ...` 等冒号解释句。冒号保留给 panel 标签、列表、方法字段、术语定义或期刊格式。
- Introduction 的重复只有在引出背景、界定空白、限定对象、提出目标或收束贡献时才保留。
- 新段落用空行。同段的并列证据、panel、比较项和局限项逐行写，不机械逐句断行。
- 只改自然语言块，不重排行敏感结构，如注释拼接、宏参数、命令密集行和环境头尾。
- Results 顺序是功能约束，不是固定句式。保留负结果、异质性、非单调关系和任务依赖性。

## 数字审查

任何新增、改写或重述的样本量、百分比、P 值、HR/OR/RR/AUC/C-index、效应值、置信区间、阈值、随访时长或版本号，都要先通过数字审查。每个 runner 复核来源、语境适用性和解读边界，任一阻塞意见都禁止写入正文。配置、并发和模板以 `config.yaml:number_check` 为准，记录写入本轮 `number-check/`。

禁止凭经验补数字、从图感受估值、跨语境套用数字，或把显著性写成效果大小。

## 全文缩写一致性

作用域以 `config.yaml:abbreviation_check` 为准，覆盖所有承载正文语义的 `.tex`，包括 Abstract、Figure Legends 和 Supplementary Materials 及 `\\input{}`/`\\include{}` 引入的文件。

1. 落笔前建立 `analysis/abbreviation-inventory.md`，登记缩写、全称、全文首次位置、允许写法和冲突写法。
2. 新缩写先判断全文复用收益，局部方便不足以新增。
3. 修改后回查 inventory，结束前对全部作用域复扫并更新 `analysis/consistency-check.md`。
4. 全文首次出现必须定义，后文表面形式统一。只检查当前文件不算完成。

## 逻辑审查

逻辑树至少包含核心问题、主/次线论点、关键证据和章节映射，保存为 `analysis/logic-tree.md`。每轮回答主线清晰度、证据充分性、章节顺序和断裂/矛盾/冗余/跳跃。每个 runner 独立重建逻辑树，阻塞问题修复后再审，直到最新轮次没有实质问题。

## 全文一致性终审

检查 Abstract/Results/Discussion 数字、缩写 inventory、Figure/Table 编号和图注、Introduction→Results/Discussion 回应、Introduction 去重复、冒号密度、作者风格、比较主张绑定、证据角色、Results—Discussion bridge、Limitations、reader takeaway，以及启用 humanization 时 t0/t1 的数字/术语/情态/因果/段落边界回归。

## 镜像、作者审核与 humanization

`config.yaml:bilingual_mirror.enabled` 为 `true` 时运行 `scripts/check_mirror_alignment.py`，检查标题数量、标题层级顺序和段落边界，不判断翻译质量。`author_review_gate.mode=chinese_before_english` 时中文审查通过前不得写英文。

`humanization_handoff.enabled=true` 时先冻结科学稿 t0，再处理表达，最后回归 t1。段意变化就回到作者审核门，不能把表达层结果当作科学审查通过。

## 失败边界

缺输入、配置、证据或外部依赖时停止依赖步骤，保留错误证据，从最近失败步骤恢复。不得用关键词命中代替语义判断，不得跳过必需审查、作者审核或阻塞问题修复。
