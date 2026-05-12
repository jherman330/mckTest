"""Response shape validation against the OpenAPI spec.

Compares live API responses against OpenAPI spec schemas to detect drift:
- New fields added (additive — warning)
- Expected fields missing (breaking — error)
- Type mismatches (breaking — error)

stdlib-only — no external dependencies.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

PYTHON_TYPE_TO_JSON: dict[type, str] = {
    dict: "object",
    list: "array",
    str: "string",
    int: "integer",
    float: "number",
    bool: "boolean",
    type(None): "null",
}


class DriftSeverity(str, Enum):
    WARNING = "warning"
    ERROR = "error"


@dataclass
class SchemaDrift:
    """A single schema drift finding."""

    path: str
    drift_type: str
    severity: DriftSeverity
    detail: str
    expected: str = ""
    actual: str = ""


@dataclass
class ValidationReport:
    """Aggregated validation results for one endpoint."""

    endpoint: str
    findings: list[SchemaDrift] = field(default_factory=list)

    @property
    def has_errors(self) -> bool:
        return any(f.severity == DriftSeverity.ERROR for f in self.findings)

    @property
    def has_warnings(self) -> bool:
        return any(f.severity == DriftSeverity.WARNING for f in self.findings)

    @property
    def error_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == DriftSeverity.ERROR)

    @property
    def warning_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == DriftSeverity.WARNING)


def load_spec(spec_path: Path) -> dict:
    """Load the OpenAPI spec from disk."""
    return json.loads(spec_path.read_text(encoding="utf-8"))


def resolve_ref(spec: dict, ref: str) -> dict:
    """Resolve a ``$ref`` pointer within the spec.

    Handles ``#/components/schemas/Foo`` style refs.
    Returns the resolved schema dict, or empty dict on failure.
    """
    if not ref or not ref.startswith("#/"):
        return {}
    parts = ref[2:].split("/")
    node: Any = spec
    for part in parts:
        if not isinstance(node, dict) or part not in node:
            return {}
        node = node[part]
    if isinstance(node, dict):
        return node
    return {}


def _json_type_of(value: Any) -> str:
    """Map a Python value to its JSON type name."""
    if isinstance(value, bool):
        return "boolean"
    return PYTHON_TYPE_TO_JSON.get(type(value), "unknown")


def _types_compatible(json_type: str, actual_type: str) -> bool:
    """Check if an actual JSON type is compatible with an expected type."""
    if json_type == actual_type:
        return True
    if json_type == "number" and actual_type == "integer":
        return True
    return False


def _normalize_type_list(schema: dict) -> list[str]:
    """Extract the list of acceptable types from a schema node.

    Handles both OpenAPI 3.0 (``type`` as string + ``nullable: true``)
    and OpenAPI 3.1 (``type`` as list, e.g. ``["string", "null"]``).
    """
    schema_type = schema.get("type")
    if isinstance(schema_type, list):
        return list(schema_type)
    types: list[str] = []
    if isinstance(schema_type, str):
        types.append(schema_type)
    if schema.get("nullable"):
        if "null" not in types:
            types.append("null")
    return types


def validate_response(
    response_body: Any,
    schema: dict,
    spec: dict,
    path_prefix: str = "",
) -> list[SchemaDrift]:
    """Compare a response body against an OpenAPI schema.

    Walks the schema tree and compares against the response structure.
    Handles ``$ref`` resolution, ``anyOf``/``oneOf``, nullable fields,
    and type-list syntax from OpenAPI 3.1.
    """
    if "$ref" in schema:
        schema = resolve_ref(spec, schema["$ref"])
        if not schema:
            return []

    if "anyOf" in schema or "oneOf" in schema:
        return _validate_any_of(response_body, schema, spec, path_prefix)

    allowed_types = _normalize_type_list(schema)

    if not allowed_types:
        return []

    actual_type = _json_type_of(response_body)

    if actual_type == "null" and "null" in allowed_types:
        return []

    if "object" in allowed_types and isinstance(response_body, dict):
        return _validate_object(response_body, schema, spec, path_prefix)

    if "array" in allowed_types and isinstance(response_body, list):
        return _validate_array(response_body, schema, spec, path_prefix)

    if not any(_types_compatible(t, actual_type) for t in allowed_types):
        expected = ", ".join(allowed_types)
        path = path_prefix.rstrip(".")
        return [
            SchemaDrift(
                path=path or "(root)",
                drift_type="type_mismatch",
                severity=DriftSeverity.ERROR,
                detail=f"Expected type {expected}, got {actual_type}",
                expected=expected,
                actual=actual_type,
            )
        ]

    return []


def _validate_object(
    response_body: dict,
    schema: dict,
    spec: dict,
    path_prefix: str,
) -> list[SchemaDrift]:
    findings: list[SchemaDrift] = []
    properties = schema.get("properties", {})
    required = set(schema.get("required", []))

    for prop_name, prop_schema in properties.items():
        child_path = f"{path_prefix}{prop_name}"
        if prop_name not in response_body:
            if prop_name in required:
                findings.append(
                    SchemaDrift(
                        path=child_path,
                        drift_type="missing_field",
                        severity=DriftSeverity.ERROR,
                        detail=f"Required field '{prop_name}' is missing",
                    )
                )
        else:
            findings.extend(
                validate_response(
                    response_body[prop_name],
                    prop_schema,
                    spec,
                    path_prefix=f"{child_path}.",
                )
            )

    for key in response_body:
        if key not in properties:
            child_path = f"{path_prefix}{key}"
            findings.append(
                SchemaDrift(
                    path=child_path,
                    drift_type="new_field",
                    severity=DriftSeverity.WARNING,
                    detail=f"Unexpected field '{key}' not in schema",
                )
            )

    return findings


_ARRAY_VALIDATION_LIMIT = 10


def _validate_array(
    response_body: list,
    schema: dict,
    spec: dict,
    path_prefix: str,
) -> list[SchemaDrift]:
    if not response_body:
        return []
    items_schema = schema.get("items")
    if not items_schema:
        return []
    findings: list[SchemaDrift] = []
    for idx, item in enumerate(response_body[:_ARRAY_VALIDATION_LIMIT]):
        findings.extend(
            validate_response(
                item,
                items_schema,
                spec,
                path_prefix=f"{path_prefix}[{idx}].",
            )
        )
    return findings


def _validate_any_of(
    response_body: Any,
    schema: dict,
    spec: dict,
    path_prefix: str,
) -> list[SchemaDrift]:
    """Try each sub-schema in ``anyOf``/``oneOf``; pass if any matches."""
    sub_schemas = schema.get("anyOf") or schema.get("oneOf") or []
    for sub in sub_schemas:
        result = validate_response(response_body, sub, spec, path_prefix)
        if not any(f.severity == DriftSeverity.ERROR for f in result):
            return result
    if sub_schemas:
        return validate_response(response_body, sub_schemas[0], spec, path_prefix)
    return []
