"""Tests for content_validator.py."""

from __future__ import annotations

from content_validator import (
    ValidationResult,
    ValidationWarning,
    validate_blueprint,
    validate_diagram_skeleton,
    validate_overview,
    validate_prosemirror_fidelity,
    validate_requirement,
    validate_work_order,
    validate_work_order_comment,
)

# ===================================================================
# Requirement validation
# ===================================================================

VALID_REQUIREMENT = """\
## Overview

This feature allows users to authenticate via OAuth2.

## Requirements

### REQ-AUTH-001: User Login

As a registered user, I want to log in with my credentials, so that I can access my dashboard.

**Acceptance Criteria:**
- AC-AUTH-001.1: Given valid credentials, the system returns a JWT token.
- AC-AUTH-001.2: Given invalid credentials, the system returns 401.

### REQ-AUTH-002: Password Reset

As a registered user, I want to reset my password, so that I can regain access.

**Acceptance Criteria:**
- AC-AUTH-002.1: A reset link is sent to the registered email.

## Feature Behavior & Rules

Login attempts are rate-limited to 5 per minute per IP.
"""


def test_requirement_valid_full_document():
    result = validate_requirement(VALID_REQUIREMENT)
    assert result.is_clean
    assert result.summary() == "All checks passed."


def test_requirement_missing_req_ids():
    md = "## Overview\n\nSome text.\n\n## Requirements\n\nThe system shall do X."
    result = validate_requirement(md)
    rules = {w.rule for w in result.warnings}
    assert "REQ_ID_FORMAT" in rules


def test_requirement_ids_allow_numeric_prefix_segments():
    md = (
        "## Overview\n\nText.\n\n"
        "## Requirements\n\n"
        "REQ-RM1-001: Phase gate\n\n"
        "As an engagement lead, I want to enforce a phase gate, so that I can control scope.\n\n"
        "AC-RM1-001.1: Gate is documented.\n\n"
        "## Feature Behavior & Rules\n\nRules."
    )
    result = validate_requirement(md)
    rules = {w.rule for w in result.warnings}
    assert "REQ_ID_FORMAT" not in rules
    assert "AC_ID_FORMAT" not in rules
    assert "USER_STORY_FORMAT" not in rules


def test_requirement_scaffold_detection():
    md = "## Requirements\n\nREQ-XXX-001: Placeholder\n\nAs a [role], I want to [perform action]."
    result = validate_requirement(md)
    rules = {w.rule for w in result.warnings}
    assert "SCAFFOLD_DETECTED" in rules


def test_requirement_user_story_format():
    md = "## Requirements\n\nREQ-AUTH-001: Login\n\nUsers should be able to log in."
    result = validate_requirement(md)
    rules = {w.rule for w in result.warnings}
    assert "USER_STORY_FORMAT" in rules


def test_requirement_missing_ac_ids():
    md = (
        "## Overview\n\nText.\n\n"
        "## Requirements\n\n"
        "REQ-AUTH-001: Login\n\n"
        "As a user, I want to log in, so that I can access the app.\n\n"
        "The system shall validate credentials."
    )
    result = validate_requirement(md)
    rules = {w.rule for w in result.warnings}
    assert "AC_ID_FORMAT" in rules


def test_requirement_missing_overview():
    md = "## Requirements\n\nREQ-AUTH-001: Login\n\nAs a user, I want to log in, so that I can see data.\n\nAC-AUTH-001.1: Works."
    result = validate_requirement(md)
    rules = {w.rule for w in result.warnings}
    assert "HAS_OVERVIEW" in rules


def test_requirement_missing_behavior_rules():
    md = "## Overview\n\nText.\n\n## Requirements\n\nREQ-A-001: X\n\nAs a user, I want to do X, so that I can Y.\n\nAC-A-001.1: Z."
    result = validate_requirement(md)
    rules = {w.rule for w in result.warnings}
    assert "HAS_BEHAVIOR_RULES" in rules


# ===================================================================
# Blueprint validation
# ===================================================================

VALID_BLUEPRINT = """\
## Solution Design

The service uses a three-tier architecture with a FastAPI backend,
React frontend, and PostgreSQL database.

### Data Model

#### `User` Table

| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| email | VARCHAR(255) | UNIQUE, NOT NULL |

### API Implementation

#### `GET /api/users`

Returns a paginated list of users.

#### `POST /api/users`

Creates a new user record.
"""


VALID_COMPOSITION_BLUEPRINT = """\
# Session Bootstrap — Feature Blueprint

## Feature Summary

Session bootstrap gives agents the current 8090 project context before they
attempt requirements, blueprint, or work order operations.

## Component Blueprint Composition

### @8090 API Client

The feature uses #SoftwareFactoryClient to read project metadata and validate
the target project before sync operations begin.

## Feature-Specific Components

```component
name: SessionBootstrapRunner
container: 8090 Extension UI
responsibilities:
    - Resolve `ProjectContext` from a project URL or UUID
    - Hand validated context to #SoftwareFactoryClient
```

#SessionBootstrapRunner calls #SoftwareFactoryClient only after the project
identifier is validated.

## System Contracts

### Key Contracts

The selected project UUID is immutable for the current sync invocation.

### Integration Contracts

All downstream 8090 REST calls receive the same validated project UUID.

## Architecture Decision Records

### ADR-001: Validate project context before sync

**Context:** Sync writes require a valid project boundary.
**Decision:** Resolve and validate project context before artifact writes.
**Consequences:** Invalid project URLs fail before any remote mutation.
"""


def test_blueprint_valid_full_document():
    result = validate_blueprint(VALID_BLUEPRINT)
    assert result.is_clean


def test_blueprint_accepts_composition_first_feature_blueprint():
    result = validate_blueprint(VALID_COMPOSITION_BLUEPRINT)
    assert result.is_clean


def test_blueprint_missing_recognized_structure():
    md = "## Architecture\n\nSome design text."
    result = validate_blueprint(md)
    rules = {w.rule for w in result.warnings}
    assert "HAS_BLUEPRINT_STRUCTURE" in rules


def test_blueprint_scaffold_detection():
    md = "## Solution Design\n\n### Key Design Decisions\n- Decision 1\n- Decision 2"
    result = validate_blueprint(md)
    rules = {w.rule for w in result.warnings}
    assert "SCAFFOLD_DETECTED" in rules


def test_blueprint_api_endpoint_format():
    md = "## Solution Design\n\nText.\n\n## API\n\nGET /api/users returns users."
    result = validate_blueprint(md)
    rules = {w.rule for w in result.warnings}
    assert "ENDPOINT_FORMAT" in rules


def test_blueprint_missing_data_model_when_entities_mentioned():
    md = "## Solution Design\n\nThe User table stores credentials."
    result = validate_blueprint(md)
    rules = {w.rule for w in result.warnings}
    assert "HAS_DATA_MODEL" in rules


def test_blueprint_missing_api_section_when_endpoints_mentioned():
    md = "## Solution Design\n\nThe endpoint returns JSON payloads."
    result = validate_blueprint(md)
    rules = {w.rule for w in result.warnings}
    assert "HAS_API_SECTION" in rules


# ===================================================================
# Work order validation
# ===================================================================

VALID_WO_DESCRIPTION = """\
## Summary

Add email format validation to the user registration endpoint so that
malformed email addresses are rejected at the API boundary.

## In Scope

- Email format validation on the registration endpoint
- Error response for invalid emails

## Out of Scope

- Password strength validation (separate WO)
- Email verification flow

## Objective

Add email validation to the registration endpoint.

## Scope

**Files to modify:**
- src/auth/register.py -- add email format check
- tests/test_register.py -- add validation tests

## Acceptance Criteria

- [ ] Invalid emails return 400 with error code EMAIL_INVALID
- [ ] All existing tests pass

## Dependencies

- Requires: None
- Blocks: WO-103

## Requirements

### REQ-AUTH-003: Email Validation

As a user, I want my email to be validated at registration, so that I can avoid typos.

**Acceptance Criteria:**
- AC-AUTH-003.1: Malformed emails are rejected with 400.

## Blueprints

- User Authentication — covers registration endpoint design
"""


def test_work_order_valid():
    result = validate_work_order(
        "Add email validation to registration", VALID_WO_DESCRIPTION
    )
    assert result.is_clean


def test_work_order_title_with_and():
    result = validate_work_order(
        "Add email validation and password strength checking",
        VALID_WO_DESCRIPTION,
    )
    rules = {w.rule for w in result.warnings}
    assert "SINGLE_RESPONSIBILITY_TITLE" in rules


def test_work_order_title_with_also():
    result = validate_work_order(
        "Add login endpoint, also refactor auth module",
        VALID_WO_DESCRIPTION,
    )
    rules = {w.rule for w in result.warnings}
    assert "SINGLE_RESPONSIBILITY_TITLE" in rules


def test_work_order_missing_sections():
    result = validate_work_order("Add feature X", "Implement the feature.")
    rules = {w.rule for w in result.warnings}
    assert "HAS_OBJECTIVE" in rules
    assert "HAS_SCOPE" in rules
    assert "HAS_ACCEPTANCE_CRITERIA" in rules
    assert "HAS_DEPENDENCIES" in rules


def test_work_order_missing_description_guidelines_sections():
    md = (
        "## Objective\n\nDo X.\n\n"
        "## Scope\n\nFiles.\n\n"
        "## Acceptance Criteria\n\n- Done.\n\n"
        "## Dependencies\n\n- None."
    )
    result = validate_work_order("Add feature X", md)
    rules = {w.rule for w in result.warnings}
    assert "HAS_SUMMARY" in rules
    assert "HAS_IN_SCOPE" in rules
    assert "HAS_OUT_OF_SCOPE" in rules
    assert "HAS_WO_REQUIREMENTS" in rules
    assert "HAS_WO_BLUEPRINTS" in rules
    assert all(
        w.severity == "info" for w in result.warnings if w.rule.startswith("HAS_")
    )


def test_work_order_many_req_prefixes():
    md = (
        "## Objective\n\nCross-cutting change.\n\n"
        "## Scope\n\nFiles.\n\n"
        "## Acceptance Criteria\n\n- Done.\n\n"
        "## Dependencies\n\n- None.\n\n"
        "References: REQ-AUTH-001, REQ-PAY-002, REQ-INV-003."
    )
    result = validate_work_order("Cross-cutting change", md)
    rules = {w.rule for w in result.warnings}
    assert "REQ_REFERENCES_VALID" in rules


# ===================================================================
# Edge cases & result formatting
# ===================================================================


def test_validation_result_summary():
    result = ValidationResult(artifact_type="requirement")
    assert result.summary() == "All checks passed."

    result2 = validate_requirement("")
    assert result2.is_clean


def test_empty_content():
    assert validate_requirement("").is_clean
    assert validate_blueprint("").is_clean
    assert validate_work_order("", "").is_clean


def test_minimal_content():
    result = validate_requirement("Just a paragraph.")
    assert not result.is_clean  # should flag missing sections


def test_summary_format_mixed():
    md = "## Requirements\n\nThe system shall do X."
    result = validate_requirement(md)
    summary = result.summary()
    assert "warning" in summary or "info" in summary


# ===================================================================
# Diagram skeleton validation
# ===================================================================


def test_valid_graph_skeleton():
    skeleton = "```mermaid\ngraph LR\n    A --> B\n```"
    result = validate_diagram_skeleton(skeleton)
    assert result.is_clean


def test_valid_er_diagram():
    skeleton = "```mermaid\nerDiagram\n    USER ||--o{ ORDER : places\n```"
    result = validate_diagram_skeleton(skeleton)
    assert result.is_clean


def test_valid_sequence_diagram():
    skeleton = "```mermaid\nsequenceDiagram\n    Alice->>Bob: Hello\n```"
    result = validate_diagram_skeleton(skeleton)
    assert result.is_clean


def test_valid_flowchart():
    skeleton = "```mermaid\nflowchart TD\n    A --> B\n```"
    result = validate_diagram_skeleton(skeleton)
    assert result.is_clean


def test_valid_state_diagram():
    skeleton = "```mermaid\nstateDiagram-v2\n    [*] --> Active\n```"
    result = validate_diagram_skeleton(skeleton)
    assert result.is_clean


def test_missing_mermaid_fence():
    skeleton = "graph LR\n    A --> B"
    result = validate_diagram_skeleton(skeleton)
    assert result.has_warnings
    rules = {w.rule for w in result.warnings}
    assert "MERMAID_FENCE_REQUIRED" in rules


def test_unsupported_diagram_type():
    skeleton = '```mermaid\npie title Pets\n    "Dogs" : 40\n```'
    result = validate_diagram_skeleton(skeleton)
    assert result.has_warnings
    rules = {w.rule for w in result.warnings}
    assert "UNSUPPORTED_DIAGRAM_TYPE" in rules


def test_empty_skeleton():
    result = validate_diagram_skeleton("")
    assert result.has_warnings
    rules = {w.rule for w in result.warnings}
    assert "SKELETON_EMPTY" in rules


def test_whitespace_only_skeleton():
    result = validate_diagram_skeleton("   \n  ")
    assert result.has_warnings


# ===================================================================
# ProseMirror fidelity validation
# ===================================================================


def test_fidelity_clean_content():
    md = "# Heading\n\nA paragraph with **bold** and *italic*.\n\n- item 1\n- item 2\n"
    result = validate_prosemirror_fidelity(md)
    assert result.is_clean


def test_fidelity_empty_content():
    assert validate_prosemirror_fidelity("").is_clean
    assert validate_prosemirror_fidelity("   \n  ").is_clean


def test_fidelity_strikethrough():
    md = "Some ~~deleted~~ text."
    result = validate_prosemirror_fidelity(md)
    rules = {w.rule for w in result.warnings}
    assert "STRIKETHROUGH_UNSUPPORTED" in rules
    assert result.warnings[0].line_number == 1


def test_fidelity_task_list_unchecked():
    md = "# Tasks\n\n- [ ] Do something\n- [ ] Do another thing\n"
    result = validate_prosemirror_fidelity(md)
    rules = {w.rule for w in result.warnings}
    assert "TASK_LIST_UNSUPPORTED" in rules


def test_fidelity_task_list_checked():
    md = "- [x] Completed task\n"
    result = validate_prosemirror_fidelity(md)
    rules = {w.rule for w in result.warnings}
    assert "TASK_LIST_UNSUPPORTED" in rules


def test_fidelity_footnote():
    md = "See the docs[^1] for more.\n\n[^1]: Reference text."
    result = validate_prosemirror_fidelity(md)
    rules = {w.rule for w in result.warnings}
    assert "FOOTNOTE_UNSUPPORTED" in rules


def test_fidelity_nested_list_deep():
    md = "- top\n    - mid\n        - deep\n"
    result = validate_prosemirror_fidelity(md)
    rules = {w.rule for w in result.warnings}
    assert "DEEP_NESTED_LIST_UNSUPPORTED" in rules


def test_fidelity_nested_ordered_list_deep():
    md = "1. top\n    1. mid\n        1. deep\n"
    result = validate_prosemirror_fidelity(md)
    rules = {w.rule for w in result.warnings}
    assert "DEEP_NESTED_LIST_UNSUPPORTED" in rules


def test_fidelity_nested_blockquote():
    md = "> outer\n> > inner\n"
    result = validate_prosemirror_fidelity(md)
    rules = {w.rule for w in result.warnings}
    assert "NESTED_BLOCKQUOTE_UNSUPPORTED" in rules


def test_fidelity_single_level_list_ok():
    md = "- top\n    - nested once\n"
    result = validate_prosemirror_fidelity(md)
    rules = {w.rule for w in result.warnings}
    assert "DEEP_NESTED_LIST_UNSUPPORTED" not in rules


def test_fidelity_single_blockquote_ok():
    md = "> Just a single quote level.\n"
    result = validate_prosemirror_fidelity(md)
    rules = {w.rule for w in result.warnings}
    assert "NESTED_BLOCKQUOTE_UNSUPPORTED" not in rules


# ===================================================================
# Work order comment validation
# ===================================================================


def test_comment_valid():
    result = validate_work_order_comment("Implemented the login flow per REQ-AUTH-001.")
    assert result.is_clean


def test_comment_empty_string():
    result = validate_work_order_comment("")
    rules = {w.rule for w in result.warnings}
    assert "COMMENT_EMPTY" in rules
    assert result.has_warnings


def test_comment_whitespace_only():
    result = validate_work_order_comment("   \n  ")
    rules = {w.rule for w in result.warnings}
    assert "COMMENT_EMPTY" in rules


def test_comment_none():
    result = validate_work_order_comment(None)
    rules = {w.rule for w in result.warnings}
    assert "COMMENT_EMPTY" in rules


def test_comment_too_long():
    result = validate_work_order_comment("x" * 10001)
    rules = {w.rule for w in result.warnings}
    assert "COMMENT_LENGTH" in rules
    assert "10001 characters" in result.warnings[0].message


def test_comment_at_length_limit():
    result = validate_work_order_comment("x" * 10000)
    assert result.is_clean


# ===================================================================
# ValidationResult property coverage
# ===================================================================


def test_result_has_warnings_true():
    result = ValidationResult(
        artifact_type="test",
        warnings=[
            ValidationWarning("test", "RULE", "warning", "msg"),
        ],
    )
    assert result.has_warnings is True
    assert result.has_info is False
    assert result.is_clean is False


def test_result_has_info_true():
    result = ValidationResult(
        artifact_type="test",
        warnings=[
            ValidationWarning("test", "RULE", "info", "msg"),
        ],
    )
    assert result.has_warnings is False
    assert result.has_info is True
    assert result.is_clean is False


def test_result_mixed_severities():
    result = ValidationResult(
        artifact_type="test",
        warnings=[
            ValidationWarning("test", "R1", "warning", "w"),
            ValidationWarning("test", "R2", "info", "i"),
        ],
    )
    assert result.has_warnings is True
    assert result.has_info is True
    assert result.summary() == "1 warning, 1 info"


def test_result_multiple_warnings_summary():
    result = ValidationResult(
        artifact_type="test",
        warnings=[
            ValidationWarning("test", "R1", "warning", "w1"),
            ValidationWarning("test", "R2", "warning", "w2"),
        ],
    )
    assert result.summary() == "2 warnings"


# ===================================================================
# None / whitespace input edge cases
# ===================================================================


def test_requirement_none_input():
    result = validate_requirement(None)
    assert result.is_clean


def test_blueprint_none_input():
    result = validate_blueprint(None)
    assert result.is_clean


def test_work_order_none_title_and_content():
    result = validate_work_order(None, None)
    assert result.is_clean


def test_work_order_empty_title_with_content():
    result = validate_work_order("", "## Objective\n\nDo X.")
    rules = {w.rule for w in result.warnings}
    assert "SINGLE_RESPONSIBILITY_TITLE" not in rules


def test_prosemirror_none_input():
    result = validate_prosemirror_fidelity(None)
    assert result.is_clean


def test_diagram_none_input():
    result = validate_diagram_skeleton(None)
    rules = {w.rule for w in result.warnings}
    assert "SKELETON_EMPTY" in rules


# ===================================================================
# Line number accuracy
# ===================================================================


def test_scaffold_reports_correct_line():
    md = "# Title\n\nSome text.\n\nREQ-XXX-001: Placeholder"
    result = validate_requirement(md)
    scaffold_warnings = [w for w in result.warnings if w.rule == "SCAFFOLD_DETECTED"]
    assert len(scaffold_warnings) == 1
    assert scaffold_warnings[0].line_number == 5


def test_endpoint_format_reports_correct_line():
    md = (
        "## Solution Design\n\n"
        "Architecture notes.\n\n"
        "## API\n\n"
        "GET /api/users returns a list of users.\n"
    )
    result = validate_blueprint(md)
    endpoint_warnings = [w for w in result.warnings if w.rule == "ENDPOINT_FORMAT"]
    assert len(endpoint_warnings) == 1
    assert endpoint_warnings[0].line_number == 7


def test_fidelity_strikethrough_on_later_line():
    md = "# Title\n\nNormal text.\n\nSome ~~deleted~~ text.\n"
    result = validate_prosemirror_fidelity(md)
    assert result.warnings[0].line_number == 5


# ===================================================================
# Overview validation
# ===================================================================


class TestValidateOverview:
    def test_clean_overview_passes(self):
        md = (
            "# Business Problem\n\n"
            "The current onboarding flow has a 40% drop-off rate because "
            "users cannot complete identity verification without a desktop browser. "
            "Mobile users are forced to restart the process on a laptop."
        )
        result = validate_overview(md)
        assert result.is_clean

    def test_empty_overview_returns_empty(self):
        result = validate_overview("")
        assert result.is_clean
        assert result.warnings == []

    def test_scaffold_placeholder_warns(self):
        md = (
            "# Personas\n\n"
            "REQ-XXX-001: This persona needs to be filled in with real content "
            "that describes the target user."
        )
        result = validate_overview(md)
        rules = {w.rule for w in result.warnings}
        assert "SCAFFOLD_DETECTED" in rules

    def test_short_overview_warns(self):
        md = "Too short."
        result = validate_overview(md)
        rules = {w.rule for w in result.warnings}
        assert "MIN_CONTENT_LENGTH" in rules
        assert result.warnings[0].severity == "warning"


# ===================================================================
# Work order: two-prefix references are fine
# ===================================================================


def test_work_order_two_req_prefixes_ok():
    md = (
        "## Objective\n\nDo X.\n\n"
        "## Scope\n\nFiles.\n\n"
        "## Acceptance Criteria\n\n- Done.\n\n"
        "## Dependencies\n\n- None.\n\n"
        "References: REQ-AUTH-001, REQ-PAY-002."
    )
    result = validate_work_order("Change X", md)
    rules = {w.rule for w in result.warnings}
    assert "REQ_REFERENCES_VALID" not in rules


# ===================================================================
# Blueprint summary validation (WI-7)
# ===================================================================


class TestBlueprintSummaryValidation:
    def test_valid_summary_passes(self):
        from content_validator import validate_blueprint_summary

        md = (
            "# Feature Group Overview\n\n"
            "## Overview\n\n"
            "This parent feature covers authentication, authorization, "
            "and session management across the platform.\n\n"
            "## Child Features\n\n"
            "- Auth Service\n- Token Manager\n- Session Store\n"
        )
        result = validate_blueprint_summary(md)
        assert not result.has_warnings

    def test_too_short_fails(self):
        from content_validator import validate_blueprint_summary

        result = validate_blueprint_summary("# Short\n\n## Overview\n")
        assert result.has_warnings
        rules = {w.rule for w in result.warnings}
        assert "MIN_LENGTH" in rules

    def test_no_headings_fails(self):
        from content_validator import validate_blueprint_summary

        result = validate_blueprint_summary(
            "Just a paragraph of text without any headings at all, "
            "which is longer than fifty characters for sure."
        )
        assert result.has_warnings
        rules = {w.rule for w in result.warnings}
        assert "HAS_HEADING" in rules

    def test_empty_returns_clean(self):
        from content_validator import validate_blueprint_summary

        result = validate_blueprint_summary("")
        assert result.is_clean

    def test_full_blueprint_also_passes_summary(self):
        from content_validator import validate_blueprint_summary

        md = (
            "# Full Blueprint\n\n"
            "## Overview\n\nDetailed overview.\n\n"
            "## Solution Design\n\nArchitecture.\n\n"
            "## Data Model\n\nSchemas.\n"
        )
        result = validate_blueprint_summary(md)
        assert not result.has_warnings
