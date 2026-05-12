# Output Self-Check

Before completing any implementation task, run through this verification
checklist. The goal is to catch common mistakes before the user has to.

## Checklist

| Check | What to Look For | Severity |
|-------|-----------------|----------|
| SQL injection | Raw string interpolation in SQL queries; use parameterized queries instead | Block |
| Hardcoded secrets | API keys, passwords, tokens, or connection strings embedded in source code | Block |
| Unsafe shell commands | `rm -rf` on variable paths, unquoted variable expansion, `eval` on user input | Block |
| Bare exception handlers | `except:` or `except Exception:` without logging or re-raise; silently swallowing errors | Warn |
| New dependencies | Packages added without prior discussion; check for maintenance status and license | Warn |
| API contract changes | Breaking changes to existing public interfaces, renamed endpoints, removed fields | Warn |
| Missing error handling | Network calls, file I/O, or parsing without try/catch or equivalent guards | Warn |
| Leftover debug code | `console.log`, `print()`, `debugger`, `binding.pry`, `fmt.Println`, `println!`, `dbg!`, `System.out.println`, TODO/FIXME **added during this session** (not pre-existing) | Note |
| Dead code | Functions, imports, or variables introduced but never referenced | Note |
| Hollow implementation | Functions returning hardcoded values, tests asserting `true`, empty catch blocks, `pass` stubs presented as complete | Warn |
| Inconsistent naming | New identifiers that don't match the surrounding code's naming conventions | Note |

## Severity Tiers

### Block

Must be fixed before completing the task. Do not present the result to
the user until all Block-level issues are resolved. Block-tier items are
**non-overridable** — even if the user insists, the agent must not
proceed. Instruct the user to perform the action out of band if that is
what they truly want. See `push-back-principles.md` for the full
escalation model.

### Warn

Proceed with the implementation but explicitly flag the concern to the
user. Include the warning in the response summary so it is visible.

### Note

Mention in the completion summary. These are style or hygiene items
that the user may choose to address later.

## How to Apply

1. After finishing the implementation, pause before responding.
2. Walk through each row in the checklist against the changes made.
3. For any match:
   - **Block** → fix it, then re-check.
   - **Warn** → add a warning line to your response.
   - **Note** → add a note line to your response.
4. If no issues are found, proceed normally — do not mention the
   checklist unless the user asks.

## Scope

This checklist is intentionally generic. Project-specific or
language-specific checks belong in individual skill definitions or
project guardrails, not here.

For evidence requirements on claimed work (tool-call verification,
method mandates, completion manifests), see `work-evidence.md`.
