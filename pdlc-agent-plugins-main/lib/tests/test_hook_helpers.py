"""Tests for lib/hook_helpers.py — shared hook script utilities."""

import io
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import hook_helpers  # noqa: E402

extract_command = hook_helpers.extract_command
check_blocked = hook_helpers.check_blocked
read_hook_input = hook_helpers.read_hook_input
HookInputError = hook_helpers.HookInputError
_normalize = hook_helpers._normalize
resolve_mode = hook_helpers.resolve_mode
decide_action = hook_helpers.decide_action
format_hook_response = hook_helpers.format_hook_response

TIER_NEVER = hook_helpers.TIER_NEVER
TIER_BLOCKED = hook_helpers.TIER_BLOCKED
MODE_STRICT = hook_helpers.MODE_STRICT
MODE_ADVISORY = hook_helpers.MODE_ADVISORY
MODE_PERMISSIVE = hook_helpers.MODE_PERMISSIVE


# ---------------------------------------------------------------------------
# _normalize
# ---------------------------------------------------------------------------


class TestNormalize:
    def test_tabs_produce_same_result_as_spaces(self):
        assert _normalize("git\tpush\torigin") == _normalize("git push origin")

    def test_mixed_tabs_and_spaces(self):
        assert _normalize("git\t push \t origin") == "git push origin"

    def test_leading_trailing_tabs(self):
        assert _normalize("\tgit push\t") == "git push"

    def test_multiple_consecutive_tabs(self):
        assert _normalize("git\t\t\tpush") == "git push"


# ---------------------------------------------------------------------------
# extract_command
# ---------------------------------------------------------------------------


class TestExtractCommand:
    def test_from_tool_input_command(self):
        data = {"tool_input": {"command": "git status"}}
        assert extract_command(data) == "git status"

    def test_from_tool_args_json_string(self):
        data = {"toolArgs": json.dumps({"command": "ls -la"})}
        assert extract_command(data) == "ls -la"

    def test_empty_data(self):
        assert extract_command({}) == ""

    def test_malformed_tool_args(self):
        data = {"toolArgs": "not-json"}
        assert extract_command(data) == ""

    def test_tool_input_takes_precedence(self):
        data = {
            "tool_input": {"command": "echo first"},
            "toolArgs": json.dumps({"command": "echo second"}),
        }
        assert extract_command(data) == "echo first"

    def test_tool_args_with_non_dict_json(self):
        data = {"toolArgs": json.dumps([1, 2, 3])}
        assert extract_command(data) == ""

    def test_tool_input_without_command_key(self):
        data = {"tool_input": {"other_field": "value"}}
        assert extract_command(data) == ""


# ---------------------------------------------------------------------------
# check_blocked — NEVER_ALLOWED (absolute) then BLOCKED (user-override)
# ---------------------------------------------------------------------------


class TestCheckBlocked:
    # --- NEVER_ALLOWED tier ---

    def test_force_push_is_absolutely_forbidden(self):
        result = check_blocked("git push --force origin feature")
        assert result is not None
        assert "ABSOLUTELY FORBIDDEN" in result[1]
        assert result[0] == "push --force"

    def test_force_push_short_flag_forbidden(self):
        result = check_blocked("git push -f origin feature")
        assert result is not None
        assert "ABSOLUTELY FORBIDDEN" in result[1]
        assert result[0] == "push -f"

    def test_force_with_lease_forbidden(self):
        result = check_blocked("git push --force-with-lease origin feature")
        assert result is not None
        assert "ABSOLUTELY FORBIDDEN" in result[1]

    def test_force_push_flag_after_refspec_forbidden(self):
        result = check_blocked("git push origin feature --force")
        assert result is not None
        assert result[0] == "push --force"
        assert result[2] == TIER_NEVER

    def test_force_with_lease_after_refspec_forbidden(self):
        result = check_blocked("git push origin feature --force-with-lease")
        assert result is not None
        assert result[0] == "push --force-with-lease"
        assert result[2] == TIER_NEVER

    def test_force_push_with_git_global_option_forbidden(self):
        result = check_blocked("git -C repo push origin feature --force")
        assert result is not None
        assert result[0] == "push --force"
        assert result[2] == TIER_NEVER

    def test_direct_push_to_main_with_extra_options_forbidden(self):
        result = check_blocked("git -C repo push origin main")
        assert result is not None
        assert result[0] == "push origin main"
        assert result[2] == TIER_NEVER

    def test_push_origin_main_forbidden(self):
        result = check_blocked("git push origin main")
        assert result is not None
        assert "ABSOLUTELY FORBIDDEN" in result[1]
        assert result[0] == "push origin main"

    def test_push_origin_master_forbidden(self):
        result = check_blocked("git push origin master")
        assert result is not None
        assert "ABSOLUTELY FORBIDDEN" in result[1]

    def test_gh_pr_merge_admin_caught_by_blocked_tier(self):
        """--admin is caught by the broader 'gh pr merge' blocked pattern."""
        result = check_blocked("gh pr merge 42 --admin")
        assert result is not None
        assert result[0] == "gh pr merge"

    def test_gh_repo_delete_forbidden(self):
        result = check_blocked("gh repo delete my-org/my-repo --yes")
        assert result is not None
        assert "ABSOLUTELY FORBIDDEN" in result[1]

    def test_never_allowed_takes_precedence_over_blocked(self):
        """Force push matches both NEVER_ALLOWED and BLOCKED; NEVER wins."""
        result = check_blocked("git push --force origin feature")
        assert result is not None
        assert "ABSOLUTELY FORBIDDEN" in result[1]

    def test_push_main_takes_precedence_over_git_push(self):
        result = check_blocked("git push origin main")
        assert result is not None
        assert "ABSOLUTELY FORBIDDEN" in result[1]
        assert "main" in result[1]

    # --- BLOCKED tier (user-override) ---

    def test_git_push_blocked_with_user_override_message(self):
        result = check_blocked("git push origin feature-branch")
        assert result is not None
        assert result[0] == "git push"
        assert "run the command yourself" in result[1]
        assert "ABSOLUTELY FORBIDDEN" not in result[1]

    def test_git_merge_blocked(self):
        result = check_blocked("git merge feature-branch")
        assert result is not None
        assert result[0] == "git merge"
        assert "run the command yourself" in result[1]

    def test_git_rebase_blocked(self):
        result = check_blocked("git rebase main")
        assert result is not None
        assert result[0] == "git rebase"
        assert "run the command yourself" in result[1]

    def test_git_reset_hard_blocked(self):
        result = check_blocked("git reset --hard HEAD~1")
        assert result is not None
        assert "run it yourself" in result[1]

    def test_gh_pr_merge_blocked(self):
        result = check_blocked("gh pr merge 42")
        assert result is not None
        assert result[0] == "gh pr merge"
        assert "run the command yourself" in result[1]
        assert "ABSOLUTELY FORBIDDEN" not in result[1]

    def test_gh_pr_close_blocked(self):
        result = check_blocked("gh pr close 42")
        assert result is not None
        assert result[0] == "gh pr close"

    def test_gh_release_delete_blocked(self):
        result = check_blocked("gh release delete v1.0.0")
        assert result is not None
        assert result[0] == "gh release delete"

    # --- Safe operations ---

    def test_safe_command_returns_none(self):
        assert check_blocked("git status") is None

    def test_safe_git_operations(self):
        assert check_blocked("git add .") is None
        assert check_blocked("git commit -m 'test'") is None
        assert check_blocked("git diff") is None
        assert check_blocked("git log") is None
        assert check_blocked("git fetch origin") is None
        assert check_blocked("git checkout feature-branch") is None

    def test_safe_gh_operations(self):
        assert check_blocked("gh pr list") is None
        assert check_blocked("gh pr view 42") is None
        assert check_blocked("gh pr create --title 'test'") is None
        assert check_blocked("gh issue list") is None
        assert check_blocked("gh pr checks 42") is None

    def test_safe_rm_not_blocked(self):
        assert check_blocked("rm -rf build/") is None

    def test_unrelated_command_not_blocked(self):
        assert check_blocked("echo hello world") is None

    # --- Destructive branch operations ---

    def test_git_branch_delete_short_flag(self):
        result = check_blocked("git branch -d feature-branch")
        assert result is not None
        assert result[0] == "git branch -d"

    def test_git_branch_force_delete(self):
        result = check_blocked("git branch -D feature-branch")
        assert result is not None
        assert result[0] == "git branch -d"

    def test_git_branch_delete_long_flag(self):
        result = check_blocked("git branch --delete feature-branch")
        assert result is not None
        assert result[0] == "git branch --delete"

    # --- Destructive filesystem ---

    def test_destructive_rm_blocked(self):
        result = check_blocked("rm -rf /")
        assert result is not None
        assert result[0] == "rm -rf /"

    def test_rm_rf_dot_blocked(self):
        result = check_blocked("rm -rf .")
        assert result is not None

    def test_rm_fr_slash_blocked(self):
        result = check_blocked("rm -fr /")
        assert result is not None
        assert "rm -fr /" in result[0]

    def test_rm_fr_tilde_blocked(self):
        result = check_blocked("rm -fr ~")
        assert result is not None

    def test_rm_fr_dot_blocked(self):
        result = check_blocked("rm -fr .")
        assert result is not None

    # --- Shell wrapper detection ---

    def test_never_allowed_inside_wrapper(self):
        result = check_blocked("bash -c 'git push --force origin main'")
        assert result is not None
        assert "ABSOLUTELY FORBIDDEN" in result[1]

    def test_blocked_inside_shell_wrapper(self):
        result = check_blocked("bash -c 'git push origin feature'")
        assert result is not None
        assert result[0] == "git push"

    def test_sh_c_wrapper(self):
        result = check_blocked("sh -c 'git push'")
        assert result is not None
        assert result[0] == "git push"

    def test_eval_wrapper(self):
        result = check_blocked("eval git merge main")
        assert result is not None
        assert result[0] == "git merge"

    def test_wrapper_only_inner_blocked(self):
        result = check_blocked("bash -c 'git stash drop'")
        assert result is not None
        assert result[0] == "git stash drop"

    def test_gh_inside_wrapper(self):
        result = check_blocked("bash -c 'gh pr merge 42'")
        assert result is not None
        assert result[0] == "gh pr merge"

    def test_zsh_c_wrapper(self):
        result = check_blocked("zsh -c 'git push origin feature'")
        assert result is not None
        assert result[0] == "git push"

    # --- Normalization (whitespace + case) ---

    def test_extra_whitespace_still_blocked(self):
        result = check_blocked("git  push  origin  feature")
        assert result is not None
        assert result[0] == "git push"

    def test_uppercase_still_blocked(self):
        result = check_blocked("GIT PUSH origin feature")
        assert result is not None
        assert result[0] == "git push"

    def test_mixed_case_force_push_forbidden(self):
        result = check_blocked("Git Push --Force origin main")
        assert result is not None
        assert "ABSOLUTELY FORBIDDEN" in result[1]

    def test_tabs_normalized(self):
        result = check_blocked("git\tpush\torigin\tfeature")
        assert result is not None
        assert result[0] == "git push"

    def test_leading_trailing_whitespace(self):
        result = check_blocked("  git push origin feature  ")
        assert result is not None
        assert result[0] == "git push"


# ---------------------------------------------------------------------------
# read_hook_input
# ---------------------------------------------------------------------------


class TestReadHookInput:
    def test_valid_json_input(self, monkeypatch):
        payload = {"tool_input": {"command": "ls"}}
        monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload)))
        result = read_hook_input()
        assert result == payload

    def test_invalid_json_raises_hook_input_error(self, monkeypatch):
        monkeypatch.setattr("sys.stdin", io.StringIO("not json"))
        with pytest.raises(HookInputError, match="could not be parsed"):
            read_hook_input()

    def test_empty_input_raises_hook_input_error(self, monkeypatch):
        monkeypatch.setattr("sys.stdin", io.StringIO(""))
        with pytest.raises(HookInputError, match="could not be parsed"):
            read_hook_input()


# ---------------------------------------------------------------------------
# check_blocked — multi-level wrapper peeling (up to 3 levels)
# ---------------------------------------------------------------------------


class TestMultiLevelWrapperPeeling:
    @pytest.mark.parametrize(
        "command,expected_pattern",
        [
            pytest.param(
                "bash -c 'sh -c \"git push --force\"'",
                "push --force",
                id="2-level-bash-sh",
            ),
            pytest.param(
                "sh -c 'bash -c \"git push origin feature\"'",
                "git push",
                id="2-level-sh-bash",
            ),
            pytest.param(
                "bash -c 'bash -c \"git merge main\"'",
                "git merge",
                id="2-level-bash-bash",
            ),
            pytest.param(
                "bash -c 'sh -c \"eval push --force\"'",
                "push --force",
                id="3-level-bash-sh-eval",
            ),
            pytest.param(
                "bash -c 'sh -c \"eval rm -rf /\"'",
                "rm -rf /",
                id="3-level-mixed-rm",
            ),
        ],
    )
    def test_nested_wrappers_detected(self, command, expected_pattern):
        result = check_blocked(command)
        assert result is not None, f"Expected blocked for: {command}"
        assert result[0] == expected_pattern
        assert "wrapper" in result[1]

    @pytest.mark.parametrize(
        "command,expected_pattern",
        [
            pytest.param(
                "env bash -c 'git push origin feature'",
                "git push",
                id="env-bash-c",
            ),
            pytest.param(
                "env sh -c 'git merge main'",
                "git merge",
                id="env-sh-c",
            ),
        ],
    )
    def test_env_wrapper_variant(self, command, expected_pattern):
        result = check_blocked(command)
        assert result is not None, f"Expected blocked for: {command}"
        assert result[0] == expected_pattern
        assert "wrapper" in result[1]

    @pytest.mark.parametrize(
        "command,expected_pattern",
        [
            pytest.param(
                "command bash -c 'git push origin feature'",
                "git push",
                id="command-bash-c",
            ),
            pytest.param(
                "command sh -c 'git rebase main'",
                "git rebase",
                id="command-sh-c",
            ),
        ],
    )
    def test_command_wrapper_variant(self, command, expected_pattern):
        result = check_blocked(command)
        assert result is not None, f"Expected blocked for: {command}"
        assert result[0] == expected_pattern
        assert "wrapper" in result[1]

    def test_2_level_never_allowed_inside_wrappers(self):
        """Tightly quoted: pattern only visible after peeling both wrappers."""
        result = check_blocked("bash -c 'sh -c \"git push --force\"'")
        assert result is not None
        assert "ABSOLUTELY FORBIDDEN" in result[1]
        assert "wrapper" in result[1]

    def test_safe_command_in_nested_wrapper_allowed(self):
        result = check_blocked("bash -c 'sh -c \"git status\"'")
        assert result is None


# ---------------------------------------------------------------------------
# check_blocked — tier reporting
# ---------------------------------------------------------------------------


class TestCheckBlockedTier:
    def test_never_allowed_returns_never_tier(self):
        result = check_blocked("git push --force origin feature")
        assert result is not None
        assert result[2] == TIER_NEVER

    def test_blocked_returns_blocked_tier(self):
        result = check_blocked("git push origin feature-branch")
        assert result is not None
        assert result[2] == TIER_BLOCKED

    def test_safe_command_returns_none(self):
        assert check_blocked("git status") is None

    def test_never_allowed_inside_wrapper_returns_never_tier(self):
        result = check_blocked("bash -c 'git push --force'")
        assert result is not None
        assert result[2] == TIER_NEVER

    def test_blocked_inside_wrapper_returns_blocked_tier(self):
        result = check_blocked("bash -c 'git push origin feature'")
        assert result is not None
        assert result[2] == TIER_BLOCKED

    def test_gh_repo_delete_is_never_tier(self):
        result = check_blocked("gh repo delete my-org/repo")
        assert result is not None
        assert result[2] == TIER_NEVER

    def test_gh_pr_merge_is_blocked_tier(self):
        result = check_blocked("gh pr merge 42")
        assert result is not None
        assert result[2] == TIER_BLOCKED

    def test_rm_rf_root_is_blocked_tier(self):
        result = check_blocked("rm -rf /")
        assert result is not None
        assert result[2] == TIER_BLOCKED

    def test_result_tuple_has_three_elements(self):
        result = check_blocked("git push origin feature")
        assert result is not None
        assert len(result) == 3
        pattern, reason, tier = result
        assert isinstance(pattern, str)
        assert isinstance(reason, str)
        assert tier in (TIER_NEVER, TIER_BLOCKED)


# ---------------------------------------------------------------------------
# resolve_mode
# ---------------------------------------------------------------------------


class TestResolveMode:
    def test_default_is_advisory(self, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        assert resolve_mode() == MODE_ADVISORY

    def test_env_var_advisory(self, monkeypatch):
        monkeypatch.setenv("PDLC_HOOK_MODE", "advisory")
        assert resolve_mode() == MODE_ADVISORY

    def test_env_var_permissive(self, monkeypatch):
        monkeypatch.setenv("PDLC_HOOK_MODE", "permissive")
        assert resolve_mode() == MODE_PERMISSIVE

    def test_env_var_strict(self, monkeypatch):
        monkeypatch.setenv("PDLC_HOOK_MODE", "strict")
        assert resolve_mode() == MODE_STRICT

    def test_env_var_case_insensitive(self, monkeypatch):
        monkeypatch.setenv("PDLC_HOOK_MODE", "ADVISORY")
        assert resolve_mode() == MODE_ADVISORY

    def test_env_var_with_whitespace(self, monkeypatch):
        monkeypatch.setenv("PDLC_HOOK_MODE", "  permissive  ")
        assert resolve_mode() == MODE_PERMISSIVE

    def test_invalid_env_var_falls_through(self, monkeypatch):
        monkeypatch.setenv("PDLC_HOOK_MODE", "bogus")
        assert resolve_mode() == MODE_ADVISORY

    def test_empty_env_var_falls_through(self, monkeypatch):
        monkeypatch.setenv("PDLC_HOOK_MODE", "")
        assert resolve_mode() == MODE_ADVISORY

    def test_config_file_advisory(self, tmp_path, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        config_dir = tmp_path / ".pdlc"
        config_dir.mkdir()
        (config_dir / "config.json").write_text(json.dumps({"hook_mode": "advisory"}))
        assert resolve_mode(config_search_paths=[str(tmp_path)]) == MODE_ADVISORY

    def test_config_file_permissive(self, tmp_path, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        config_dir = tmp_path / ".pdlc"
        config_dir.mkdir()
        (config_dir / "config.json").write_text(json.dumps({"hook_mode": "permissive"}))
        assert resolve_mode(config_search_paths=[str(tmp_path)]) == MODE_PERMISSIVE

    def test_config_file_invalid_mode_falls_through(self, tmp_path, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        config_dir = tmp_path / ".pdlc"
        config_dir.mkdir()
        (config_dir / "config.json").write_text(json.dumps({"hook_mode": "nope"}))
        assert resolve_mode(config_search_paths=[str(tmp_path)]) == MODE_ADVISORY

    def test_config_file_malformed_json(self, tmp_path, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        config_dir = tmp_path / ".pdlc"
        config_dir.mkdir()
        (config_dir / "config.json").write_text("not json")
        assert resolve_mode(config_search_paths=[str(tmp_path)]) == MODE_ADVISORY

    def test_config_file_missing(self, tmp_path, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        assert resolve_mode(config_search_paths=[str(tmp_path)]) == MODE_ADVISORY

    def test_env_var_overrides_config_file(self, tmp_path, monkeypatch):
        monkeypatch.setenv("PDLC_HOOK_MODE", "strict")
        config_dir = tmp_path / ".pdlc"
        config_dir.mkdir()
        (config_dir / "config.json").write_text(json.dumps({"hook_mode": "permissive"}))
        assert resolve_mode(config_search_paths=[str(tmp_path)]) == MODE_STRICT

    def test_first_valid_config_wins(self, tmp_path, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        proj = tmp_path / "project"
        proj.mkdir()
        (proj / ".pdlc").mkdir()
        (proj / ".pdlc" / "config.json").write_text(
            json.dumps({"hook_mode": "advisory"})
        )
        user = tmp_path / "user"
        user.mkdir()
        (user / ".pdlc").mkdir()
        (user / ".pdlc" / "config.json").write_text(
            json.dumps({"hook_mode": "permissive"})
        )
        assert resolve_mode(config_search_paths=[str(proj), str(user)]) == MODE_ADVISORY

    def test_harness_permission_mode_auto_high(self, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        assert (
            resolve_mode(hook_input={"permission_mode": "auto-high"}) == MODE_PERMISSIVE
        )

    def test_harness_permission_mode_auto_medium(self, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        assert (
            resolve_mode(hook_input={"permission_mode": "auto-medium"}) == MODE_ADVISORY
        )

    def test_harness_permission_mode_auto_low(self, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        assert resolve_mode(hook_input={"permission_mode": "auto-low"}) == MODE_STRICT

    def test_harness_permission_mode_spec(self, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        assert resolve_mode(hook_input={"permission_mode": "spec"}) == MODE_STRICT

    def test_harness_permission_mode_off(self, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        assert resolve_mode(hook_input={"permission_mode": "off"}) == MODE_PERMISSIVE

    def test_harness_unknown_permission_mode_falls_through(self, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        assert (
            resolve_mode(hook_input={"permission_mode": "future-value"})
            == MODE_ADVISORY
        )

    def test_env_var_overrides_harness_permission_mode(self, monkeypatch):
        monkeypatch.setenv("PDLC_HOOK_MODE", "strict")
        assert resolve_mode(hook_input={"permission_mode": "auto-high"}) == MODE_STRICT

    def test_harness_mode_checked_before_config_file(self, tmp_path, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        config_dir = tmp_path / ".pdlc"
        config_dir.mkdir()
        (config_dir / "config.json").write_text(json.dumps({"hook_mode": "strict"}))
        assert (
            resolve_mode(
                hook_input={"permission_mode": "auto-high"},
                config_search_paths=[str(tmp_path)],
            )
            == MODE_PERMISSIVE
        )

    def test_config_file_not_a_dict(self, tmp_path, monkeypatch):
        monkeypatch.delenv("PDLC_HOOK_MODE", raising=False)
        config_dir = tmp_path / ".pdlc"
        config_dir.mkdir()
        (config_dir / "config.json").write_text(json.dumps(["not", "a", "dict"]))
        assert resolve_mode(config_search_paths=[str(tmp_path)]) == MODE_ADVISORY


# ---------------------------------------------------------------------------
# decide_action
# ---------------------------------------------------------------------------


class TestDecideAction:
    def test_never_strict_denies(self):
        assert decide_action(TIER_NEVER, MODE_STRICT) == "deny"

    def test_never_advisory_denies(self):
        assert decide_action(TIER_NEVER, MODE_ADVISORY) == "deny"

    def test_never_permissive_denies(self):
        assert decide_action(TIER_NEVER, MODE_PERMISSIVE) == "deny"

    def test_blocked_strict_denies(self):
        assert decide_action(TIER_BLOCKED, MODE_STRICT) == "deny"

    def test_blocked_advisory_asks(self):
        assert decide_action(TIER_BLOCKED, MODE_ADVISORY) == "ask"

    def test_blocked_permissive_allows(self):
        assert decide_action(TIER_BLOCKED, MODE_PERMISSIVE) is None


# ---------------------------------------------------------------------------
# format_hook_response — Cursor, Copilot, Factory
# ---------------------------------------------------------------------------


class TestFormatHookResponse:
    def test_cursor_deny(self):
        resp = format_hook_response("cursor", "deny", "bad command")
        assert resp["permission"] == "deny"
        assert resp["agentMessage"] == "bad command"
        assert "userMessage" not in resp

    def test_cursor_ask(self):
        resp = format_hook_response("cursor", "ask", "risky command")
        assert resp["permission"] == "ask"
        assert resp["userMessage"] == "risky command"
        assert resp["agentMessage"] == "risky command"

    def test_cursor_allow(self):
        resp = format_hook_response("cursor", "allow", "ok")
        assert resp["permission"] == "allow"
        assert resp["agentMessage"] == "ok"
        assert "userMessage" not in resp

    def test_copilot_deny(self):
        resp = format_hook_response("copilot", "deny", "blocked")
        assert resp["permissionDecision"] == "deny"
        assert resp["permissionDecisionReason"] == "blocked"

    def test_copilot_ask(self):
        resp = format_hook_response("copilot", "ask", "risky")
        assert resp["permissionDecision"] == "ask"
        assert resp["permissionDecisionReason"] == "risky"

    def test_factory_deny(self):
        resp = format_hook_response("factory", "deny", "nope")
        assert resp["hookSpecificOutput"]["permissionDecision"] == "deny"
        assert resp["hookSpecificOutput"]["permissionDecisionReason"] == "nope"

    def test_factory_ask(self):
        resp = format_hook_response("factory", "ask", "check this")
        assert resp["hookSpecificOutput"]["permissionDecision"] == "ask"
        assert resp["hookSpecificOutput"]["permissionDecisionReason"] == "check this"
