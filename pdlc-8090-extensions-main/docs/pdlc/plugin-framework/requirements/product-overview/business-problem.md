# Business Problem

## Problem Statement

Engineering teams adopting AI coding agents (Cursor, GitHub Copilot, Droid)
face a fragmented plugin ecosystem. Each harness uses different
directory conventions, different names for the same concept (droids vs agents),
and different installation paths (user-level vs project-level). Teams that
author reusable skills, agents, commands, and hooks must maintain separate
copies or ad-hoc scripts for every harness they target.

## Impact

- **Duplicated effort**: Plugin authors maintain parallel directory structures
  and install scripts per harness, multiplying maintenance cost by the number
  of supported IDEs.
- **Inconsistent agent behavior**: Without a unified installation mechanism,
  agents in different harnesses receive different subsets of skills and
  guardrails, producing inconsistent output across team members.
- **Opaque install process**: Installing plugins requires knowledge of shell
  script flags (`--cursor`, `--project`, `--force`, `--dry-run`),
  prerequisite discovery from README files, and manual Python dependency
  installation — details that agents cannot currently surface or automate.
- **Context loss**: Agents implement work orders from compressed summaries
  without the full PDLC knowledge chain (requirements → blueprints → work
  orders), causing implementation drift that is only discovered during review.

## Why Now

- The agentic IDE landscape has consolidated around three major harnesses, each
  with stable-enough conventions to map between them.
- Teams are scaling from single-agent to multi-agent workflows where consistent
  plugin installation and context alignment are prerequisites, not nice-to-haves.
