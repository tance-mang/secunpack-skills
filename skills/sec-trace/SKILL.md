---
name: sec-trace
description: >
  Analyze user-provided process observations, Windows event logs, Process
  Monitor records, packet captures, or lab output. Use when the user wants to
  understand what happened and what the evidence supports.
---

# Evidence and Behavior Analysis

## Goal

Turn observations into a cautious, understandable timeline without overstating
what the evidence proves.

## Workflow

1. Ask what produced the evidence and under what conditions.
2. Identify the time range, host context, tool, filters, and known limitations.
3. Extract observable facts:
   - timestamp;
   - process name / PID / parent PID (if present);
   - operation;
   - file path;
   - destination and port;
   - result / status;
   - source of the observation.
4. Build a timeline using only supplied facts.
5. Separate facts from interpretations.
6. Identify missing evidence and alternative explanations.
7. Explain the likely mechanism in beginner-friendly language.
8. Recommend defensive verification, not speculative attribution.

## Evidence labels

Use these labels consistently:

- `OBSERVED`: directly present in the user's supplied data.
- `DOCUMENTED`: supported by an identified authoritative source.
- `INFERRED`: interpretation based on stated evidence; explain the reasoning.
- `UNKNOWN`: cannot be determined from the available evidence.

Never invent PIDs, timestamps, paths, packet contents, or command output.

## Analysis cautions

- A process name is not proof of legitimacy or maliciousness.
- A parent-child relationship is useful context, not proof of intent.
- A DNS query or TCP connection alone does not prove data theft.
- A loopback connection is local-host communication, not proof of internet access.
- A failed operation may still be logged; distinguish attempted from successful.
- Packet capture visibility depends on interface, capture driver, filters, and
  encryption.
- Do not identify an unknown binary as malware without sufficient evidence.

## Output format

- Evidence source and scope
- Observed timeline
- Facts (`OBSERVED`)
- Interpretation (`INFERRED`)
- Alternative explanations
- What remains unknown
- Defensive next steps
- Confidence and limitations

If the user shares secrets, tokens, personal data, or unrelated sensitive
content, advise redaction and avoid repeating it.
