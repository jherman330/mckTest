#!/usr/bin/env python3
"""Verify blocked-command lists and mode logic are in sync between hook_helpers.py and the Cursor variant."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

LIB_PATH = REPO_ROOT / "lib" / "hook_helpers.py"
CURSOR_PATH = (
    REPO_ROOT
    / "plugins"
    / "pdlc-quality-gates"
    / "hooks"
    / "cursor"
    / "hooks"
    / "pdlc-block-unsafe-git.py"
)


def _find_list_variable(filepath: Path, var_name: str) -> ast.List | None:
    """Find an ``ast.List`` node assigned to *var_name* in *filepath*."""
    tree = ast.parse(filepath.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        name: str | None = None
        value = None
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == var_name:
                    name = target.id
                    value = node.value
        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name) and node.target.id == var_name:
                name = node.target.id
                value = node.value

        if name == var_name and isinstance(value, ast.List):
            return value
    return None


def _extract_patterns(filepath: Path, var_name: str) -> list[str]:
    list_node = _find_list_variable(filepath, var_name)
    if list_node is None:
        return []
    return sorted(
        str(elt.elts[0].value)
        for elt in list_node.elts
        if isinstance(elt, ast.Tuple)
        and len(elt.elts) >= 1
        and isinstance(elt.elts[0], ast.Constant)
    )


def _extract_function_ast(filepath: Path, func_name: str) -> str | None:
    """Return a normalised AST dump of the *body* of *func_name*, or ``None``.

    Only the body is compared so that type-annotation differences between
    the typed ``hook_helpers.py`` and the untyped Cursor hook are ignored.
    """
    tree = ast.parse(filepath.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == func_name:
            return ast.dump(
                ast.Module(body=node.body, type_ignores=[]),
                annotate_fields=True,
            )
    return None


def _extract_string_list(filepath: Path, var_name: str) -> list[str]:
    """Extract a simple list-of-strings variable (e.g. SHELL_WRAPPERS)."""
    list_node = _find_list_variable(filepath, var_name)
    if list_node is None:
        return []
    return sorted(
        str(elt.value) for elt in list_node.elts if isinstance(elt, ast.Constant)
    )


def _extract_string_constant(filepath: Path, var_name: str) -> str | None:
    """Extract a string assignment, resolving simple constant references."""
    tree = ast.parse(filepath.read_text(encoding="utf-8"))
    constants: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if (
                    isinstance(target, ast.Name)
                    and isinstance(node.value, ast.Constant)
                    and isinstance(node.value.value, str)
                ):
                    constants[target.id] = node.value.value
        elif isinstance(node, ast.AnnAssign):
            if (
                isinstance(node.target, ast.Name)
                and node.value is not None
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str)
            ):
                constants[node.target.id] = node.value.value

    for node in ast.walk(tree):
        target_name = None
        value = None
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == var_name:
                    target_name = target.id
                    value = node.value
        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name) and node.target.id == var_name:
                target_name = node.target.id
                value = node.value

        if target_name == var_name:
            if isinstance(value, ast.Constant) and isinstance(value.value, str):
                return value.value
            if isinstance(value, ast.Name):
                return constants.get(value.id)
    return constants.get(var_name)


def _extract_string_set(filepath: Path, var_name: str) -> set[str] | None:
    """Extract a set-of-strings variable, resolving simple constant references."""
    tree = ast.parse(filepath.read_text(encoding="utf-8"))
    constants: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if (
                    isinstance(target, ast.Name)
                    and isinstance(node.value, ast.Constant)
                    and isinstance(node.value.value, str)
                ):
                    constants[target.id] = node.value.value
        elif isinstance(node, ast.AnnAssign):
            if (
                isinstance(node.target, ast.Name)
                and node.value is not None
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str)
            ):
                constants[node.target.id] = node.value.value

    for node in ast.walk(tree):
        target_name = None
        value = None
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == var_name:
                    target_name = target.id
                    value = node.value
        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name) and node.target.id == var_name:
                target_name = node.target.id
                value = node.value
        if target_name == var_name and isinstance(value, ast.Set):
            result: set[str] = set()
            for elt in value.elts:
                if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                    result.add(elt.value)
                elif isinstance(elt, ast.Name) and elt.id in constants:
                    result.add(constants[elt.id])
            return result
    return None


def _has_function(filepath: Path, func_name: str) -> bool:
    """Check whether *func_name* is defined in *filepath*."""
    tree = ast.parse(filepath.read_text(encoding="utf-8"))
    return any(
        isinstance(node, ast.FunctionDef) and node.name == func_name
        for node in ast.walk(tree)
    )


def main() -> int:
    ok = True

    for var in ("NEVER_ALLOWED", "BLOCKED_COMMANDS"):
        lib_patterns = _extract_patterns(LIB_PATH, var)
        cursor_patterns = _extract_patterns(CURSOR_PATH, var)

        if lib_patterns != cursor_patterns:
            ok = False
            lib_only = set(lib_patterns) - set(cursor_patterns)
            cursor_only = set(cursor_patterns) - set(lib_patterns)
            print(f"MISMATCH in {var}:")
            if lib_only:
                print(f"  Only in hook_helpers.py: {sorted(lib_only)}")
            if cursor_only:
                print(f"  Only in cursor variant:  {sorted(cursor_only)}")

    lib_wrappers = _extract_string_list(LIB_PATH, "SHELL_WRAPPERS")
    cursor_wrappers = _extract_string_list(CURSOR_PATH, "SHELL_WRAPPERS")
    if lib_wrappers != cursor_wrappers:
        ok = False
        print("MISMATCH in SHELL_WRAPPERS:")
        print(f"  lib:    {lib_wrappers}")
        print(f"  cursor: {cursor_wrappers}")

    lib_normalize = _extract_function_ast(LIB_PATH, "_normalize")
    cursor_normalize = _extract_function_ast(CURSOR_PATH, "_normalize")
    if lib_normalize is None or cursor_normalize is None:
        ok = False
        print("MISMATCH: _normalize function missing from one or both files")
    elif lib_normalize != cursor_normalize:
        ok = False
        print(
            "MISMATCH: _normalize function body differs between hook_helpers and Cursor hook"
        )

    cursor_tree = ast.parse(CURSOR_PATH.read_text(encoding="utf-8"))

    has_re_search = any(
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "search"
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "re"
        for node in ast.walk(cursor_tree)
    )
    if not has_re_search:
        ok = False
        print("MISMATCH: Cursor _check_list uses substring match, not re.search")

    has_range_3 = any(
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "range"
        and len(node.args) == 1
        and isinstance(node.args[0], ast.Constant)
        and node.args[0].value == 3
        for node in ast.walk(cursor_tree)
    )
    if not has_range_3:
        ok = False
        print("MISMATCH: Cursor wrapper peeling depth is not 3")

    # --- Mode / tier constant parity ---
    for const in (
        "TIER_NEVER",
        "TIER_BLOCKED",
        "MODE_STRICT",
        "MODE_ADVISORY",
        "MODE_PERMISSIVE",
    ):
        lib_val = _extract_string_constant(LIB_PATH, const)
        cursor_val = _extract_string_constant(CURSOR_PATH, const)
        if lib_val is None or cursor_val is None:
            ok = False
            print(f"MISMATCH: {const} missing from one or both files")
        elif lib_val != cursor_val:
            ok = False
            print(f"MISMATCH: {const} differs — lib={lib_val!r}, cursor={cursor_val!r}")

    # DEFAULT_MODE is assigned as a variable reference (DEFAULT_MODE = MODE_STRICT),
    # so check that the assignment target exists in both files.
    for filepath, label in [(LIB_PATH, "hook_helpers"), (CURSOR_PATH, "Cursor")]:
        tree = ast.parse(filepath.read_text(encoding="utf-8"))
        found = any(
            isinstance(node, ast.Assign)
            and any(
                isinstance(t, ast.Name) and t.id == "DEFAULT_MODE" for t in node.targets
            )
            for node in ast.walk(tree)
        )
        if not found:
            ok = False
            print(f"MISMATCH: DEFAULT_MODE missing from {label}")

    lib_modes = _extract_string_set(LIB_PATH, "VALID_MODES")
    cursor_modes = _extract_string_set(CURSOR_PATH, "VALID_MODES")
    if lib_modes is None or cursor_modes is None:
        ok = False
        print("MISMATCH: VALID_MODES missing from one or both files")
    elif lib_modes != cursor_modes:
        ok = False
        print(
            f"MISMATCH: VALID_MODES differs — lib={lib_modes!r}, cursor={cursor_modes!r}"
        )

    # --- Mode functions exist in Cursor variant ---
    for func in ("_resolve_mode", "_decide_action"):
        if not _has_function(CURSOR_PATH, func):
            ok = False
            print(f"MISMATCH: {func} function missing from Cursor variant")

    lib_decide = _extract_function_ast(LIB_PATH, "decide_action")
    cursor_decide = _extract_function_ast(CURSOR_PATH, "_decide_action")
    if lib_decide is None or cursor_decide is None:
        ok = False
        print("MISMATCH: decide_action / _decide_action missing from one or both files")
    elif lib_decide != cursor_decide:
        ok = False
        print(
            "MISMATCH: decide_action body differs between hook_helpers and Cursor hook"
        )

    if ok:
        print(
            "OK: Blocked-command lists, matching algorithm, and mode logic are in sync"
        )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
