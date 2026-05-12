# PDLC Authoring — Feature Blueprint

## Feature Summary

PDLC Authoring provides the structured document authoring pipeline that transforms product ideas into implementable work through three sequential stages: requirements, blueprints, and work orders. Delivered through the `8090-pdlc-artifacts` plugin, this feature group serves product managers, architects, and engineers who need to create, validate, and synchronize PDLC artifacts both locally and with 8090 Software Factory. It addresses requirements REQ-RAUTH-001 through REQ-RAUTH-009, REQ-BPAUTH-001 through REQ-BPAUTH-017, and REQ-WDEC-001 through REQ-WDEC-013.

## Component Blueprint Composition

- **@Requirements Authoring** — Skill-driven creation and validation of Feature Requirements Documents (FRDs) and Product Overview documents, with continuous quality enforcement (4 challenge triggers), convention-based requirement ID management, downstream blueprint cascade protocol, and bidirectional push/pull synchronization with 8090's Refinery module.
- **@Blueprint Authoring** — Skill-driven creation of technical blueprints across 4 types (Feature, Component, Container, System Diagram) with a composition-first taxonomy, structured mention syntax (`#Component`, `` `Element` ``, `@SystemEntity`), template-based section enforcement, and bidirectional synchronization with 8090's Foundry module.
- **@Work Order Decomposition** — Skill-driven transformation of blueprints into atomic, independently executable work orders with single-responsibility enforcement, size constraints (≤7 files, <45 min), dependency DAG phasing, coverage ID traceability, and bidirectional synchronization with 8090's Planner module.

## Feature-Specific Components

**Upstream flow: requirements → blueprints → work orders.** The three children form a strict pipeline. Requirements Authoring outputs FRDs consumed by Blueprint Authoring. Blueprint Authoring outputs technical designs consumed by Work Order Decomposition. Each child reads upstream artifacts before writing and validates consistency with its inputs. The downstream cascade protocol in Requirements Authoring detects when requirement changes impact existing blueprints, closing the feedback loop.

**Skill-as-instruction-set architecture.** All three children are implemented entirely as markdown skill files with no executable code. The agent's LLM is the runtime. Each skill defines workflows, templates, validation checklists, and anti-patterns as structured instructions. This means all three share the same deployment model (zero infrastructure), the same quality trade-off (output depends on LLM instruction-following), and the same mitigation (authoring checklists as final verification gates).

**Shared template system.** Each child maintains templates in `references/templates/` that define required sections and writing rules. Templates are separate files referenced by path, enabling independent updates and reuse across the skill and 8090 agent role configuration files.

**Shared mention syntax.** Blueprint Authoring defines the `#Component`, `` `Element` ``, and `@SystemEntity` mention syntax that all three children use for cross-document referencing. Work Order Decomposition uses coverage IDs (`COV_{PREFIX}_{NNN}`) that trace back to requirement IDs (`REQ-{PREFIX}-{NNN}`) defined by Requirements Authoring.

**Draft-before-commit and read-before-write.** All three children enforce the same two guardrails inherited from the plugin's `AGENTS.md`: drafts go to `.agents/work/` before any permanent location, and remote state is always read before writing. Push/pull workflows across all three use additive inference-based merge with per-artifact user approval.

**Local-first with optional 8090 synchronization.** Each child operates fully on local files. Push/pull workflows are gated on `pdlc-8090-sync` session activation and degrade gracefully when the platform is unavailable. All three delegate API operations to the shared `pdlc-8090-sync` skill rather than instantiating clients directly.

## System Contracts

### Key Contracts

- **Pipeline ordering invariant.** Requirements ground blueprints; blueprints ground work orders. Each child reads its upstream artifact before authoring, ensuring traceability through the pipeline.
- **Additive merge semantics.** All push/pull synchronization across the three children defaults to additive merging. Contradictions are surfaced to the user — never auto-resolved.
- **Local-first authority.** Local files in `docs/pdlc/` are always the authoritative working copy. 8090 is a collaboration surface, not a requirement.

### Integration Contracts

- **With Engineering Standards.** Requirements Authoring's downstream cascade checks blueprint consistency. Work orders produced here are validated against Engineering Standards' testing pyramid and project standards during implementation.
- **With 8090-extension-ui plugin.** All three children depend on the `pdlc-8090-sync` skill for API client initialization, credential resolution, and platform communication. API surface spans `list_requirements_tree()`, `list_blueprints()`, `list_work_orders_grouped()`, and corresponding read/write methods.

## Architecture Decision Records

### ADR-001: Three Separate Skills Over Unified Authoring Skill

**Context:** The three PDLC authoring stages could be implemented as a single comprehensive skill or as three specialized skills, one per pipeline stage.

**Decision:** Implement as three separate skills (`pdlc-8090-requirements`, `pdlc-8090-blueprints`, `pdlc-8090-work-orders`), each with its own trigger phrases, workflows, and reference materials.

**Consequences:** Each skill loads only the context relevant to the current authoring stage, conserving context window. The pipeline orchestrator (`8090-pdlc/SKILL.md`) delegates to each skill by name when the user works through the full lifecycle. Trade-off: cross-stage concerns like the downstream cascade require one skill to reach into another's domain, which is explicitly scoped to impact-driven updates rather than new authoring.
