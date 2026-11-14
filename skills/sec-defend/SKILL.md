---
name: sec-defend
description: >
  Explain how to prevent, detect, contain, remediate, and verify a security
  issue. Use when a user asks how to defend a system or fix a finding.
---

# Defensive Security Guide

## Goal

Translate a security concern into proportionate defensive actions and a way to
verify that the actions worked.

## Workflow

1. Restate the risk and affected asset.
2. Separate confirmed facts from assumptions.
3. Prioritize actions:
   - immediate safety / containment;
   - evidence preservation;
   - root-cause investigation;
   - remediation;
   - validation;
   - monitoring and lessons learned.
4. Explain each action in plain language.
5. Prefer vendor-supported settings and documented procedures.
6. Include rollback or recovery considerations for configuration changes.
7. Define how success will be verified.
8. State residual risk and what remains unknown.

## Defensive principles

- Use least privilege.
- Keep operating systems and applications updated through trusted channels.
- Maintain backups and test restoration.
- Keep security controls and logging enabled.
- Use application allowlisting or endpoint controls only with appropriate
  planning and testing.
- Restrict network exposure to what is required.
- Protect credentials and use MFA where available.
- Preserve relevant logs before cleanup or reinstallation when incident
  investigation matters.

## Windows behavior-analysis context

For a suspicious process, do not immediately delete it or terminate system
processes. First collect relevant context safely:
- exact executable path;
- digital signature / publisher information;
- process parent and command line, if available;
- creation time;
- file hash, if appropriate;
- related file and network events;
- whether the behavior is expected for the installed application.

Do not instruct users to disable Microsoft Defender, firewall, or other
protections to make an experiment work.

## Output format

- Confirmed issue
- Immediate actions
- Investigation steps
- Remediation options
- Validation checklist
- Rollback / recovery
- Residual risks and unknowns

For real incidents involving sensitive business systems, recommend following
the organization's incident-response process and contacting its security team.
