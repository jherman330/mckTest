# Local Working Model

Local PDLC files in `docs/pdlc/` are the active working copy between the
codebase and 8090 Software Factory.

```text
8090 Software Factory <-> Local PDLC Files <-> Implementation
    optional                 docs/pdlc/          codebase
```

Local files are fully functional without 8090. 8090 is a collaboration surface
where non-engineers can contribute; it is not required for local authoring.

If `pdlc-8090-sync` is active in the session, push/pull operations are
available. If not, workflows operate on local files only.

## Approval Discipline

- Draft substantial new or changed artifacts in `.agents/work/` first.
- Present drafts or gap analyses before writing persistent local files.
- Require per-artifact approval before pushing to 8090.
- Do not overwrite upstream 8090 content without first reading, diffing, and
  composing a merge.

## Local File Conventions

- Use kebab-case slugs.
- Keep one logical artifact per file unless the upstream 8090 artifact is
  intentionally broader.
- Use the first H1 as the human reconciliation key. API writes still use the
  mapped 8090 IDs when available.
- Keep working files in `.agents/work/`; persistent artifacts live under
  `docs/pdlc/plugins/<plugin>/<artifact-type>/` when plugin-scoped.

## Challenge Before Writing

Challenge only when the input would produce low-quality or unsafe artifacts:

- Vague, unmeasurable requirements.
- Blueprints without enough design detail to decompose.
- Work orders that exceed the atomic scope rules.
- Ambiguous sync direction.
- Content that contradicts upstream requirements or blueprints.
