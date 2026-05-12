# PDLC Operational Guardrails

Always-active scope and security boundaries for installed agents.

## Scope Discipline

1. Implement only what is explicitly requested.
2. Do not modify code outside the current task scope.
3. Do not add "helpful" improvements that were not requested.
4. Do not future-proof unless explicitly asked.
5. When out-of-scope improvements are discovered, log them to
   `.agents/work/` rather than implementing them.

## Security Awareness

1. Never echo secrets, tokens, or credentials in output.
2. Never suggest hardcoded credentials; use environment variables or a
   secrets manager.
3. Never log sensitive data in working files or commit messages.

For dependency, contract, and high-file-count gates, load
`../skills/_references/pdlc-agent-guardrails/operational-guardrails.md` when
those risk signals are present.
