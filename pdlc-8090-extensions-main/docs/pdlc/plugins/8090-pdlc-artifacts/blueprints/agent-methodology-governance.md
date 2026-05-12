# Agent Methodology & Governance — Feature Blueprint

## Feature Summary

Agent Methodology & Governance in **8090-pdlc-artifacts** defines authoring
standards for 8090 PDLC documents: conventions, reusable templates, and
traceability expectations.

## Component Blueprint Composition

- **@Document Methodology & Conventions** — Establishes the four-tier specification architecture (master spec → syntax guide → templates → examples), the three-type mention syntax (`#Component`, `` `Element` ``, `@SystemEntity`), modal verb standards (shall/should/may), and a checklist-based enforcement model for all PDLC artifacts.
- **@Document Templates & Examples** — Provides seven structural templates covering all PDLC artifact types and four worked examples in a shared e-commerce domain demonstrating cross-artifact traceability from requirements through blueprints to work orders.

## Feature-Specific Components

The following paragraphs describe the authoring governance this plugin owns.

**Three-tier escalation model.** The Question → Warn → Refuse escalation pattern from Action & Intent Governance is the shared behavioral backbone. Artifact & Output Quality uses the same severity tiers (Block maps to Refuse, Warn maps to Warn, Note maps to informational). The Focus Model's failure mode catalog provides named failure patterns that map to escalation triggers (e.g., "Premature Action" triggers a Question-tier push-back). Escalation order is strict across all modules: Question is always evaluated first, Refuse is reserved for irreversible harm.

**Modal verb standard.** The shall/should/may obligation system from Document Methodology & Conventions applies uniformly across all governance modules. Acceptance criteria, component responsibilities, relationship paragraphs, and behavioral contracts all use this vocabulary. No module defines its own obligation terms.

**Focus Model interaction with intent classification.** The Focus Model's Think-Do separation reinforces Action & Intent Governance's CONSIDERATION/ACTION distinction. When intent is classified as CONSIDERATION, the Focus Model's Analysis Prompt primitive governs behavior (produce documents, never code). When classified as ACTION, the Action Prompt primitive applies. Compound requests are decomposed with CONSIDERATION phase first, matching the Focus Model's divergent-before-convergent staging.

**Reference document loading architecture.** Skills should load methodology
references on demand rather than embedding every template and convention in
the active prompt. This keeps context budgets proportional to the authoring
task.

**Artifact persistence conventions.** Both Artifact & Output Quality and the Focus Model write working artifacts to `.agents/work/` using the same `YYYYMMDD_HHMM-<slug>.md` naming convention defined in `AGENTS.md`. The Focus Model's checkpoint documents and the guardrails' analytical artifacts share a common lifecycle: ephemeral by default, manually promoted to `docs/pdlc/` when worth preserving.

## System Contracts

### Key Contracts

- **Intent classification precedes all work.** No file mutations, command executions, or code generation occur before intent classification completes (Action & Intent Governance).
- **Write-before-present invariant.** Analytical artifacts are persisted to disk before results appear in conversation (Artifact & Output Quality, Focus Model checkpoints).
- **Template section ordering is authoritative.** The section sequence in a template skeleton defines the canonical order for all documents of that artifact type (Document Methodology & Conventions).
- **Coherence gate at every stage boundary.** The Focus Model gate test ("would a fresh session stay aligned with this artifact alone?") must pass before advancing stages.

### Integration Contracts

- **Cross-blueprint mention resolution.** A `#ComponentName` mention in any blueprint resolves to the component block definition in any other blueprint without creating structural dependencies between documents.
- **Traceability chain integrity.** The REQ-ID → AC-ID → COV-ID chain is a mechanical mapping. Breaking the format at any stage severs traceability across the PDLC pipeline.

## Architecture Decision Records

### ADR-001: Behavioral Governance via Reference Documents, Not Runtime Code

**Context:** Governance needs to influence agent behavior across all harnesses (Cursor, Copilot, Droid) without requiring platform-specific runtime infrastructure. Intent classification and quality enforcement are inherently natural-language tasks that LLMs perform via instructions.

**Decision:** All governance modules are implemented as markdown reference documents loaded contextually by skills. There is no runtime state machine, no external service, and no compiled enforcement layer. The skill classifies context and loads matching references for the calling agent to apply.

**Consequences:** Governance reliability depends on LLM instruction-following quality. Structural enforcement is not possible for natural-language classification tasks. The trade-off is accepted because behavioral checklists (signal-word tables, severity rubrics) provide concrete lookup structures that maximize instruction-following fidelity across models.
