# Drift Cascade Protocols

Use these protocols after artifact changes that can invalidate downstream
artifacts.

## Requirements To Blueprints

After authoring, reconciling, pushing, or pulling requirements:

1. Identify affected blueprints by 8090 feature links or local feature-name
   matches across `docs/pdlc/*/requirements/` and `docs/pdlc/*/blueprints/`.
2. Read each affected blueprint.
3. Compare requirement changes against blueprint design.
4. Identify missing blueprint coverage, contradictions, orphaned sections, API
   contract impacts, and data model impacts.
5. Write `.agents/work/YYYYMMDD_HHMM-downstream-blueprint-<slug>.md` with
   affected blueprints, impact summary, proposed updates, and informational
   work-order notes.
6. Present per-blueprint updates for approval.
7. On approval, update local blueprints and push through `ArtifactWriter` only
   if 8090 sync is active and approved.

Skip cosmetic-only requirement changes. If no corresponding blueprint exists,
note the gap but do not create a blueprint from this protocol.

## Blueprints To Work Orders

After authoring, reconciling, pushing, or pulling blueprints:

1. Identify affected work-order plans by blueprint name across
   `docs/pdlc/*/planner/*-workorders.md` and, if active, 8090 work-order
   blueprint associations.
2. Read each affected plan.
3. Compare blueprint changes against work-order scope and acceptance detail.
4. Identify new components with no work order, changed responsibilities,
   removed components with orphaned WOs, contract changes, and model changes.
5. Write `.agents/work/YYYYMMDD_HHMM-downstream-planner-<slug>.md` with
   affected plans, impact summary, proposed scope changes, new WOs, deprecated
   WOs, and informational requirement notes.
6. Present per-plan updates for approval.
7. On approval, update local work-order plans and remote work orders only when
   8090 sync is active and approved.

Skip cosmetic-only blueprint changes. If no work-order plan exists, note the
gap but do not create work orders from this protocol.
