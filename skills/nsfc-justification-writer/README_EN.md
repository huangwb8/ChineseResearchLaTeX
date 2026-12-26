# nsfc-justification-writer

Draft, restructure, review, or polish the rationale section of an NSFC or other research grant proposal in any field. Start from the scientific question, explain what prior work establishes, identify its limits, and show what the proposed work could clarify. Research objectives, technical plans, and other sections are outside this skill’s scope.

## Quick start

Give your skill-enabled assistant a project directory and a task. For a read-only review, try the following request.

```text
Use nsfc-justification-writer to review the rationale in /path/to/project. Give advice only and leave the files unchanged.
The project studies error bounds for irregular sampling. Check whether we distinguish the assumptions of the existing theorem from the proposed claim.
```

For a revision, specify what the assistant can edit.

```text
Use nsfc-justification-writer to restructure the rationale in /path/to/project and write the revised text back.
The project studies spatial variation in peak spring runoff. Preserve the observation scope, citations, and LaTeX structure.
Explain the changes, evidence gaps, and decisions for me. Include the diff, backup, and rollback command.
```

Provide the project root and the rationale text or materials that identify it. The assistant consults the target `.tex`, research plan, prior work, and `.bib` as needed. Include any funding requirements for headings, hypotheses, or length.

## Match the evidence to the question

| Research focus | How the rationale develops |
| --- | --- |
| Theoretical claim | Identify the prior result, its conditions, and the proposed claim. Explain what a proof or counterexample would establish. |
| Exploratory research | Use the coverage and disagreements in the observations to define the patterns or limits to explore. Leave the answer open when appropriate. |
| Explanation | Motivate the hypothesis and identify findings that would distinguish competing explanations or weaken the hypothesis. |
| Methods and engineering | Compare errors, performance, operating conditions, and trade-offs under comparable constraints. Explain the scientific contribution. |

Combine these approaches as needed. There is no discipline switch. The `style.mode` setting only affects emphasis. Basic research needs no promise of an application, and exploratory research can leave the result open.

Use the [medical writing guide](references/medicine.md) only when the user requests a medical perspective or the proposal makes medical claims. A pulmonary fibrosis example shows how to synthesize studies and use preliminary findings to motivate a hypothesis. Examples from stroke rehabilitation and population surveys show how to frame clinical and population research questions. A methods study that uses medical data solely to illustrate a method’s properties follows the general guidance.

## Revision scope and deliverables

- Draft from the supplied evidence, explain major structural changes, and preserve sound organization and the author’s voice when polishing. Review requests produce prioritized findings and recommendations without creating or editing the text.
- The significance section usually takes two paragraphs to explain what remains unknown and why it matters. Develop the specific questions and the project's approach after reviewing the evidence. If the funding guidelines ask for an aim in the opening section, state it briefly there.
- Recognize prior contributions and distinguish unresolved questions from untested cases and impossibility under stated conditions. Let the argument determine length and paragraph count. Word counts are informational.
- Preserve formulas, values, labels, citations, and consequential conditions. Changes to assumptions, scope, causality, or core hypotheses require evidence and authorization. Keep unresolved passages intact while editing the rest. Report citation key availability, metadata verification, and support for the specific claim separately.
- The response covers structure, academic expression, scientific ambiguity and evidence gaps, and author decisions. Writing tasks include a full proposed text. A successful write also includes the diff, backup, and rollback details.

## Safe writes and rollback

Use Python 3.11+ and PyYAML from the repository root. The commands assume a complete proposed text. Replace `/path/to/task_root` with the absolute path to the current task directory under the project’s `.bensz-api/` and substitute the other paths. Use the same directory for history and rollback. The example uses a Bash-compatible shell.

```bash
export NSFC_JUSTIFICATION_WRITER_RUNS_DIR="/path/to/task_root/nsfc-justification-writer"
python3 skills/nsfc-justification-writer/scripts/run.py preview --project-root /path/to/project --proposal-file /path/to/proposal.tex --dry-run
```

**Without `--dry-run`, `preview` backs up and writes the target by default after checks pass.** Skip the default write for review requests. The default allowlist contains `extraTex/1.1.立项依据.tex`. Missing citation keys, unauthorized structural changes, or out-of-scope targets block the default write. Keep the proposal and check citations, structure, and paths before retrying. The script cannot assess the argument or support for a claim.

```bash
python3 skills/nsfc-justification-writer/scripts/run.py list-runs
python3 skills/nsfc-justification-writer/scripts/run.py diff --project-root /path/to/project --run-id <run_id>
python3 skills/nsfc-justification-writer/scripts/run.py rollback --project-root /path/to/project --run-id <run_id> --yes
```

Replace `<run_id>` with the actual run identifier. Review the diff and run the last command only to restore a backup. See the [script guide](scripts/README.md) for other commands.

## Maintenance and validation

```bash
python3 skills/nsfc-justification-writer/scripts/run.py --no-user-override validate-config
python3 tests/nsfc-justification-writer/test_revision_safety.py --task-root <task_root>
```

Replace `<task_root>` with an existing task directory under the repository’s `.bensz-api/`. The second command requires the source repository. Assess the writing separately with the [section guide](references/section_writing.md), [quality checks](references/quality_control.md), and [regression examples](references/regression_examples.md).

See [SKILL.md](SKILL.md) for the operating instructions and `skill_info.version` in [config.yaml](config.yaml) for the version.
