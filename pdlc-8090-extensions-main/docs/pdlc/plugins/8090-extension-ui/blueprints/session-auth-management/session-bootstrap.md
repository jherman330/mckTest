# Blueprint: Session Bootstrap & Project Configuration

## Overview

The bootstrap sequence establishes project identity and credentials at the
start of every conversation. It spans `boot.py` and `project_config.py`:
parse a project UUID from a user-provided URL, resolve Cognito auth from
`pass`, optionally enrich `org_id` via REST, and run preflight checks so
the REST client (Cognito token) and Git are ready.

> *Reconciled 2026-04-06 — aligned spec to implementation: authentication
> is Cognito-based; API key resolution (`key_resolver.py`) has been removed.*

## Architecture

### Boot Sequence

```mermaid
sequenceDiagram
    participant U as User / Skill
    participant B as boot.py
    participant PC as project_config.py
    participant PASS as pass (pwmgr)
    participant PF as preflight.py

    U->>B: boot(url_or_uuid)
    B->>PC: parse_8090_url(url)
    PC-->>B: {project_id, url, org, ...}
    B->>PASS: pass show pdlc/8090/cognito_token
    alt Token found and valid
        PASS-->>B: cognito_token (auth_status="resolved")
    else Token expired
        PASS-->>B: expired token → auth_status="expired"
    else Token not found
        PASS-->>B: error → auth_status="not_found"
    end
    B->>PF: run_preflight()
    PF-->>B: PreflightResult (pull_ready, ...)
    B-->>U: {project_id, auth_status, ready}
```

### Module Responsibilities

| Module | Responsibility |
|--------|---------------|
| `boot.py` | Orchestrator — URL/UUID extraction, Cognito auth resolution, org discovery, preflight, `BootResult` |
| `project_config.py` | `parse_8090_url()` — normalize factory/app URLs and extract `project_id` (or org/slug placeholders) |

### URL parsing (`project_config.py`)

`parse_8090_url()` accepts recognized 8090 hosts (`factory.8090.ai`,
`app.8090.ai`, `www.8090.ai`), returns a normalized URL plus `project_id`
when the path is `/project/{uuid}/…`, and returns `org` / `project`
slug segments for app-style URLs where no UUID is present in the path.

### Cognito Auth Resolution

Cognito tokens are resolved from `pass` (`pdlc/8090/cognito_token`).
Token validity is checked via JWT `exp` claim parsing. When the token
is expired and `auto_refresh=True`, `boot()` attempts programmatic
refresh before reporting `auth_status="expired"`.

### Legacy Cleanup

On first initialization, `boot.py` removes deprecated files:

- `~/.factory/8090-projects.json` — old persistent project registry
- `{plugin_dir}/.token-cache/` — old file-based token cache

## Data Flow

```mermaid
flowchart LR
    URL[User URL/UUID] --> PARSE[parse_8090_url / UUID parse]
    PARSE --> PID[project_id]
    PID --> AUTH[resolve Cognito token from pass]
    AUTH --> PF[preflight: REST + Git]
    PF --> READY[ready = auth_status resolved and pull_ready]
```

## Error Handling

`BootResult.ready` is true only when `auth_status == "resolved"` **and**
preflight reports `pull_ready` (REST client probe GREEN — valid Cognito
token).

| Condition | auth_status | ready |
|-----------|------------|-------|
| Cognito token resolved, REST preflight GREEN | `"resolved"` | `true` |
| Cognito token resolved, REST preflight not GREEN | `"resolved"` | `false` |
| Token not in `pass` | `"not_found"` | `false` |
| Token expired (and auto-refresh failed or disabled) | `"expired"` | `false` |
| Resolution or preflight failure | `"error"` | `false` |
| Invalid URL / UUID | `"error"` | `false` |

## Dependencies

- `pass` (Unix password manager) for Cognito token material
- `preflight.py` / `api_client_8090.py` for token validation and readiness
- `python3` (stdlib only — no external packages)
