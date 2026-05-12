# Blueprint: API Staleness Gate

## Overview

`scripts/api_staleness_check.py` is a mandatory pre-operation gate that
verifies the reverse-engineered API contract is still current by comparing
the 8090 changelog against a stored verification timestamp.

## Architecture

### Decision Flow

```mermaid
flowchart TD
    START[api_staleness_check.py] --> STATE{.api-verified-at.json exists?}
    STATE -->|no| CREATE[Create with current timestamp]
    CREATE --> EXIT0[Exit 0 — baseline established]

    STATE -->|yes| FETCH[Fetch 8090 changelog]
    FETCH --> PARSE[Parse release dates]
    PARSE --> COMPARE{Latest release > verified_at?}

    COMPARE -->|no| EXIT0_FRESH[Exit 0 — API contract fresh]
    COMPARE -->|yes| EXIT1[Exit 1 — STALE — HALT]
```

### State File

`.api-verified-at.json` at the plugin root:

```json
{"verified_at": "2026-03-21T12:00:00+00:00"}
```

This file is git-versioned. Deleting it resets the baseline (the script
recreates it with the current timestamp). Deletion must not be committed.

### Changelog Parsing

The script fetches `https://www.8090.ai/docs/resources/changelog` and
extracts release dates in two formats:

- `Release date: Month Day, Year` (e.g., "March 15th, 2026")
- `Release date: Month Year` (e.g., "March 2026")

Version numbers are also extracted (`Version X.Y.Z`) for logging.

### Integration Points

- **Session Bootstrap**: `SKILL.md` mandates this check as Step 0
  before any operation
- **Exit code 0**: API contract is fresh, proceed normally
- **Exit code 1**: API contract is stale — agent must HALT and direct
  user to contact the plugin maintainer
- **Override**: User may delete `.api-verified-at.json` to accept risk

## Dependencies

- Python stdlib (`urllib.request`, `json`, `re`, `datetime`)
- Network access to `www.8090.ai/docs/resources/changelog`
