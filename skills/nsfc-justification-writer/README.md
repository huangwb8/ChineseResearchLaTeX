# nsfc-justification-writer

为各学科的 NSFC 和其他科研基金申请书撰写、重构、审查或润色立项依据。写作从项目要解决的科学问题出发，交代已有认识、具体局限，以及解决问题能带来的新认识。研究目标、技术路线和其他章节另行处理。

## 快速开始

在支持 Skill 的宿主中指定项目目录和任务。只想看建议时，可直接这样说。

```text
请用 nsfc-justification-writer 审查 /path/to/project 的立项依据，只给建议，不改文件。
项目研究不等间隔采样下的误差界，请检查现有定理的前提与待证命题是否区分清楚。
```

需要改稿时，可以给出写入范围。

```text
请用 nsfc-justification-writer 重构 /path/to/project 的立项依据并写回正文。
项目研究春季径流峰值的空间变化。保留已有观测范围、引用和 LaTeX 结构。
请附修改理由、证据缺口、待我决定的事项、差异、备份和回滚命令。
```

提供项目根目录及可定位的立项依据正文或相关材料即可。宿主会按需读取目标 `.tex`、研究内容、研究基础和 `.bib`。若申请指南对标题、假设或篇幅有明确要求，请一并提供。

## 按科学问题组织证据

| 项目关心什么 | 立项依据怎样展开 |
| --- | --- |
| 理论命题 | 从已有结论及其条件引出待证命题，说明证明或反例的意义。 |
| 规律探索 | 从观测覆盖和分歧引出要刻画的模式或边界，可以保留开放问题。 |
| 现象解释 | 说明为什么提出这一假设，哪些结果能区分竞争解释或削弱假设。 |
| 方法与工程 | 在可比约束下讨论误差、性能、适用条件与权衡，说明科学增量。 |

这些方式可以组合。无需指定学科开关，`style.mode` 只影响行文侧重。基础研究无需补写应用承诺，探索性研究也无需预设结果。

只有在用户明确要求医学视角或正文需要论证医学主张时，才补读[医学写作指引](references/medicine.md)。指南用肺纤维化示范如何综合文献、引入前期发现、推导科学假说，并用卒中康复和人群调查示范如何提出临床与人群研究问题。仅用医学数据说明方法性质的课题沿用通用写法。

## 修订范围与交付

- 新写从材料建立论证，重构说明重要调整的理由，润色优先保留合理结构和作者声音。只审查时给出分级诊断与建议，不创建或写入正文。
- 研究意义通常用两段说明还缺什么认识、为什么值得弄清。默认在研究现状交代依据后，再展开具体问题和项目切入点。若指南要求在研究意义中简述项目目标，可按要求点题。
- 先说明已有贡献，再区分尚未解决、尚未评价和在给定条件下不能解决的问题。篇幅和段数随论证调整，字数只做统计。
- 保留公式、数值、标签、引用及影响判断的条件。改变前提、范围、因果或核心假设须有依据和授权。否则保留待决原文并完成其他修订。引用分开报告条目是否存在、元数据能否核验、文献是否支持具体主张。
- 交付说明分为论证结构改进、学术表达改进、科学歧义与证据缺口、作者决策事项。写作任务另交付完整正文提案，写入后附差异、备份和回滚信息。

## 安全写入与回滚

从仓库根目录使用 Python 3.11+ 和 PyYAML。以下命令假定已准备完整正文提案。将路径换为实际路径，其中 `/path/to/task_root` 是项目 `.bensz-api/` 下本次任务目录的绝对路径。查询历史和回滚时沿用同一目录。示例使用兼容 Bash 的终端。

```bash
export NSFC_JUSTIFICATION_WRITER_RUNS_DIR="/path/to/task_root/nsfc-justification-writer"
python3 skills/nsfc-justification-writer/scripts/run.py preview --project-root /path/to/project --proposal-file /path/to/proposal.tex --dry-run
```

**去掉 `--dry-run` 后，`preview` 默认会在检查通过后备份并写入。** 只审查时跳过默认写入。默认白名单为 `extraTex/1.1.立项依据.tex`。缺失引用键、未经允许的结构变化或目标越界会阻止默认写入。保留提案，核对引用、结构和路径后再试。脚本无法判断论证质量或引文支持性。

```bash
python3 skills/nsfc-justification-writer/scripts/run.py list-runs
python3 skills/nsfc-justification-writer/scripts/run.py diff --project-root /path/to/project --run-id <run_id>
python3 skills/nsfc-justification-writer/scripts/run.py rollback --project-root /path/to/project --run-id <run_id> --yes
```

使用实际运行编号替换 `<run_id>`。先核对差异，仅在需要恢复时执行最后一条命令。其他命令见[脚本指南](scripts/README.md)。

## 维护与验证

```bash
python3 skills/nsfc-justification-writer/scripts/run.py --no-user-override validate-config
python3 tests/nsfc-justification-writer/test_revision_safety.py --task-root <task_root>
```

将 `<task_root>` 换成仓库 `.bensz-api/` 下已创建的任务目录。第二条命令只用于源码仓库。写作质量另按[分节写法](references/section_writing.md)、[质量控制](references/quality_control.md)和[回归样例](references/regression_examples.md)复核。

执行规范见 [SKILL.md](SKILL.md)，版本以 [config.yaml](config.yaml) 的 `skill_info.version` 为准。
