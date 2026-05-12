"""Validate PDLC artifact content against 8090 platform templates.

Validation is advisory by default. When used via ArtifactWriter with
validate=True, warning-level findings block the save.

Sources:
    docs/pdlc-8090/Agent Instructions/8090-refinery.md
    docs/pdlc-8090/Agent Instructions/foundry-agent.md
    docs/pdlc-8090/Agent Instructions/8090-planner.md

No external dependencies -- stdlib only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class ValidationWarning:
    """A single validation finding."""

    artifact_type: str
    rule: str
    severity: str  # "warning" | "info"
    message: str
    line_number: int | None = None
    suggestion: str = ""


@dataclass
class ValidationResult:
    """Aggregated validation output for one artifact."""

    artifact_type: str
    warnings: list[ValidationWarning] = field(default_factory=list)

    @property
    def has_warnings(self) -> bool:
        return any(w.severity == "warning" for w in self.warnings)

    @property
    def has_info(self) -> bool:
        return any(w.severity == "info" for w in self.warnings)

    @property
    def is_clean(self) -> bool:
        return len(self.warnings) == 0

    def summary(self) -> str:
        if self.is_clean:
            return "All checks passed."
        warn_count = sum(1 for w in self.warnings if w.severity == "warning")
        info_count = sum(1 for w in self.warnings if w.severity == "info")
        parts: list[str] = []
        if warn_count:
            parts.append(f"{warn_count} warning{'s' if warn_count != 1 else ''}")
        if info_count:
            parts.append(f"{info_count} info")
        return ", ".join(parts)


# ---------------------------------------------------------------------------
# Requirement patterns (from 8090-refinery.md)
# ---------------------------------------------------------------------------

_REQ_ID_RE = re.compile(r"REQ-[A-Z0-9]+-\d{3}")
_AC_ID_RE = re.compile(r"AC-[A-Z0-9]+-\d{3}\.\d+")
_USER_STORY_RE = re.compile(r"As an? .+, I want to .+, so that I can .+", re.IGNORECASE)
_SCAFFOLD_REQ_RE = re.compile(
    r"REQ-XXX-\d{3}"
    r"|\[role\]"
    r"|\[perform action\]"
    r"|\[achieve outcome\]"
    r"|\[precondition\]",
    re.IGNORECASE,
)
_SECTION_OVERVIEW_RE = re.compile(r"^#{1,3}\s+Overview", re.MULTILINE)
_SECTION_REQUIREMENTS_RE = re.compile(r"^#{1,3}\s+Requirements", re.MULTILINE)
_SECTION_BEHAVIOR_RE = re.compile(r"^#{1,3}\s+Feature Behavior", re.MULTILINE)

# ---------------------------------------------------------------------------
# Blueprint patterns (from 8090-pdlc-artifacts feature-blueprint.md)
# ---------------------------------------------------------------------------

_SECTION_FEATURE_SUMMARY_RE = re.compile(r"^#{1,3}\s+Feature Summary", re.MULTILINE)
_SECTION_COMPONENT_COMPOSITION_RE = re.compile(
    r"^#{1,3}\s+Component Blueprint Composition", re.MULTILINE
)
_SECTION_FEATURE_COMPONENTS_RE = re.compile(
    r"^#{1,3}\s+Feature-Specific Components", re.MULTILINE
)
_SECTION_SYSTEM_CONTRACTS_RE = re.compile(
    r"^#{1,3}\s+System Contracts", re.MULTILINE
)
_SECTION_ADR_RE = re.compile(
    r"^#{1,3}\s+Architecture Decision Records", re.MULTILINE
)

# Legacy Foundry-style blueprint patterns.
_SECTION_SOLUTION_DESIGN_RE = re.compile(r"^#{1,3}\s+Solution Design", re.MULTILINE)
_SECTION_DATA_MODEL_RE = re.compile(r"^#{1,3}\s+Data Model", re.MULTILINE)
_SECTION_API_RE = re.compile(r"^#{1,3}\s+API", re.MULTILINE)
_ENDPOINT_FORMAT_RE = re.compile(
    r"^#{3,4}\s+`(GET|POST|PUT|PATCH|DELETE)\s+/", re.MULTILINE
)
_ENTITY_HINT_RE = re.compile(
    r"\b(table|entity|schema|model|column|field|foreign key)\b", re.IGNORECASE
)
_API_HINT_RE = re.compile(
    r"\b(endpoint|route|api|request|response|payload)\b", re.IGNORECASE
)
_SCAFFOLD_BP_RE = re.compile(
    r"Decision 1|Decision 2|Key Design Decisions\s*\n-\s*Decision",
    re.IGNORECASE,
)

# ---------------------------------------------------------------------------
# Work order patterns (from 8090-planner.md)
# ---------------------------------------------------------------------------

_WO_TITLE_AND_RE = re.compile(r"\band\b", re.IGNORECASE)
_WO_TITLE_ALSO_RE = re.compile(r"\balso\b", re.IGNORECASE)
_SECTION_OBJECTIVE_RE = re.compile(r"^#{1,3}\s+Objective", re.MULTILINE)
_SECTION_SCOPE_RE = re.compile(r"^#{1,3}\s+Scope", re.MULTILINE)
_SECTION_AC_RE = re.compile(r"^#{1,3}\s+Acceptance Criteria", re.MULTILINE)
_SECTION_DEPS_RE = re.compile(r"^#{1,3}\s+Dependencies", re.MULTILINE)
# Description Guidelines sections (from 8090-planner.md Description Guidelines)
_SECTION_SUMMARY_RE = re.compile(r"^#{1,3}\s+Summary", re.MULTILINE)
_SECTION_IN_SCOPE_RE = re.compile(r"^#{1,3}\s+In Scope", re.MULTILINE)
_SECTION_OUT_OF_SCOPE_RE = re.compile(r"^#{1,3}\s+Out of Scope", re.MULTILINE)
_SECTION_WO_REQS_RE = re.compile(r"^#{1,3}\s+Requirements", re.MULTILINE)
_SECTION_WO_BLUEPRINTS_RE = re.compile(r"^#{1,3}\s+Blueprints", re.MULTILINE)


# ===================================================================
# Public API
# ===================================================================


def validate_requirement(markdown: str | None) -> ValidationResult:
    """Check requirement content against Refinery conventions."""
    result = ValidationResult(artifact_type="requirement")
    if not markdown or not markdown.strip():
        return result

    _check_scaffold(
        markdown,
        result,
        _SCAFFOLD_REQ_RE,
        "requirement",
        "Content contains template placeholders that should be replaced "
        "with real content before pushing.",
    )

    if not _SECTION_OVERVIEW_RE.search(markdown):
        result.warnings.append(
            ValidationWarning(
                artifact_type="requirement",
                rule="HAS_OVERVIEW",
                severity="info",
                message='No "Overview" section found.',
                suggestion="Add an Overview section explaining what the feature does and why.",
            )
        )

    if not _SECTION_REQUIREMENTS_RE.search(markdown):
        result.warnings.append(
            ValidationWarning(
                artifact_type="requirement",
                rule="HAS_REQUIREMENTS",
                severity="warning",
                message='No "Requirements" section found.',
                suggestion="Add a Requirements section with REQ-[PREFIX]-NNN entries.",
            )
        )
    elif not _REQ_ID_RE.search(markdown):
        result.warnings.append(
            ValidationWarning(
                artifact_type="requirement",
                rule="REQ_ID_FORMAT",
                severity="warning",
                message="Requirements section exists but no REQ-[PREFIX]-NNN IDs found.",
                suggestion='Use format "REQ-AUTH-001: Requirement Title" with a feature-specific prefix.',
            )
        )

    if _REQ_ID_RE.search(markdown) and not _AC_ID_RE.search(markdown):
        result.warnings.append(
            ValidationWarning(
                artifact_type="requirement",
                rule="AC_ID_FORMAT",
                severity="warning",
                message="Requirements found but no AC-[PREFIX]-NNN.N acceptance criteria.",
                suggestion='Use format "AC-AUTH-001.1: Criterion text" under each requirement.',
            )
        )

    if _REQ_ID_RE.search(markdown):
        has_story = any(_USER_STORY_RE.search(line) for line in markdown.split("\n"))
        if not has_story:
            result.warnings.append(
                ValidationWarning(
                    artifact_type="requirement",
                    rule="USER_STORY_FORMAT",
                    severity="warning",
                    message="No user stories in expected format found.",
                    suggestion='Use: "As a [role], I want to [action], so that I can [outcome]."',
                )
            )

    if not _SECTION_BEHAVIOR_RE.search(markdown):
        result.warnings.append(
            ValidationWarning(
                artifact_type="requirement",
                rule="HAS_BEHAVIOR_RULES",
                severity="info",
                message='No "Feature Behavior & Rules" section found.',
                suggestion="Add a section describing cross-requirement interactions and edge conditions.",
            )
        )

    return result


def validate_blueprint_summary(markdown: str) -> ValidationResult:
    """Relaxed validation for parent roll-up / summary blueprints.

    Only checks for basic structure (Overview heading, minimum length)
    without requiring full feature blueprint sections like Solution Design.
    """
    result = ValidationResult(artifact_type="blueprint_summary")
    if not markdown or not markdown.strip():
        return result

    if len(markdown.strip()) < 50:
        result.warnings.append(
            ValidationWarning(
                artifact_type="blueprint_summary",
                rule="MIN_LENGTH",
                severity="warning",
                message="Summary content is too short (< 50 characters).",
                suggestion="Provide at least a brief overview of the feature group.",
            )
        )

    if not _SECTION_OVERVIEW_RE.search(markdown):
        h2_count = sum(1 for ln in markdown.splitlines() if ln.startswith("## "))
        if h2_count == 0:
            result.warnings.append(
                ValidationWarning(
                    artifact_type="blueprint_summary",
                    rule="HAS_HEADING",
                    severity="warning",
                    message="No H2 headings found in summary.",
                    suggestion="Add at least an ## Overview section.",
                )
            )

    return result


def validate_blueprint(markdown: str | None) -> ValidationResult:
    """Check blueprint content against current and legacy conventions."""
    result = ValidationResult(artifact_type="blueprint")
    if not markdown or not markdown.strip():
        return result

    _check_scaffold(
        markdown,
        result,
        _SCAFFOLD_BP_RE,
        "blueprint",
        "Content contains placeholder text that should be replaced "
        "with real design decisions.",
    )

    canonical_sections = {
        "HAS_FEATURE_SUMMARY": (
            _SECTION_FEATURE_SUMMARY_RE,
            'No "Feature Summary" section found.',
            "Add a Feature Summary section describing the user-centered feature intent.",
        ),
        "HAS_COMPONENT_COMPOSITION": (
            _SECTION_COMPONENT_COMPOSITION_RE,
            'No "Component Blueprint Composition" section found.',
            "Add a Component Blueprint Composition section showing composed shared capabilities.",
        ),
        "HAS_FEATURE_SPECIFIC_COMPONENTS": (
            _SECTION_FEATURE_COMPONENTS_RE,
            'No "Feature-Specific Components" section found.',
            "Add Feature-Specific Components for feature-only runtime glue.",
        ),
        "HAS_SYSTEM_CONTRACTS": (
            _SECTION_SYSTEM_CONTRACTS_RE,
            'No "System Contracts" section found.',
            "Add System Contracts for invariants and integration expectations.",
        ),
        "HAS_ADRS": (
            _SECTION_ADR_RE,
            'No "Architecture Decision Records" section found.',
            "Add Architecture Decision Records for important feature decisions.",
        ),
    }
    found_canonical = {
        rule: pattern.search(markdown) is not None
        for rule, (pattern, _message, _suggestion) in canonical_sections.items()
    }
    has_any_canonical = any(found_canonical.values())
    has_full_canonical = all(found_canonical.values())
    has_legacy_solution_design = _SECTION_SOLUTION_DESIGN_RE.search(markdown) is not None

    if has_full_canonical:
        pass
    elif has_any_canonical:
        for rule, present in found_canonical.items():
            if present:
                continue
            _pattern, message, suggestion = canonical_sections[rule]
            result.warnings.append(
                ValidationWarning(
                    artifact_type="blueprint",
                    rule=rule,
                    severity="warning",
                    message=message,
                    suggestion=suggestion,
                )
            )
    elif not has_legacy_solution_design:
        result.warnings.append(
            ValidationWarning(
                artifact_type="blueprint",
                rule="HAS_BLUEPRINT_STRUCTURE",
                severity="warning",
                message="No recognized blueprint structure found.",
                suggestion=(
                    "Use the composition-first Feature Blueprint sections or a legacy "
                    "Solution Design section."
                ),
            )
        )

    if (
        not has_full_canonical
        and _ENTITY_HINT_RE.search(markdown)
        and not _SECTION_DATA_MODEL_RE.search(markdown)
    ):
        result.warnings.append(
            ValidationWarning(
                artifact_type="blueprint",
                rule="HAS_DATA_MODEL",
                severity="info",
                message="Content references data entities but has no Data Model section.",
                suggestion="Add a Data Model section defining entity schemas and relationships.",
            )
        )

    if (
        not has_full_canonical
        and _API_HINT_RE.search(markdown)
        and not _SECTION_API_RE.search(markdown)
    ):
        result.warnings.append(
            ValidationWarning(
                artifact_type="blueprint",
                rule="HAS_API_SECTION",
                severity="info",
                message="Content references API concepts but has no API section.",
                suggestion="Add an API Implementation section summarizing endpoints.",
            )
        )

    if _SECTION_API_RE.search(markdown) and not _ENDPOINT_FORMAT_RE.search(markdown):
        raw_endpoint = re.search(r"(GET|POST|PUT|PATCH|DELETE)\s+/\S+", markdown)
        if raw_endpoint:
            result.warnings.append(
                ValidationWarning(
                    artifact_type="blueprint",
                    rule="ENDPOINT_FORMAT",
                    severity="info",
                    message="API endpoints found but not using heading format.",
                    suggestion='Use "#### `GET /api/resource`" heading format for endpoints.',
                    line_number=_find_line(markdown, raw_endpoint.start()),
                )
            )

    return result


def validate_work_order(title: str | None, markdown: str | None) -> ValidationResult:
    """Check work order content against Planner conventions."""
    result = ValidationResult(artifact_type="work_order")

    if title and _WO_TITLE_AND_RE.search(title):
        result.warnings.append(
            ValidationWarning(
                artifact_type="work_order",
                rule="SINGLE_RESPONSIBILITY_TITLE",
                severity="warning",
                message='Title contains "and" -- may violate single-responsibility rule.',
                suggestion="Split into separate work orders if the title describes two distinct changes.",
            )
        )

    if title and _WO_TITLE_ALSO_RE.search(title):
        result.warnings.append(
            ValidationWarning(
                artifact_type="work_order",
                rule="SINGLE_RESPONSIBILITY_TITLE",
                severity="warning",
                message='Title contains "also" -- may violate single-responsibility rule.',
                suggestion="Split into separate work orders if the title describes two distinct changes.",
            )
        )

    if not markdown or not markdown.strip():
        return result

    if not _SECTION_OBJECTIVE_RE.search(markdown):
        result.warnings.append(
            ValidationWarning(
                artifact_type="work_order",
                rule="HAS_OBJECTIVE",
                severity="info",
                message='No "Objective" section found.',
                suggestion="Add an Objective section with a one-sentence description of what this WO accomplishes.",
            )
        )

    if not _SECTION_SCOPE_RE.search(markdown):
        result.warnings.append(
            ValidationWarning(
                artifact_type="work_order",
                rule="HAS_SCOPE",
                severity="info",
                message='No "Scope" section found.',
                suggestion="Add a Scope section listing files to modify and out-of-scope items.",
            )
        )

    if not _SECTION_AC_RE.search(markdown):
        result.warnings.append(
            ValidationWarning(
                artifact_type="work_order",
                rule="HAS_ACCEPTANCE_CRITERIA",
                severity="info",
                message='No "Acceptance Criteria" section found.',
                suggestion="Add specific, testable acceptance criteria.",
            )
        )

    if not _SECTION_DEPS_RE.search(markdown):
        result.warnings.append(
            ValidationWarning(
                artifact_type="work_order",
                rule="HAS_DEPENDENCIES",
                severity="info",
                message='No "Dependencies" section found.',
                suggestion='Add a Dependencies section with "Requires:" and "Blocks:" entries.',
            )
        )

    # Description Guidelines checks (from 8090-planner.md)
    if not _SECTION_SUMMARY_RE.search(markdown):
        result.warnings.append(
            ValidationWarning(
                artifact_type="work_order",
                rule="HAS_SUMMARY",
                severity="info",
                message='No "Summary" section found.',
                suggestion="Add a Summary section (2-3 sentences on what is being built and why).",
            )
        )

    if not _SECTION_IN_SCOPE_RE.search(markdown):
        result.warnings.append(
            ValidationWarning(
                artifact_type="work_order",
                rule="HAS_IN_SCOPE",
                severity="info",
                message='No "In Scope" section found.',
                suggestion="Add an In Scope section listing responsibilities owned by this work order.",
            )
        )

    if not _SECTION_OUT_OF_SCOPE_RE.search(markdown):
        result.warnings.append(
            ValidationWarning(
                artifact_type="work_order",
                rule="HAS_OUT_OF_SCOPE",
                severity="info",
                message='No "Out of Scope" section found.',
                suggestion="Add an Out of Scope section to prevent scope creep.",
            )
        )

    if not _SECTION_WO_REQS_RE.search(markdown):
        result.warnings.append(
            ValidationWarning(
                artifact_type="work_order",
                rule="HAS_WO_REQUIREMENTS",
                severity="info",
                message='No "Requirements" section found in work order description.',
                suggestion="Add a Requirements section with verbatim REQ/AC entries from the requirements document.",
            )
        )

    if not _SECTION_WO_BLUEPRINTS_RE.search(markdown):
        result.warnings.append(
            ValidationWarning(
                artifact_type="work_order",
                rule="HAS_WO_BLUEPRINTS",
                severity="info",
                message='No "Blueprints" section found in work order description.',
                suggestion="Add a Blueprints section naming the source blueprint(s) that inform implementation.",
            )
        )

    refs = _REQ_ID_RE.findall(markdown)
    if refs:
        prefixes = {r.split("-")[1] for r in refs}
        if len(prefixes) > 2:
            result.warnings.append(
                ValidationWarning(
                    artifact_type="work_order",
                    rule="REQ_REFERENCES_VALID",
                    severity="warning",
                    message=f"Work order references {len(prefixes)} different REQ prefixes: {', '.join(sorted(prefixes))}.",
                    suggestion="Verify cross-feature references are intentional.",
                )
            )

    return result


# ---------------------------------------------------------------------------
# ProseMirror fidelity patterns
# ---------------------------------------------------------------------------

_STRIKETHROUGH_RE = re.compile(r"~~.+?~~")
_TASK_LIST_RE = re.compile(r"^\s*- \[[ xX]\]\s+", re.MULTILINE)
_FOOTNOTE_REF_RE = re.compile(r"\[\^\w+\]")
_NESTED_LIST_RE = re.compile(r"^(?:    |\t){2,}[-*]\s+", re.MULTILINE)
_NESTED_ORDERED_LIST_RE = re.compile(r"^(?:    |\t){2,}\d+\.\s+", re.MULTILINE)
_NESTED_BLOCKQUOTE_RE = re.compile(r"^>\s*>", re.MULTILINE)


def validate_prosemirror_fidelity(markdown: str | None) -> ValidationResult:
    """Detect markdown features that lose fidelity in ProseMirror conversion.

    The 8090 TipTap editor does not support strikethrough, task lists,
    footnotes, deeply nested lists, or nested blockquotes.  Content using
    these features will render differently than the author intended.
    """
    result = ValidationResult(artifact_type="prosemirror_fidelity")
    if not markdown or not markdown.strip():
        return result

    for i, line in enumerate(markdown.split("\n"), start=1):
        if _STRIKETHROUGH_RE.search(line):
            result.warnings.append(
                ValidationWarning(
                    artifact_type="prosemirror_fidelity",
                    rule="STRIKETHROUGH_UNSUPPORTED",
                    severity="warning",
                    message="Strikethrough (~~text~~) is rendered as literal text in TipTap.",
                    line_number=i,
                    suggestion="Remove strikethrough or use bold/italic for emphasis.",
                )
            )

        if _TASK_LIST_RE.match(line):
            result.warnings.append(
                ValidationWarning(
                    artifact_type="prosemirror_fidelity",
                    rule="TASK_LIST_UNSUPPORTED",
                    severity="warning",
                    message="Task list (- [ ] / - [x]) is rendered as a plain bullet.",
                    line_number=i,
                    suggestion="Use a regular bullet list or a table to track status.",
                )
            )

        if _FOOTNOTE_REF_RE.search(line):
            result.warnings.append(
                ValidationWarning(
                    artifact_type="prosemirror_fidelity",
                    rule="FOOTNOTE_UNSUPPORTED",
                    severity="warning",
                    message="Footnote reference ([^n]) is rendered as plain text.",
                    line_number=i,
                    suggestion="Inline the footnote content or use a numbered list.",
                )
            )

        if _NESTED_BLOCKQUOTE_RE.match(line):
            result.warnings.append(
                ValidationWarning(
                    artifact_type="prosemirror_fidelity",
                    rule="NESTED_BLOCKQUOTE_UNSUPPORTED",
                    severity="warning",
                    message="Nested blockquote (>> …) — only the outer level is captured.",
                    line_number=i,
                    suggestion="Flatten to a single blockquote level.",
                )
            )

    nested_match = _NESTED_LIST_RE.search(markdown)
    if nested_match:
        result.warnings.append(
            ValidationWarning(
                artifact_type="prosemirror_fidelity",
                rule="DEEP_NESTED_LIST_UNSUPPORTED",
                severity="warning",
                message="List nested deeper than 1 level is flattened by ProseMirror.",
                line_number=_find_line(markdown, nested_match.start()),
                suggestion="Restructure to at most one level of nesting.",
            )
        )

    ordered_match = _NESTED_ORDERED_LIST_RE.search(markdown)
    if ordered_match:
        result.warnings.append(
            ValidationWarning(
                artifact_type="prosemirror_fidelity",
                rule="DEEP_NESTED_LIST_UNSUPPORTED",
                severity="warning",
                message="Ordered list nested deeper than 1 level is flattened by ProseMirror.",
                line_number=_find_line(markdown, ordered_match.start()),
                suggestion="Restructure to at most one level of nesting.",
            )
        )

    return result


# ---------------------------------------------------------------------------
# System Diagram patterns
# ---------------------------------------------------------------------------

_MERMAID_FENCE_RE = re.compile(r"```mermaid\s*\n(.+?)```", re.DOTALL)
_SUPPORTED_DIAGRAM_TYPES = re.compile(
    r"^\s*(graph\s|flowchart\s|erDiagram|sequenceDiagram|stateDiagram-v2)",
    re.MULTILINE,
)


def validate_diagram_skeleton(skeleton: str | None) -> ValidationResult:
    """Check diagram skeleton content for valid Mermaid format."""
    result = ValidationResult(artifact_type="system_diagram")
    if not skeleton or not skeleton.strip():
        result.warnings.append(
            ValidationWarning(
                artifact_type="system_diagram",
                rule="SKELETON_EMPTY",
                severity="warning",
                message="Diagram skeleton is empty.",
                suggestion="Provide a Mermaid diagram wrapped in a ```mermaid code fence.",
            )
        )
        return result

    fence_match = _MERMAID_FENCE_RE.search(skeleton)
    if not fence_match:
        result.warnings.append(
            ValidationWarning(
                artifact_type="system_diagram",
                rule="MERMAID_FENCE_REQUIRED",
                severity="warning",
                message="Diagram skeleton must be wrapped in a ```mermaid code fence.",
                suggestion="Use: ```mermaid\\ngraph LR\\n    A --> B\\n```",
            )
        )
        return result

    inner = fence_match.group(1)
    if not _SUPPORTED_DIAGRAM_TYPES.search(inner):
        result.warnings.append(
            ValidationWarning(
                artifact_type="system_diagram",
                rule="UNSUPPORTED_DIAGRAM_TYPE",
                severity="warning",
                message="Diagram type not recognized.",
                suggestion=(
                    "Supported types: graph, flowchart, erDiagram, "
                    "sequenceDiagram, stateDiagram-v2."
                ),
            )
        )

    return result


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _check_scaffold(
    markdown: str,
    result: ValidationResult,
    pattern: re.Pattern[str],
    artifact_type: str,
    message: str,
) -> None:
    match = pattern.search(markdown)
    if match:
        result.warnings.append(
            ValidationWarning(
                artifact_type=artifact_type,
                rule="SCAFFOLD_DETECTED",
                severity="warning",
                message=message,
                suggestion="Replace placeholder text with real content.",
                line_number=_find_line(markdown, match.start()),
            )
        )


def validate_overview(markdown: str) -> ValidationResult:
    """Check product-overview narrative docs with relaxed rules.

    Overview docs (business-problem, personas, success-metrics, current-state,
    product-description, technical-requirements) are free-form narrative and
    do not require REQ-IDs or structured sections.
    """
    result = ValidationResult(artifact_type="overview")
    if not markdown or not markdown.strip():
        return result

    _check_scaffold(
        markdown,
        result,
        _SCAFFOLD_REQ_RE,
        "overview",
        "Content contains template placeholders that should be replaced "
        "with real content before pushing.",
    )

    if len(markdown.strip()) < 50:
        result.warnings.append(
            ValidationWarning(
                artifact_type="overview",
                rule="MIN_CONTENT_LENGTH",
                severity="warning",
                message="Overview content is very short (< 50 characters).",
                suggestion="Expand the narrative with meaningful detail.",
            )
        )

    return result


def validate_work_order_comment(content: str | None) -> ValidationResult:
    """Check work order comment content for common issues.

    Work order comments require both plain text and ProseMirror
    representations. This validator checks the plain text side.
    """
    result = ValidationResult(artifact_type="work_order_comment")
    if not content or not content.strip():
        result.warnings.append(
            ValidationWarning(
                artifact_type="work_order_comment",
                rule="COMMENT_EMPTY",
                severity="warning",
                message="Comment content is empty.",
                suggestion="Provide meaningful comment text.",
            )
        )
        return result

    if len(content) > 10000:
        result.warnings.append(
            ValidationWarning(
                artifact_type="work_order_comment",
                rule="COMMENT_LENGTH",
                severity="warning",
                message=f"Comment is {len(content)} characters — may be too long for the UI.",
                suggestion="Consider splitting into multiple comments or attaching a file.",
            )
        )

    return result


def _find_line(text: str, char_offset: int) -> int:
    """Return 1-based line number for a character offset."""
    return text[:char_offset].count("\n") + 1
