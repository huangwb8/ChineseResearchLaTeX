# Limitations 审查

- status: `pass` / `review` / `block`
- severity: `low` / `medium` / `high`
- human_review: `required` / `completed`
- evidence: `path:line` 或数据范围

| 有效范围 | 具体边界 | 可通过后续研究修复吗 | 可能被误读为基础性失效吗 | 是否与主体 Discussion 重复 | 后续路径 |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

先交代已经被支持的范围，再写边界和可执行的后续路径。不能用泛化免责替代局限分析。
