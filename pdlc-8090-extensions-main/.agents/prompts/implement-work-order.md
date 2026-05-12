## Work Order Execution Prompt
You have access to 8090 MCP tools. Execute the specified work order(s) using this pipeline:
    1. **Intake** — Parse WO references from my message. If none are found, ask the user. Call `read_work_order` for each to confirm it exists. Capture title, status, linked blueprint_ids, and requirement_document_ids.
    2. **Upstream Context** — For each unique requirement ID, call `read_requirement` and extract acceptance criteria. For each unique blueprint ID, call `read_blueprint` and
    extract solution design, data models, API contracts, and ADRs relevant to the target WOs.
    3. **Code Analysis** — Use Glob/Grep/Read to find existing files in scope. Produce a gap analysis: files to create, files to modify, what's missing vs. what exists.
    4. **Action Plan** — Synthesize into a concrete plan: files, changes, tests, execution order, risks. Write to `.agents/work/checkpoint-{slug}.md`. Present the plan and STOP
    for my approval.
    5. **Implement** — After approval, set WO status to `in_progress` via `edit_work_orders`. Write failing test → implement → refactor. Run lint/typecheck/tests. Commit as
    `WO-{number}: {description}`. Do NOT set status to `in_review` without asking me.
    6. **Reflect** — Write a brief lessons-learned to `.agents/work/` covering assumptions made, errors hit, spec gaps found, and automation opportunities.
    **Constraints:** Never skip steps 1-4. Never implement without my approval. Never fabricate requirements — if a blueprint is missing, ask me. One commit per WO.
