# Skill Authoring Protocol

## Problem

Generic skill-authoring guidance was bundled inside a domain plugin, making it
hard to reuse without installing unrelated functionality.

## Requirement

Provide a dedicated plugin for SKILL authoring that is domain-neutral and
reusable across all plugin types.

## Acceptance Criteria

1. `pdlc-skill-authoring` plugin ships canonical `SKILL.md` authoring guidance.
2. Domain plugins can reference this plugin instead of embedding duplicate
   skill-authoring instructions.
3. The protocol includes trigger clarity, verification, and escalation checks.
4. The protocol shall include a State Check First design principle that instructs skill authors to verify whether the operation is already satisfied before executing the full protocol.
