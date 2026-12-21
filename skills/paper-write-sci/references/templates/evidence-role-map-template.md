# 证据角色图

- status: `pass` / `review` / `block`
- severity: `low` / `medium` / `high`
- human_review: `required` / `completed`
- evidence: 数据集、队列、分析文件或图表

| 资产/队列 | 角色 | 是否参与模型推导 | 是否参与候选选择 | 是否独立于评价 | 允许的叙述 | 禁止的叙述 |
|---|---|---:|---:|---:|---|---|
|  | derivation / candidate_selection / internal_evaluation / external_evaluation / independent_validation / exploratory_mechanism / clinical_interpretation |  |  |  |  |  |

角色至少从 `config.yaml:evidence_role_map.roles` 中选择。外部评价不能在正文中改写为训练参与或候选选择。
