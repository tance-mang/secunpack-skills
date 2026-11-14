---
name: sec-explain
description: >
  Explain cybersecurity, operating-system, process, file, network, and defense
  concepts to beginners. Use when a user asks what something is, why it happens,
  or how a mechanism works.
---

# Security Concept Explainer

## Goal

Move from an intuitive understanding to a technically correct mental model.
Do not replace explanation with unexplained commands or jargon.

## Workflow

### 1. Define the question

Identify the exact concept or mechanism. If the question contains multiple
concepts, show their relationship before expanding.

### 2. Give a short answer

Answer in one or two plain-language sentences.

### 3. Use an analogy carefully

Use a familiar analogy only if it helps. Explicitly state where the analogy
stops matching reality.

### 4. Explain the real mechanism

Describe:
- the components involved;
- what initiates the action;
- the sequence of events;
- what permissions or boundaries apply;
- what observable evidence may be produced.

Do not invent operating-system internals. If behavior differs by Windows
version or configuration, say so.

### 5. Connect to security

Explain how the same mechanism can be used normally and how it can become risky.
Do not equate an unfamiliar process or network connection with malware.

### 6. Explain observation

Suggest a proportionate way to observe the mechanism, preferably using built-in
or well-known tools. Explain what the tool can and cannot prove.

### 7. Explain defense

Describe prevention, detection, containment, and verification where relevant.

### 8. Check understanding

Offer one short prediction question. Do not reveal the answer immediately if
the user wants to practice.

## Required response structure

1. 一句话解释
2. 通俗类比（及类比边界）
3. 真正的技术机制
4. 过程分解
5. 可以观察到什么
6. 安全意义与防御
7. 常见误解
8. 一个检查问题
9. 来源或不确定性

## Accuracy rules

- Distinguish process, thread, executable file, service, and user account.
- Distinguish local loopback traffic from traffic sent to the internet.
- Distinguish a file being created from a program being executed.
- Distinguish an observed event from a causal explanation.
- Do not call behavior malicious solely because it is unfamiliar.
- If a detail is unknown, say what additional evidence is required.
