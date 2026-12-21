---
name: paper-write-sci
description: 根据 LaTeX 论文项目撰写、修订和润色 SCI 期刊论文，默认 AI 自主模式，也支持人机协作仅输出审查计划；提供作者风格化写作、数字事实核验、逻辑树多轮审查与 PDF/Word 渲染闭环。⚠️ 不适用：仅改格式/样式参数、纯参考文献管理、图片处理、非论文写作任务。
metadata:
  author: Bensz Conan
  keywords:
    - paper-write-sci
    - SCI manuscript
    - Results
    - Discussion
---
## 目标

根据 LaTeX 论文项目和 Figure/Table 注释撰写、修订或润色 SCI 稿件。默认 `autonomous` 直接修改正文，`collaborative` 只交付计划。保护事实、数字、逻辑、术语和作者风格，完成数字、章节职责、全文一致性、逻辑树以及 PDF/Word 渲染闭环。

不适用于只改格式/样式参数、纯参考文献管理、图片处理或非论文写作任务。所有中间文件放入 `<paper_dir>/.bensz-api/task-{yyyymmdd-hhmm}-{简短描述}/paper-write-sci/{yyyy-mm-dd-hh-mm}/`，明确对外交付物除外。

## 流程

### 输入

| 输入 | 必须 | 说明 |
|---|---|---|
| 论文源代码目录 | 是 | LaTeX 项目根目录 |
| Figure/Table 注释 | 是 | 每张图表支撑的论点和关键数字 |
| 用户要求 | 否 | 章节范围、保守程度或 Discussion 目标 |
| 参考论文/作者材料 | 否 | 只提炼风格，不抄句子 |
| 模式、风格 | 否 | 以 `config.yaml:mode`、`config.yaml:style` 为准 |

缺失输入时停止依赖该输入的步骤，并说明缺口。

### 执行步骤

#### 运行前

1. 确认论文目录和图表注释，定位 `main.tex` 或 `source/main.tex`，扫描 `\input{}`/`\include{}`，识别构建方式和受保护路径。
2. 运行 `python3 scripts/prepare_workspace.py --paper-dir <paper_dir> [--mode ...] [--style ...] [--topic ...] [--reference-material ...]`，确认本轮 `run_id`、计划路径和隐藏工作区。
3. 按需读取 `references/execution-guards.md`、风格文件、数字/章节/逻辑模板。风格优先级为用户指定、参考材料、`config.yaml:style.default`。Discussion 任务先用 `general-01` 守章节分工，再叠加 `bensz-01`。
4. 若 Skill 设计缺陷导致 bug，先按 `bensz-collect-bugs` 记录到 `~/.bensz-skills/bugs/`，继续当前任务。只有用户明确要求公开上报时才用本机 `gh`，不 clone 仓库。

#### 理解与规划

1. 通读正文、front/back matter 和图表注释，建立章节映射、逻辑树、缩写清单与全文一致性记录。
2. 标记章节串位、Introduction 无推进重复、数字风险和风格不一致。
3. 有比较或跨任务结论时建立比较主张表和证据角色图。主张至少记录对象、任务/读出、指标、参照标准、允许结论范围和不能推出的结论。
4. 涉及 Discussion 时建立 Results—Discussion 桥接、段落任务卡、Limitations audit 和读者记忆点。启用 `bilingual_mirror` 或 `author_review_gate` 时，先完成结构检查或作者审核门。

#### 执行

- `collaborative`：按 `config.yaml:runtime_outputs.collaborative_plan_pattern` 生成计划，包含问题、证据、建议、影响章节、图表、风格锚点、章节分工风险和风险等级，然后停止，不修改正文。
- `autonomous`：按 `Introduction -> Methods -> Results -> Discussion -> Conclusion -> Additional Information -> Figure Legends -> Supplementary Materials -> Abstract` 处理，先修事实/数字/逻辑，再改结构和表达。
- 每节先判断章节职责再选风格。新数字先过数字审查，新缩写先回查全文 inventory。
- 对方向性词运行 `scripts/check_claim_direction.py`，对改写前后文本运行 `scripts/check_modality_drift.py`。疑似情态或因果漂移必须人工确认。
- Results 保留负结果、异质性、非单调关系和任务依赖性。`improve`、`superior`、`optimal` 等词必须绑定任务、指标和参照标准。
- Discussion 不能只复述 Results，至少完成思想转变、解释含义、文献定位、临床/机制意义、局限边界或未来验证中的一项。每段默认最多保留一个服务于解释的定量锚点。
- 只对自然语言块做 `.tex` 分段分点，遵守 `config.yaml:tex_readability`，不重排行敏感 LaTeX 结构。
- 若 `humanization_handoff.enabled`，冻结科学稿 t0，完成表达层处理后对 t1 回归数字、术语、情态、因果和段落边界。段意改变时回到作者审核门。

#### 终审与构建

1. 运行 `section-role-check`，完成数字、缩写、Figure/Table、主张基准、证据角色、Results—Discussion 桥接、Limitations、读者记忆点和全文一致性复核。
2. 重建逻辑树并运行逻辑审查。启用中文镜像时运行 `scripts/check_mirror_alignment.py`，未通过作者审核门不得写英文。
3. 依次尝试项目脚本、`scripts/manuscript_tool.py`、`Makefile`、`latexmk`、`xelatex`；构建日志写入本轮 `render/`。
4. 有阻塞问题则修复并复审，保留失败证据。

可按需读取：`references/writing-style-guide.md`、`references/styles/{bensz-01,general-01,style-template}.md`、`references/templates/` 下的数字、章节职责、Discussion、逻辑、比较主张、情态、桥接、证据角色、段落任务、Limitations 和读者记忆点模板。

### 输出

- `autonomous`：目标正文 tex 的最小必要修改，必要时更新 PDF/Word。
- `collaborative`：`plans/{collaborative_plan_pattern}`，不修改正文。
- 分析、审查、日志和构建产物进入本轮隐藏工作区，协作计划和项目既有最终 PDF/Word 按配置交付。

### 输出管理

新任务中间文件使用 `./.bensz-api/task-{yyyymmdd-hhmm}-{简短描述}/{skill名}/input|output|log/`。Skill 工作区保留 `analysis/`、`number-check/`、`section-role-check/`、`logic-check/`、`render/` 等配置子目录。禁止使用 `.write-paper-sci/` 和 `.write-paper/`，历史目录只允许显式兼容读取、迁移或清理。

### 校验

结束前必须完成数字审查、章节职责终审、全文缩写复扫、全文一致性终审和逻辑审查。检查结果、失败原因和未验证项写入本轮日志，不以关键词命中或模型自评代替语义判断。

### 失败与恢复

缺失输入、配置、外部依赖或构建链时停止依赖步骤，保留错误证据和已完成产物，从最近失败步骤恢复。不得编造数字、跳过作者审核门、把外部评价写成训练参与，或把观察/关联升级为未经授权的因果结论。

## 约束

- 不修改 `artifacts/`、`*.sty`、`*.cls`、`*.bst`、`*.bbx`、`*.cbx`、`latexmkrc`，不改 `main.tex` 结构，除非用户明确要求。
- 不编造数字，不把缩写检查降级为当前文件自洽，不在不同 tex 中切换同一概念的缩写或全称。
- 不为排版整齐重排无关段落，不把 SCI 正文写成冒号驱动的口语化说明。
- 不在 Introduction 无推进地重提同一观点、痛点或问题。只改指定章节时严格限制范围。
- 不使用未绑定任务、指标或参照标准的方向性词作为总体结论，不改变改写前后的情态和证据强度。
- 不把外部评价、独立验证或探索性分析改写成训练参与或候选选择。
- `Discussion` 必须承担解释或边界任务。启用镜像、作者审核或 humanization 回归时，必须完成对应门禁。

### 公共硬约束

- 任务需要落盘时，使用唯一的 `./.bensz-api/task-{yyyymmdd-hhmm}-{简短描述}/` 根目录；共享材料放入 `shared/`，Skill 专属材料放入该 Skill 的 `input/`、`output/`、`log/`。
- 正式交付物、源代码和正式计划按项目约定保存，不写入任务工作区；未经授权不覆盖、删除、迁移或远程写入。
- 项目维护变更检查 BAC 可用性并记录需求、AI 产出、工具结果、文件改动和验证摘要；BAC 只做过程审计，不替代署名、责任或合规判断。
- 不记录 API Key、访问令牌、密码、Cookie、环境/凭据文件、私有 Prompt、身份信息、本地用户名、主机名或不必要的大体积原始数据。
- 文件路径必须规范化并限制在授权项目范围内；外部 URL、子进程和网络访问遵循最小权限，防止路径遍历、SSRF 和命令注入。
- Skill 版本唯一记录在自身 `config.yaml:skill_info.version`；公开 API、协议、目录或配置变更同步文档与 `CHANGELOG.md`。
- 仅将 Skill 或 Bensz 基础设施本身的设计缺陷交给 `bensz-collect-bugs`；先脱敏写入 `~/.bensz-skills/bugs/`，当前任务不中断，只有用户明确要求才公开上报，禁止直接修改用户已安装的 Skill 源码。
<!-- End of canonical common constraints. -->

### Skill 专属约束

不得超出本 Skill description 和上方流程所声明的范围；不将未验证的信息伪装成确定结论。
