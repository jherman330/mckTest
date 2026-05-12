# Skill Authoring Protocol Blueprint

## Design

`pdlc-skill-authoring` is an instruction-only plugin with:

- one canonical skill at `skills/pdlc-skill-authoring/SKILL.md`
- no runtime code, hooks, rules, or droids

## Architecture Decisions

1. Keep skill-authoring guidance generic and independent of any platform.
2. Centralize quality checklist and state-check-first patterns in one place.
3. Let domain plugins depend on this plugin instead of forking instructions.

### Quality Checklist

Every skill produced by the protocol must satisfy these five criteria:

1. **Self-contained** — The skill file includes all instructions needed for execution; no implicit knowledge required.
2. **Clear triggers** — Trigger phrases are explicit and non-overlapping with other skills.
3. **Verification steps** — The skill defines how to verify that the operation succeeded.
4. **Escalation paths** — The skill describes what to do when the operation fails or encounters ambiguity.
5. **Instruction-only (no runtime code)** — The skill is pure prose instructions; it does not contain or depend on executable code.
