"""Tests for schema_validator module."""

from __future__ import annotations


from schema_validator import (
    DriftSeverity,
    SchemaDrift,
    ValidationReport,
    resolve_ref,
    validate_response,
)


SAMPLE_SPEC: dict = {
    "components": {
        "schemas": {
            "User": {
                "type": "object",
                "required": ["id", "name"],
                "properties": {
                    "id": {"type": "string"},
                    "name": {"type": "string"},
                    "email": {"type": "string"},
                },
            },
            "Wrapper": {
                "$ref": "#/components/schemas/User",
            },
            "Nested": {
                "type": "object",
                "properties": {
                    "inner": {"$ref": "#/components/schemas/DeepNested"},
                },
            },
            "DeepNested": {
                "type": "object",
                "required": ["value"],
                "properties": {
                    "value": {"type": "integer"},
                },
            },
        },
    },
}


class TestResolveRef:
    def test_resolves_simple_schema_ref(self):
        result = resolve_ref(SAMPLE_SPEC, "#/components/schemas/User")
        assert result["type"] == "object"
        assert "id" in result["properties"]

    def test_resolves_nested_ref(self):
        result = resolve_ref(SAMPLE_SPEC, "#/components/schemas/DeepNested")
        assert result["type"] == "object"
        assert "value" in result["properties"]

    def test_returns_empty_for_invalid_ref(self):
        assert resolve_ref(SAMPLE_SPEC, "no-hash-prefix") == {}
        assert resolve_ref(SAMPLE_SPEC, "") == {}

    def test_returns_empty_for_missing_path(self):
        assert resolve_ref(SAMPLE_SPEC, "#/components/schemas/DoesNotExist") == {}
        assert resolve_ref(SAMPLE_SPEC, "#/nonexistent/path") == {}


class TestValidateResponse:
    def test_all_fields_present_no_findings(self):
        schema = {
            "type": "object",
            "required": ["id", "name"],
            "properties": {
                "id": {"type": "string"},
                "name": {"type": "string"},
            },
        }
        findings = validate_response({"id": "1", "name": "Alice"}, schema, {})
        assert findings == []

    def test_new_field_warning(self):
        schema = {
            "type": "object",
            "properties": {"id": {"type": "string"}},
        }
        findings = validate_response({"id": "1", "extra": True}, schema, {})
        assert len(findings) == 1
        assert findings[0].drift_type == "new_field"
        assert findings[0].severity == DriftSeverity.WARNING

    def test_missing_required_field_error(self):
        schema = {
            "type": "object",
            "required": ["id", "name"],
            "properties": {
                "id": {"type": "string"},
                "name": {"type": "string"},
            },
        }
        findings = validate_response({"id": "1"}, schema, {})
        assert len(findings) == 1
        assert findings[0].drift_type == "missing_field"
        assert findings[0].severity == DriftSeverity.ERROR
        assert "name" in findings[0].path

    def test_missing_optional_field_no_error(self):
        schema = {
            "type": "object",
            "required": ["id"],
            "properties": {
                "id": {"type": "string"},
                "optional_field": {"type": "string"},
            },
        }
        findings = validate_response({"id": "1"}, schema, {})
        assert findings == []

    def test_type_mismatch_error(self):
        schema = {
            "type": "object",
            "required": ["value"],
            "properties": {"value": {"type": "string"}},
        }
        findings = validate_response({"value": 42}, schema, {})
        assert len(findings) == 1
        assert findings[0].drift_type == "type_mismatch"
        assert findings[0].severity == DriftSeverity.ERROR
        assert "string" in findings[0].expected
        assert "integer" in findings[0].actual

    def test_nullable_field_with_null_value(self):
        schema = {
            "type": "object",
            "required": ["value"],
            "properties": {"value": {"type": ["string", "null"]}},
        }
        findings = validate_response({"value": None}, schema, {})
        assert findings == []

    def test_nullable_via_openapi_30_property(self):
        schema = {
            "type": "object",
            "required": ["value"],
            "properties": {"value": {"type": "string", "nullable": True}},
        }
        findings = validate_response({"value": None}, schema, {})
        assert findings == []

    def test_nested_object_validation_path(self):
        schema = {
            "type": "object",
            "required": ["parent"],
            "properties": {
                "parent": {
                    "type": "object",
                    "required": ["child"],
                    "properties": {
                        "child": {"type": "string"},
                    },
                },
            },
        }
        findings = validate_response(
            {"parent": {"child": 123}},
            schema,
            {},
        )
        assert len(findings) == 1
        assert findings[0].path == "parent.child"
        assert findings[0].drift_type == "type_mismatch"

    def test_array_validates_first_element(self):
        schema = {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["id"],
                "properties": {"id": {"type": "string"}},
            },
        }
        findings = validate_response(
            [{"id": "ok"}, {"id": 99}],
            schema,
            {},
        )
        assert len(findings) == 1
        assert findings[0].path == "[1].id"
        assert findings[0].drift_type == "type_mismatch"

    def test_empty_array_no_findings(self):
        schema = {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["id"],
                "properties": {"id": {"type": "string"}},
            },
        }
        findings = validate_response([], schema, {})
        assert findings == []

    def test_ref_resolution_during_validation(self):
        schema = {"$ref": "#/components/schemas/User"}
        response = {"id": "1", "name": "Alice"}
        findings = validate_response(response, schema, SAMPLE_SPEC)
        assert findings == []

    def test_boolean_type_validation(self):
        schema = {
            "type": "object",
            "required": ["active"],
            "properties": {"active": {"type": "boolean"}},
        }
        findings = validate_response({"active": True}, schema, {})
        assert findings == []

        findings = validate_response({"active": "yes"}, schema, {})
        assert len(findings) == 1
        assert findings[0].drift_type == "type_mismatch"

    def test_integer_accepted_for_number_type(self):
        schema = {
            "type": "object",
            "required": ["count"],
            "properties": {"count": {"type": "number"}},
        }
        findings = validate_response({"count": 42}, schema, {})
        assert findings == []


class TestValidationReport:
    def test_has_errors_with_errors(self):
        report = ValidationReport(
            endpoint="test",
            findings=[
                SchemaDrift("x", "missing_field", DriftSeverity.ERROR, "missing"),
            ],
        )
        assert report.has_errors is True

    def test_has_errors_without_errors(self):
        report = ValidationReport(
            endpoint="test",
            findings=[
                SchemaDrift("x", "new_field", DriftSeverity.WARNING, "extra"),
            ],
        )
        assert report.has_errors is False

    def test_has_warnings(self):
        report = ValidationReport(
            endpoint="test",
            findings=[
                SchemaDrift("x", "new_field", DriftSeverity.WARNING, "extra"),
            ],
        )
        assert report.has_warnings is True

        empty = ValidationReport(endpoint="test")
        assert empty.has_warnings is False

    def test_counts(self):
        report = ValidationReport(
            endpoint="test",
            findings=[
                SchemaDrift("a", "missing_field", DriftSeverity.ERROR, ""),
                SchemaDrift("b", "type_mismatch", DriftSeverity.ERROR, ""),
                SchemaDrift("c", "new_field", DriftSeverity.WARNING, ""),
            ],
        )
        assert report.error_count == 2
        assert report.warning_count == 1

    def test_empty_report(self):
        report = ValidationReport(endpoint="empty")
        assert report.has_errors is False
        assert report.has_warnings is False
        assert report.error_count == 0
        assert report.warning_count == 0


class TestDriftSeverity:
    def test_enum_values(self):
        assert DriftSeverity.WARNING.value == "warning"
        assert DriftSeverity.ERROR.value == "error"

    def test_string_comparison(self):
        assert DriftSeverity.WARNING == "warning"
        assert DriftSeverity.ERROR == "error"
