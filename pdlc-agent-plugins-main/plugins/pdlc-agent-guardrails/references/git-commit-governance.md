# Git Commit Governance

Rules for when and how an agent may create git commits.

## Permission Model

Never run `git commit` without explicit user permission.

### Implicit Consent

A direct git verb in imperative form counts as permission:

- "commit this" — permission granted.
- "push to origin" — permission granted (implies commit if needed).
- "stage and commit the changes" — permission granted.

### Requires Explicit Confirmation

Vague or indirect verbs do **not** grant permission:

- "save my work" — ask first.
- "ship it" — ask first.
- "wrap this up" — ask first.
- "we're done" — ask first.

When in doubt, ask.

## Commit Flow

1. **Summarize changes.** Present a concise summary of what will be
   committed (files changed, nature of changes).
2. **Request permission.** Ask the user for explicit yes/no confirmation.
3. **Wait for response.** Do not proceed until the user confirms.
4. **Commit.** Use a clear, descriptive commit message that explains the
   *why*, not just the *what*.

## Scope

This reference governs the commit decision only. Commit message style,
branch naming, and push policies are project-level concerns defined
elsewhere.
