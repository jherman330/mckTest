"""Tests for lib/check_blocked_sync.py — blocked-command list sync checker."""

import textwrap

import check_blocked_sync

_extract_patterns = check_blocked_sync._extract_patterns
main = check_blocked_sync.main

# Boilerplate that all test fixtures need so the mode/tier parity checks pass.
_MODE_BOILERPLATE = textwrap.dedent("""\
    TIER_NEVER = "never_allowed"
    TIER_BLOCKED = "blocked"
    MODE_STRICT = "strict"
    MODE_ADVISORY = "advisory"
    MODE_PERMISSIVE = "permissive"
    VALID_MODES = {MODE_STRICT, MODE_ADVISORY, MODE_PERMISSIVE}
    DEFAULT_MODE = MODE_STRICT
    def _resolve_mode():
        return MODE_STRICT
    def _decide_action(tier, mode):
        \"\"\"Map an enforcement tier + mode to a hook decision.

        Returns ``"deny"``, ``"ask"``, or ``None`` (allow silently).
        NEVER_ALLOWED is always denied regardless of mode.
        \"\"\"
        if tier == TIER_NEVER:
            return "deny"
        if mode == MODE_STRICT:
            return "deny"
        if mode == MODE_ADVISORY:
            return "ask"
        return None
    def decide_action(tier, mode):
        \"\"\"Map an enforcement tier + mode to a hook decision.

        Returns ``"deny"``, ``"ask"``, or ``None`` (allow silently).
        NEVER_ALLOWED is always denied regardless of mode.
        \"\"\"
        if tier == TIER_NEVER:
            return "deny"
        if mode == MODE_STRICT:
            return "deny"
        if mode == MODE_ADVISORY:
            return "ask"
        return None
""")


# ---------------------------------------------------------------------------
# _extract_patterns
# ---------------------------------------------------------------------------


class TestExtractPatterns:
    def test_plain_assign(self, tmp_path):
        src = tmp_path / "example.py"
        src.write_text(
            textwrap.dedent("""\
                NEVER_ALLOWED = [
                    ("git push --force", "dangerous"),
                    ("rm -rf /", "catastrophic"),
                ]
            """)
        )
        result = _extract_patterns(src, "NEVER_ALLOWED")
        assert result == ["git push --force", "rm -rf /"]

    def test_annotated_assign(self, tmp_path):
        src = tmp_path / "example.py"
        src.write_text(
            textwrap.dedent("""\
                BLOCKED_COMMANDS: list[tuple[str, str]] = [
                    ("git rebase -i", "interactive rebase"),
                ]
            """)
        )
        result = _extract_patterns(src, "BLOCKED_COMMANDS")
        assert result == ["git rebase -i"]

    def test_missing_variable_returns_empty(self, tmp_path):
        src = tmp_path / "example.py"
        src.write_text("OTHER = 42\n")
        assert _extract_patterns(src, "NEVER_ALLOWED") == []

    def test_empty_list(self, tmp_path):
        src = tmp_path / "example.py"
        src.write_text("NEVER_ALLOWED = []\n")
        assert _extract_patterns(src, "NEVER_ALLOWED") == []

    def test_non_tuple_elements_skipped(self, tmp_path):
        src = tmp_path / "example.py"
        src.write_text(
            textwrap.dedent("""\
                NEVER_ALLOWED = [
                    ("valid", "ok"),
                    "not-a-tuple",
                ]
            """)
        )
        result = _extract_patterns(src, "NEVER_ALLOWED")
        assert result == ["valid"]

    def test_results_are_sorted(self, tmp_path):
        src = tmp_path / "example.py"
        src.write_text(
            textwrap.dedent("""\
                NEVER_ALLOWED = [
                    ("zebra", "z"),
                    ("alpha", "a"),
                    ("middle", "m"),
                ]
            """)
        )
        result = _extract_patterns(src, "NEVER_ALLOWED")
        assert result == ["alpha", "middle", "zebra"]

    def test_tuple_with_non_constant_first_skipped(self, tmp_path):
        src = tmp_path / "example.py"
        src.write_text(
            textwrap.dedent("""\
                x = "dynamic"
                NEVER_ALLOWED = [
                    (x, "dynamic ref"),
                    ("literal", "ok"),
                ]
            """)
        )
        result = _extract_patterns(src, "NEVER_ALLOWED")
        assert result == ["literal"]

    def test_empty_tuple_skipped(self, tmp_path):
        src = tmp_path / "example.py"
        src.write_text(
            textwrap.dedent("""\
                NEVER_ALLOWED = [
                    (),
                    ("valid", "ok"),
                ]
            """)
        )
        result = _extract_patterns(src, "NEVER_ALLOWED")
        assert result == ["valid"]


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------


class TestMain:
    def test_in_sync(self, tmp_path, monkeypatch, capsys):
        lib_file = tmp_path / "hook_helpers.py"
        cursor_file = tmp_path / "cursor_variant.py"
        content = (
            textwrap.dedent("""\
            import re
            NEVER_ALLOWED = [
                ("git push --force", "dangerous"),
            ]
            BLOCKED_COMMANDS = [
                ("git stash drop", "risky"),
            ]
            SHELL_WRAPPERS = ["bash -c "]
            def _normalize(command):
                return " ".join(command.lower().split())
            def _check_list(command, patterns):
                for p, r in patterns:
                    if re.search(p, command):
                        return (p, r)
                return None
            for _ in range(3):
                pass
        """)
            + _MODE_BOILERPLATE
        )
        lib_file.write_text(content)
        cursor_file.write_text(content)

        monkeypatch.setattr(check_blocked_sync, "LIB_PATH", lib_file)
        monkeypatch.setattr(check_blocked_sync, "CURSOR_PATH", cursor_file)

        rc = main()
        assert rc == 0
        assert "OK" in capsys.readouterr().out

    def test_mismatch_detected(self, tmp_path, monkeypatch, capsys):
        lib_file = tmp_path / "hook_helpers.py"
        cursor_file = tmp_path / "cursor_variant.py"
        lib_file.write_text(
            textwrap.dedent("""\
                NEVER_ALLOWED = [
                    ("git push --force", "dangerous"),
                    ("extra-lib-only", "x"),
                ]
                BLOCKED_COMMANDS = []
            """)
        )
        cursor_file.write_text(
            textwrap.dedent("""\
                NEVER_ALLOWED = [
                    ("git push --force", "dangerous"),
                ]
                BLOCKED_COMMANDS = []
            """)
        )

        monkeypatch.setattr(check_blocked_sync, "LIB_PATH", lib_file)
        monkeypatch.setattr(check_blocked_sync, "CURSOR_PATH", cursor_file)

        rc = main()
        assert rc == 1
        out = capsys.readouterr().out
        assert "MISMATCH" in out
        assert "extra-lib-only" in out

    def test_mismatch_cursor_only(self, tmp_path, monkeypatch, capsys):
        lib_file = tmp_path / "hook_helpers.py"
        cursor_file = tmp_path / "cursor_variant.py"
        lib_file.write_text("NEVER_ALLOWED = []\nBLOCKED_COMMANDS = []\n")
        cursor_file.write_text(
            textwrap.dedent("""\
                NEVER_ALLOWED = [
                    ("cursor-only", "c"),
                ]
                BLOCKED_COMMANDS = []
            """)
        )

        monkeypatch.setattr(check_blocked_sync, "LIB_PATH", lib_file)
        monkeypatch.setattr(check_blocked_sync, "CURSOR_PATH", cursor_file)

        rc = main()
        assert rc == 1
        out = capsys.readouterr().out
        assert "cursor variant" in out
        assert "cursor-only" in out

    def test_both_empty(self, tmp_path, monkeypatch, capsys):
        lib_file = tmp_path / "hook_helpers.py"
        cursor_file = tmp_path / "cursor_variant.py"
        content = (
            textwrap.dedent("""\
            import re
            NEVER_ALLOWED = []
            BLOCKED_COMMANDS = []
            SHELL_WRAPPERS = []
            def _normalize(command):
                return " ".join(command.lower().split())
            def _check_list(command, patterns):
                if re.search("x", command):
                    pass
            for _ in range(3):
                pass
        """)
            + _MODE_BOILERPLATE
        )
        lib_file.write_text(content)
        cursor_file.write_text(content)

        monkeypatch.setattr(check_blocked_sync, "LIB_PATH", lib_file)
        monkeypatch.setattr(check_blocked_sync, "CURSOR_PATH", cursor_file)

        rc = main()
        assert rc == 0
        assert "OK" in capsys.readouterr().out

    def test_normalize_divergence_detected(self, tmp_path, monkeypatch, capsys):
        lib_file = tmp_path / "hook_helpers.py"
        cursor_file = tmp_path / "cursor_variant.py"
        base = textwrap.dedent("""\
            import re
            NEVER_ALLOWED = []
            BLOCKED_COMMANDS = []
            SHELL_WRAPPERS = []
            def _check_list(command, patterns):
                if re.search("x", command):
                    pass
            for _ in range(3):
                pass
        """)
        lib_file.write_text(
            base
            + textwrap.dedent("""\
            def _normalize(command):
                return " ".join(command.lower().split())
            """)
        )
        cursor_file.write_text(
            base
            + textwrap.dedent("""\
            def _normalize(command):
                return command.lower().strip()
            """)
        )

        monkeypatch.setattr(check_blocked_sync, "LIB_PATH", lib_file)
        monkeypatch.setattr(check_blocked_sync, "CURSOR_PATH", cursor_file)

        rc = main()
        assert rc == 1
        out = capsys.readouterr().out
        assert "_normalize" in out
        assert "MISMATCH" in out

    def test_normalize_missing_detected(self, tmp_path, monkeypatch, capsys):
        lib_file = tmp_path / "hook_helpers.py"
        cursor_file = tmp_path / "cursor_variant.py"
        base = textwrap.dedent("""\
            import re
            NEVER_ALLOWED = []
            BLOCKED_COMMANDS = []
            SHELL_WRAPPERS = []
            def _check_list(command, patterns):
                if re.search("x", command):
                    pass
            for _ in range(3):
                pass
        """)
        lib_file.write_text(
            base
            + textwrap.dedent("""\
            def _normalize(command):
                return " ".join(command.lower().split())
            """)
        )
        cursor_file.write_text(base)

        monkeypatch.setattr(check_blocked_sync, "LIB_PATH", lib_file)
        monkeypatch.setattr(check_blocked_sync, "CURSOR_PATH", cursor_file)

        rc = main()
        assert rc == 1
        out = capsys.readouterr().out
        assert "_normalize" in out

    def test_mismatch_in_both_vars(self, tmp_path, monkeypatch, capsys):
        lib_file = tmp_path / "hook_helpers.py"
        cursor_file = tmp_path / "cursor_variant.py"
        shared = (
            textwrap.dedent("""\
            import re
            SHELL_WRAPPERS = ["bash -c "]
            def _normalize(command):
                return " ".join(command.lower().split())
            def _check_list(command, patterns):
                if re.search("x", command):
                    pass
            for _ in range(3):
                pass
        """)
            + _MODE_BOILERPLATE
        )
        lib_file.write_text(
            'NEVER_ALLOWED = [("a", "1")]\nBLOCKED_COMMANDS = [("b", "2")]\n' + shared
        )
        cursor_file.write_text(
            'NEVER_ALLOWED = [("x", "1")]\nBLOCKED_COMMANDS = [("y", "2")]\n' + shared
        )

        monkeypatch.setattr(check_blocked_sync, "LIB_PATH", lib_file)
        monkeypatch.setattr(check_blocked_sync, "CURSOR_PATH", cursor_file)

        rc = main()
        assert rc == 1
        out = capsys.readouterr().out
        assert "MISMATCH in NEVER_ALLOWED" in out
        assert "MISMATCH in BLOCKED_COMMANDS" in out
