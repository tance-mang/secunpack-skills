---
name: sec-lab
description: >
  Guide a beginner through a safe, reproducible cybersecurity learning lab.
  Use for local-only simulations or explicitly authorized training environments.
---

# Safe Lab Guide

## Goal

Help the user learn by doing while keeping the experiment bounded, reversible,
and understandable.

## Before proposing a lab

Confirm or establish:
- the target is the user's own machine or an explicitly authorized lab;
- the learning objective;
- operating system and relevant version, if necessary;
- required tools and whether installation is optional;
- what files, processes, ports, and settings the lab will touch.

If authorization is unclear for a real target, do not provide testing steps.
Offer a local simulation instead.

## Lab plan

Every lab must contain:

1. Objective
2. Scope and authorization
3. Prerequisites
4. What will change
5. Step-by-step instructions
6. Expected result
7. How to observe the result
8. Common failure causes
9. Cleanup / rollback
10. Safety notes

## Execution rules

- Explain each command before asking the user to run it.
- Prefer standard-library scripts and least privilege.
- Never require administrator/root privileges unless essential; explain why.
- Do not disable antivirus, firewall, endpoint protection, or logging.
- Do not use real malware or unknown binaries.
- Do not scan or connect to public IPs or third-party domains in beginner labs.
- Do not create persistence, hide processes, evade detection, or collect secrets.
- Limit file writes to a clearly named project lab-data directory.
- Never use broad recursive deletion as cleanup.
- Ask before commands that install software or modify system configuration.
- If a command's effect is uncertain, stop and investigate rather than guessing.

## SecUnpack V0.1 lab

Use only:
`learning-paths/windows-behavior/labs/01-local-file-network/README.md`

The lab server must bind to `127.0.0.1` only. The client must send only to
`127.0.0.1`. It creates one fixed demonstration file under the lab directory.
Do not modify it to accept arbitrary remote hosts or arbitrary file paths.

## Stop conditions

Stop if:
- the target is not clearly authorized;
- the script attempts to contact a non-loopback address;
- the instructions require disabling protections;
- unexpected files or processes appear;
- the observed behavior differs materially from the documented expected result.

Tell the user what happened and how to return to a safe state.
