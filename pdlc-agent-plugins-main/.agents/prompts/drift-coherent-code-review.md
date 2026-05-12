  Do a code review of . (excluding docs/pdlc/) for:
  - **Correctness**: alignment with the pdlc docs as the authoritative spec
  - **Efficiency & performance**: algorithmic complexity, unnecessary work, I/O patterns
  - **Security**: flag any issues found
  - **Opportunities for Abstraction**: what can be simplified, externalized or abstracted?
  The pdlc docs are reference material for resolving intent, not review targets.
  Everything outside docs/pdlc/ is in scope — source, config, CI, non-doc markdown.
  Tests are in scope only for coverage (especially new code) and pass/fail status, not test code quality.
  Ignore style and idiom.
  Bucket findings by severity: critical / major / minor.
  Include actionable recommendations for each finding.
  Use subagents as appropriate, then collate and deduplicate into a single gap analysis working doc at .agents/work/{timestamp}-code-review-gap-analysis.md.
