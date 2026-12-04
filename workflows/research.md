# SecUnpack 模块化研究工作流

SecUnpack 是 Skills 工坊，不是自主 Agent。保留已有 SQLite 和可选只读页面，不引入 Runtime、调度器或 AegisForge 功能。

模式 A：task → import → export → verify → policy → check → report。
模式 B：选择 sqli/xss → verify → 按需解释 → retest。
模式 C：独立调用任意 Skill，无需完成学习路径。

命令行入口 `python -m research --help`。`export ID` 输出脱敏 JSON；字段及五种验证状态见 research/validation.py 中 validate。原始导入字段仍保存在本机数据库，验证输出来自纯虚构的内置处理器。证据 ID 为 E + Finding ID。精确重复去重，不做语义相似合并。

验证器不接受任意 URL，只隔离执行已授权的内置处理器。固定目标为 http://127.0.0.1:8787/sqli 或 /xss。没有真实 HTTP 传输，输出明确为处理器响应正文，不伪造抓包。复测比较同一页面的安全对照，不修改实验源代码。正常功能也执行一次。

政策字段沿用 examples/research/policy.json，可增加 excluded_types（精确漏洞类型数组）、special_restrictions（需人工核对的限制）。source_date 为用户最后核对日期，软件不联网核验；自由文本仍只保留为规则不足。五类结果映射：可考虑提交=可进入人工提交复核；需要复核=需要补充证据/人工核对；范围外=明确范围外；不符合已知规则；规则不足=无法判断。

候选路线：V0.4 扩充授权验证与诊断；V0.5 断点恢复及质量检查；V0.6 本地 Flag/修复回归；V0.7 根据需求再决定可视化。所有路线均未实现。

复测前必须有同案例 validated 原始记录。每次验证附独立 evidence_id 和教学源文件 SHA256；JSON 导出由 validate 检查字段、嵌套证据、枚举与时间。minimum 高于 info 且技术严重度未知时只能进入人工复核。人工 review confirmed 仅作为人工意见，统一验证状态为 inconclusive，不替代确定性验证。
