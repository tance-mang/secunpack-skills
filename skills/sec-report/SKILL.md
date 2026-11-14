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
