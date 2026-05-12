---
name: pdlc-skill-authoring
description: |
  Guide the authoring of a new agent skill definition. Use when creating a new
  SKILL.md file for a plugin or project.
---

# Skill Authoring

Guide the authoring of a new agent skill definition. Use when creating a new
SKILL.md file for a plugin or project.

## Purpose

Produce a new `SKILL.md` that is trigger-clear, terse, and aligned with repo
conventions. A good skill is a self-contained dispatcher: it keeps triggers,
invariants, stop conditions, output contract, and exact reference-load
instructions inline, while moving long examples, rubrics, templates, and
phrasebooks into conditionally loaded references.

## When to Use

- Creating a new skill from scratch
- Extending a plugin with a new capability that should be packaged as a skill
- Converting a repeatable process into a reusable skill

**Skip this skill for:** editing an existing skill in place, writing Cursor
rules or AGENTS.md content, or authoring droid definitions instead of skills.

## Inputs Required

- **Skill name** - directory name and `name` in frontmatter (kebab-case)
- **Purpose** - problem the skill solves
- **When to use** - trigger phrases and situations for auto-invocation
- **Inputs** - what the agent must have before running the process
- **Target path** - directory where `SKILL.md` will live (e.g.
  `plugins/<plugin>/skills/<skill-name>/`)

## Process

1. **Gather context** - Confirm skill name, purpose, when to use, required
   inputs, and target directory. If any are missing, ask the user before
   drafting.

2. **Determine frontmatter** - Set `name` and `description`. The description
   is used for auto-invocation: one clear sentence plus optional trigger
   phrases. Add optional flags only when the harness supports them (e.g.
   `user-invocable`, `disable-model-invocation`).

3. **Write SKILL.md** - Include all required sections: Purpose, When to Use,
   Inputs Required, Process (numbered steps), Verification, Output Format,
   Constraints, Escalation. Align section headings and depth with other skills
   in the repo.

4. **Apply State Check First** - In the Process section, instruct the agent to
   determine whether the operation is already satisfied before executing the
   full protocol. If the end state already holds, report and stop.

5. **Review against the checklist** - Walk through the quality checklist
   below and fix gaps before treating the skill as complete.

6. **Check prompt budget** - Keep ordinary skills under ~1.5k estimated
   tokens and complex orchestration skills under ~2.5k unless the content must
   be active on every invocation. Move examples, full rubrics, schemas, and
   tutorials to references with explicit load conditions.

## Verification

Before finishing:

1. Confirm every item in the quality checklist passes for the drafted skill.
2. Re-read the frontmatter description as if you were selecting skills
   automatically; triggers should be obvious from that text alone.
3. Ensure Process steps include an explicit State Check First instruction.

## Reference Format (template)

Load `../_references/pdlc-skill-authoring/skill-template.md` only when
drafting a new file or checking section order. Do not keep the full
template in active context when only reviewing trigger metadata or policy.

## Design Principle: State Check First

Before loading a skill's full protocol, check whether the operation is a
no-op. If the desired end-state already exists, report it and stop. This
avoids loading hundreds of lines of protocol for operations that require
no action.

Examples:

- **Install flow:** Check if the plugin is already installed before
  reading the full install protocol.
- **Settings push:** Check if settings already match the recommended
  templates before constructing diffs.
- **Scaffold flow:** Check if the target directory already has harness
  config before running the full detection and selection process.

## Quality Checklist

- **Self-contained dispatcher** - The skill has enough inline information to
  route and enforce behavior, and names exact references to load for
  situational detail.
- **Prompt-budget aware** - Long examples, rubrics, templates, schemas, and
  tutorials are not embedded in the primary skill unless always needed.
- **Clear triggers** - When to Use and the frontmatter description state
  when the skill applies and when to skip it.
- **Verification** - Commands or checks use the target project's real tools
  (package manager, test runner, linter), not generic placeholders left
  unfilled.
- **Escalation** - Conditions for stopping and asking a human are explicit.
- **Instruction-only** - No requirement to run bundled scripts or install
  packages solely for the skill; the skill is markdown instructions.

## Constraints

- Skills are instruction-only markdown. Do not embed executable code as a
  required dependency of following the skill.
- Do not declare external tools or services as mandatory unless the user or
  project already standardizes on them; prefer describing what to verify, not
  prescribing unrelated stacks.

## Output Format

Deliver a complete `SKILL.md` file at the agreed target path, ready to commit,
with frontmatter valid for the target harness and all sections filled for the
specific skill (no lingering template placeholders).

## Escalation

Stop and ask the user when: the skill's scope conflicts with an existing skill
in the same plugin, the target directory or naming convention is ambiguous, or
requirements are incomplete after one round of clarifying questions.
