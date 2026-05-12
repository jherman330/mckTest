# PDLC Security Sweep

## Objective

Perform a comprehensive security audit of this codebase. Identify
vulnerabilities, misconfigurations, and security anti-patterns. Write
findings to `security-report.md`.

## Context

This project follows PDLC security standards:
- No secrets in code or logs
- Input validation on all external input
- Authentication on all non-public endpoints
- Least-privilege credentials and service accounts
- OWASP Top 10 awareness

## Instructions

1. **Dependency scan**: Check for known vulnerabilities in dependencies.
   Run the package manager's audit command (`npm audit`, `pip-audit`,
   or equivalent). List CVEs found with severity.

2. **Secret scan**: Search all source files for hardcoded secrets, API
   keys, tokens, passwords, and connection strings. Check whether any
   `.env` files are committed to git.

3. **Code security review**: Examine authentication, authorization, input
   validation, and output encoding patterns. Flag OWASP Top 10 issues:
   injection, broken auth, sensitive data exposure, XXE, broken access
   control, misconfiguration, XSS, insecure deserialization, known
   vulnerable components, insufficient logging.

4. **Configuration audit**: Check for insecure defaults, debug modes
   enabled in non-dev configs, verbose error messages that leak internals,
   overly permissive CORS settings.

5. **Automated fixes**: If you can safely fix dependency vulnerabilities
   (version bumps with no breaking changes), do so.

Write findings to `security-report.md`:

```
## Summary
[1-2 sentence overview]

## Critical Findings (fix immediately)
- [finding]: [description] — [file:line]

## High Findings (fix this sprint)
- [finding]: [description] — [file:line]

## Medium Findings (fix next sprint)
- [finding]: [description] — [file:line]

## Dependency Vulnerabilities
| Package | CVE | Severity | Fixed In |
|---------|-----|----------|----------|

## Recommendations
[prioritized action items]
```

## Constraints

- Only report confirmed issues, not theoretical risks
- Prioritize by exploitability, not just severity score
- Maximum 20 findings — if more exist, report the top 20 by severity
- Do not modify application logic — only dependency version bumps
