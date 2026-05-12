# Blueprint: Content Validation

## Overview

`lib/content_validator.py` validates PDLC artifact content against 8090
platform templates using regex-based pattern matching. Validation is
advisory (soft-block) — warning-level findings prevent the save and surface
diagnostics to the user, but the user can acknowledge them and proceed.
Info-level findings are shown but do not gate the operation.

### Terminology

- **Advisory (soft-block)**: Validation produces warnings that cause
  `ArtifactWriter` to return `SaveResult(success=False)` with the
  `ValidationResult` attached, without making any HTTP calls. The user
  reviews the warnings and decides whether to retry with `validate=False`
  or revise the content. This is distinct from a hard block (which would
  be unrecoverable) — the operation can always proceed at the user's
  discretion.

## Architecture

### Validation Pipeline

```mermaid
flowchart TD
    INPUT[Markdown content] --> DETECT{Artifact type?}
    DETECT -->|requirement| VR[validate_requirement]
    DETECT -->|blueprint| VB[validate_blueprint]
    DETECT -->|work_order| VW[validate_work_order]
    DETECT -->|system_diagram| VD[validate_diagram_skeleton]

    VR --> RESULT[ValidationResult]
    VB --> RESULT
    VW --> RESULT
    VD --> RESULT

    RESULT --> CHECK{has_warnings?}
    CHECK -- yes --> BLOCK[Soft-block: user must acknowledge]
    CHECK -- no --> PASS[Proceed to push]
```

### Data Model

```mermaid
classDiagram
    class ValidationResult {
        +artifact_type: str
        +warnings: list~ValidationWarning~
        +has_warnings: bool
        +has_info: bool
        +is_clean: bool
        +summary(): str
    }

    class ValidationWarning {
        +artifact_type: str
        +rule: str
        +severity: str
        +message: str
        +line_number: int?
        +suggestion: str
    }

    ValidationResult --> ValidationWarning
```

### Rule Catalog

#### Requirement Rules

| Rule | Severity | Pattern |
|------|----------|---------|
| `SCAFFOLD_DETECTED` | warning | `REQ-XXX-\d{3}`, `[role]`, `[perform action]`, `[achieve outcome]` |
| `HAS_OVERVIEW` | info | Missing `## Overview` section |
| `HAS_REQUIREMENTS` | warning | Missing `## Requirements` section |
| `REQ_ID_FORMAT` | warning | Requirements section exists but no `REQ-[A-Z]+-\d{3}` IDs |
| `AC_ID_FORMAT` | warning | REQ IDs found but no `AC-[A-Z]+-\d{3}.\d+` acceptance criteria |
| `USER_STORY_FORMAT` | warning | No "As a ..., I want to ..., so that ..." pattern |
| `HAS_BEHAVIOR_RULES` | info | Missing `## Feature Behavior` section |

#### Blueprint Rules

| Rule | Severity | Pattern |
|------|----------|---------|
| `SCAFFOLD_DETECTED` | warning | `Decision 1`, `Decision 2`, placeholder text |
| `HAS_BLUEPRINT_STRUCTURE` | warning | Missing both composition-first Feature Blueprint sections and legacy `## Solution Design` |
| `HAS_FEATURE_SUMMARY` | warning | Partial composition-first blueprint missing `## Feature Summary` |
| `HAS_COMPONENT_COMPOSITION` | warning | Partial composition-first blueprint missing `## Component Blueprint Composition` |
| `HAS_FEATURE_SPECIFIC_COMPONENTS` | warning | Partial composition-first blueprint missing `## Feature-Specific Components` |
| `HAS_SYSTEM_CONTRACTS` | warning | Partial composition-first blueprint missing `## System Contracts` |
| `HAS_ADRS` | warning | Partial composition-first blueprint missing `## Architecture Decision Records` |
| `HAS_DATA_MODEL` | info | Legacy-shaped content has entity keywords but no `## Data Model` section |
| `HAS_API_SECTION` | info | Legacy-shaped content has API keywords but no `## API` section |
| `ENDPOINT_FORMAT` | info | API endpoints not using `#### \`GET /path\`` heading format |

#### Work Order Rules

| Rule | Severity | Pattern |
|------|----------|---------|
| `SINGLE_RESPONSIBILITY_TITLE` | warning | Title contains "and" or "also" |
| `HAS_OBJECTIVE` | info | Missing `## Objective` section |
| `HAS_SCOPE` | info | Missing `## Scope` section |
| `HAS_ACCEPTANCE_CRITERIA` | info | Missing `## Acceptance Criteria` section |
| `HAS_DEPENDENCIES` | info | Missing `## Dependencies` section |
| `HAS_SUMMARY` | info | Missing `## Summary` section |
| `HAS_IN_SCOPE` | info | Missing `## In Scope` section |
| `HAS_OUT_OF_SCOPE` | info | Missing `## Out of Scope` section |
| `HAS_WO_REQUIREMENTS` | info | Missing `## Requirements` section in WO description |
| `HAS_WO_BLUEPRINTS` | info | Missing `## Blueprints` section in WO description |
| `REQ_REFERENCES_VALID` | warning | References > 2 different REQ prefixes |

#### System Diagram Rules

| Rule | Severity | Pattern |
|------|----------|---------|
| `SKELETON_EMPTY` | warning | Empty diagram skeleton |
| `MERMAID_FENCE_REQUIRED` | warning | No `` ```mermaid `` code fence |
| `UNSUPPORTED_DIAGRAM_TYPE` | warning | Diagram type not in supported set |

### Integration with ArtifactWriter

When `ArtifactWriter(validate=True)`, validation runs before every save.
Warning-level findings produce a `SaveResult(success=False)` with the
`ValidationResult` attached, without making any HTTP calls.

## Dependencies

- Python stdlib only (`re`, `dataclasses`)
- Rule patterns derived from 8090 agent instructions (8090-refinery.md,
  foundry-agent.md, 8090-planner.md)
