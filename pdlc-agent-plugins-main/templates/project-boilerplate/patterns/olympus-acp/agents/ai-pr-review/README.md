# AI PR Review — Prompt Overrides

These files customize the behavior of the Olympus ACP AI PR Review workflow.

## Files

| File | Purpose |
|------|---------|
| `initial.md` | First review of a new PR |
| `incremental.md` | Follow-up review after new commits |

## How It Works

The Olympus ACP `ai-pr-review` reusable workflow looks for prompt files at
`.github/workflows/agents/ai-pr-review/` in your repository. If found, they
override the central defaults from `ey-org/.github`.

## Customization

Edit these files to adjust review behavior for your project:

- **Add project-specific context**: tech stack, domain terminology, known constraints
- **Adjust priorities**: reorder the priority framework for your team's needs
- **Change constraints**: increase/decrease comment limits, adjust noise thresholds

## Reverting to Defaults

Delete `initial.md` and/or `incremental.md` to revert to the Olympus ACP
central defaults. The workflow will fall back to prompts in `ey-org/.github`.

## Reference

See [docs/AI-WORKFLOWS.md](../../docs/AI-WORKFLOWS.md) for full setup
instructions and the [Olympus ACP documentation](https://fabric.ey.com/explore/eydx/content/32d86196-f1a2-4f1a-899b-b63d1d5c24b8) for the override mechanism.
