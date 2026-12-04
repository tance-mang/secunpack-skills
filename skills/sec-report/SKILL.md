---
name: sec-report
description: >
  Create a clear, reproducible report for a safe cybersecurity learning lab or
  defensive analysis. Use when the user wants to record steps, evidence,
  findings, limitations, and lessons learned.
---

# Learning Lab Report

## Goal

Create a report that another learner can understand and reproduce without
mistaking simulated examples for real incident evidence.

## Required sections

1. Title and date
2. Objective
3. Scope and authorization
4. Environment and tool versions
5. Procedure
6. Observations and evidence
7. Timeline
8. Explanation of the mechanism
9. Defensive implications
10. Result and validation
11. Limitations / unknowns
12. Cleanup
13. References

## Evidence handling

- Label evidence as `OBSERVED`, `DOCUMENTED`, `INFERRED`, or `UNKNOWN`.
- Preserve original timestamps and relevant context.
- Redact tokens, passwords, personal information, internal hostnames, and
  unrelated data.
- Do not fabricate screenshots, packet captures, hashes, or tool output.
- Clearly mark sample output as `ILLUSTRATIVE EXAMPLE`.
- State if a result was not independently verified.

## Writing style

- Prefer concise, specific sentences.
- Explain technical terms on first use.
- Avoid dramatic claims such as “完全攻陷” unless evidence supports them.
- Separate the observed event from its possible explanation.
- Include reproducible steps and exact scope.

## Final review

Before returning the report, check:
- Can another learner reproduce the safe lab?
- Are all claims supported?
- Are limitations visible?
- Is the cleanup narrow and safe?
- Has sensitive information been removed?

## 专业漏洞报告（V0.3 离线扩展）

保留以上教学报告流程。研究记录使用 `python -m research report FINDING_ID POLICY_ID`。
报告必须标为草稿，包含摘要、资产、授权范围、复现条件、HTTP 证据及来源时间、
技术影响、修复建议、验证状态和未知信息。来源命中默认 suspected，不可自动声称已证实。
人工确认需记录审核人及具体证据依据；CWE/CVSS 无充分依据时留空。
政策预检查不代表平台收录或奖励承诺。不自动提交，不调用扫描器或外部 AI。

确定性本机验证后，报告附带 validations 输入/输出、来源和时间。validated 仅代表内置案例条件成立；不要扩展为真实资产影响。技术严重度 Unknown 与 scanner_severity 分开。复测 false_positive 保留原始验证历史。
