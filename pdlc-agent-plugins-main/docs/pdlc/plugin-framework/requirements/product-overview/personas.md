# Personas

## Persona: Plugin Author

**Description:** An engineer or team lead who creates reusable skills, agents,
commands, and hooks for coding agents. They want to author once and distribute
across multiple harnesses without maintaining parallel copies.

**Goals:**
- Author a plugin using a single canonical structure and have it installable
  in Droid, Cursor, and GitHub Copilot
- Distribute plugins to team members via a local install mechanism that works
  without a centralized registry

**Pain Points:**
- Must manually rename directories (`droids/` → `agents/`) per harness
- Must remember which harnesses support which component types (no commands or
  hooks in Copilot, no user-level hooks in Cursor)
- No way to verify a plugin installed correctly without manually checking
  symlinks

**Success Criteria:**
- A single `plugins-install.sh` command installs all applicable components
  into the correct harness directory
- The tool warns about unsupported components rather than silently skipping them

---

## Persona: Agent Operator

**Description:** A developer who uses coding agents daily to implement tickets, work orders, or feature tasks. They need the agent to have the right skills, guardrails, and project context loaded automatically.

**Goals:**
- Install and manage plugins through conversational agent interaction rather
  than remembering shell script flags and directory conventions
- See which plugins are installed and available for each harness at a glance
- Ensure the agent uses the relevant requirements, blueprints, and work orders before implementing

**Pain Points:**
- Agents implement from work order titles or summaries, missing architectural
  context from blueprints and acceptance criteria from requirements
- No consistent tooling bridges planning artifacts and implementation context
- Installing plugins requires remembering flag combinations (`--cursor`,
  `--project`, `--force`) and manually checking for Python dependencies

**Success Criteria:**
- The `pdlc-plugin-installer` skill guides plugin installation through structured
  prompts (platform, scope, dry run) with prerequisite surfacing and Python
  dependency detection handled automatically
- Running `plugins-status.sh` gives a complete view of installed vs available
  plugins across all harness layers

---

## Persona: Platform Administrator

**Description:** A team lead or DevOps engineer responsible for standardizing
agent tooling across a team or organization. They manage which plugins are
approved, ensure consistent installation, and troubleshoot cross-platform
issues.

**Goals:**
- Bootstrap project-level plugin installations that stay out of version control
  (via `.git/info/exclude`)
- Target sibling projects for cross-project plugin installs without absolute
  paths
- Ensure WSL, macOS, and Linux environments all work correctly

**Pain Points:**
- Project-level installs can conflict with user-level installs, causing
  duplicate or shadowed skills
- WSL symlink limitations cause silent failures when harnesses run on the
  Windows side
- No single command to audit the full installed state across all layers and
  harnesses
**Success Criteria:**
- The installer detects and rejects conflicting user-level/project-level
  installs with actionable error messages
- WSL-specific warnings surface before installation, not after failure
