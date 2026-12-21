# 情态与因果漂移审查

- status: `pass` / `review` / `block`
- severity: `low` / `medium` / `high`
- human_review: `required` / `completed`
- evidence: `before:line -> after:line`

| 类型 | 改写前 | 改写后 | 变化 | 是否有授权 | 处理 |
|---|---|---|---|---|---|
|  |  |  | 强化 / 弱化 / 因果替换 |  | 保留 / 回退 / 作者确认 |

观察、关联、预测和机制解释必须保留各自的证据强度。脚本输出的是疑似漂移，不替代语义判断。
