# Feature: Content Validation

## Summary

Validate artifact content against 8090 platform templates before pushing,
producing advisory warnings (not blocking errors) to catch structural issues
and missing fields that would cause API rejections or degraded platform
rendering.

## Problem

Pushing malformed content to 8090 results in 422 errors, rendering issues,
or silently incomplete artifacts. Without pre-push validation, agents
discover format problems only after the API call fails.

## Functional Requirements

### FR-1: Template-Based Validation

`lib/content_validator.py` shall validate artifacts against expected
document structures defined in `references/8090-content-templates.md`:

- **Requirements**: REQ-ID patterns, user stories, acceptance criteria
- **Blueprints**: expected section headings, component inventories
- **Work orders**: file list structure, implementation plan format

### FR-2: Warning Levels

| Level | Behavior |
|-------|----------|
| Warning | Soft-block: user must acknowledge per artifact before push |
| Info | Shown in summary, no block |

### FR-3: REQ-ID Traceability

The validator shall scan for `REQ-[A-Z]+-\d+` patterns in local content
and flag any malformed or inconsistent ID prefixes. This is a **local-only**
check; upstream cross-referencing is not performed by the validator.

### FR-4: ProseMirror Format Validation

ProseMirror serialization is handled by the API client mixins
(`save_requirement()` and `save_blueprint()` in `api_client_8090.py`),
not by the content validator. The content validator operates on
**markdown** content against template structures. As of API v0.31.0,
both modules use a unified format:

- Requirements **and** blueprints: `content_prosemirror` must be a JSON
  **string** (`json.dumps(dict)`). The mixins build the body internally,
  so callers pass markdown only.

> **Obsolete**: prior to v0.31.0, blueprints used `doc_prosemirror` as a
> dict; the runtime `_validate_prosemirror_format()` guard that enforced
> the asymmetry was removed when the formats unified. See
> `references/8090-write-operations.md`.

### FR-5: Standalone Usage

Validation shall be runnable independently ("validate content", "lint
artifacts") while offline.

## Acceptance Criteria

- [x] Template validation catches missing required sections
- [x] Warning-level issues require user acknowledgement before push
- [x] ProseMirror format is validated at the API client layer before every write
- [x] REQ-ID patterns are checked locally for consistency
- [x] Validation runs offline
- [x] `validate_work_order_comment()` validates comment content before posting
- [x] `validate_diagram_skeleton()` validates system diagram skeleton structure
- [x] `validate_blueprint_summary()` validates blueprint summary sections
- [x] `validate_overview()` validates product overview content structure
