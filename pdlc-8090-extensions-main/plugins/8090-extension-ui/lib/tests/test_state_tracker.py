#!/usr/bin/env python3
"""Tests for state_tracker module."""

import json
from pathlib import Path

import pytest

from state_tracker import OperationStateTracker, PullState, PushState

_PUSH_HAPPY_PATH = [
    s.value for s in PushState if s not in {PushState.COMPLETED, PushState.FAILED}
]
_PULL_HAPPY_PATH = [
    s.value for s in PullState if s not in {PullState.COMPLETED, PullState.FAILED}
]


def _walk_push_to_summarizing(tracker: OperationStateTracker) -> None:
    """Advance a push tracker through all states up to SUMMARIZING (pre-COMPLETED)."""
    for state in _PUSH_HAPPY_PATH[1:]:
        tracker.transition(state)


def _walk_pull_to_presenting(tracker: OperationStateTracker) -> None:
    """Advance a pull tracker through all states up to PRESENTING_SUMMARY (pre-COMPLETED)."""
    for state in _PULL_HAPPY_PATH[1:]:
        tracker.transition(state)


class TestStateTracker:
    def test_start_push_sets_preflight(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)

        tracker.start()

        assert tracker.current_state == PushState.PREFLIGHT.value
        assert tracker.state_history[-1]["state"] == PushState.PREFLIGHT.value

    def test_start_pull_sets_preflight(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="pull", state_dir=tmp_path)

        tracker.start()

        assert tracker.current_state == PullState.PREFLIGHT.value
        assert tracker.state_history[-1]["state"] == PullState.PREFLIGHT.value

    def test_transition_valid_push_state(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()

        tracker.transition(PushState.FETCHING_UPSTREAM.value)

        assert tracker.current_state == PushState.FETCHING_UPSTREAM.value

    def test_transition_invalid_state_raises(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()

        with pytest.raises(ValueError, match="Invalid state"):
            tracker.transition("NOT_A_REAL_STATE")

    def test_complete_transitions_to_completed(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()
        _walk_push_to_summarizing(tracker)

        tracker.complete()

        assert tracker.current_state == PushState.COMPLETED.value

    def test_complete_deletes_state_file(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()
        _walk_push_to_summarizing(tracker)

        assert tracker.state_file_path.exists()

        tracker.complete()

        assert not tracker.state_file_path.exists()

    def test_complete_persists_audit_record(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()
        _walk_push_to_summarizing(tracker)

        tracker.complete()

        audit_files = list(tmp_path.glob("*-push-completed.json"))
        assert len(audit_files) == 1
        data = json.loads(audit_files[0].read_text(encoding="utf-8"))
        assert data["final_state"] == "COMPLETED"
        assert data["operation_type"] == "push"

    def test_fail_sets_error_message(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()

        tracker.fail("boom")

        assert tracker.error == "boom"
        assert tracker.current_state == PushState.FAILED.value

    def test_fail_deletes_state_file(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()

        assert tracker.state_file_path.exists()

        tracker.fail("failure")

        assert not tracker.state_file_path.exists()

    def test_fail_persists_audit_record(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()

        tracker.fail("something broke")

        audit_files = list(tmp_path.glob("*-push-failed.json"))
        assert len(audit_files) == 1
        data = json.loads(audit_files[0].read_text(encoding="utf-8"))
        assert data["final_state"] == "FAILED"
        assert data["error"] == "something broke"

    def test_save_and_load_roundtrip(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(
            operation_type="push",
            work_order_number=42,
            state_dir=tmp_path,
        )
        tracker.start()
        tracker.transition(PushState.FETCHING_UPSTREAM.value)
        tracker.add_artifact("abc-123", "requirement", status="completed")

        loaded = OperationStateTracker.load(state_dir=tmp_path)

        assert loaded is not None
        assert loaded.operation_type == "push"
        assert loaded.current_state == PushState.FETCHING_UPSTREAM.value
        assert loaded.work_order_number == 42
        assert loaded.artifacts_processed == [
            {"id": "abc-123", "type": "requirement", "status": "completed"}
        ]
        assert loaded.state_history == tracker.state_history
        assert loaded.error is None

    def test_load_missing_file_returns_none(self, tmp_path: Path) -> None:
        loaded = OperationStateTracker.load(state_dir=tmp_path)

        assert loaded is None

    def test_load_corrupt_file_returns_none(self, tmp_path: Path) -> None:
        state_file_path = tmp_path / "8090-operation-state.json"
        state_file_path.write_text("{bad-json", encoding="utf-8")

        loaded = OperationStateTracker.load(state_dir=tmp_path)

        assert loaded is None

    def test_state_history_tracks_transitions(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()
        tracker.transition(PushState.FETCHING_UPSTREAM.value)
        tracker.transition(PushState.COMPUTING_CHANGESET.value)

        states = [entry["state"] for entry in tracker.state_history]

        assert states == [
            PushState.PREFLIGHT.value,
            PushState.FETCHING_UPSTREAM.value,
            PushState.COMPUTING_CHANGESET.value,
        ]

    def test_add_artifact(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()

        tracker.add_artifact("req-1", "requirement")

        assert tracker.artifacts_processed == [
            {"id": "req-1", "type": "requirement", "status": "pending"}
        ]

    def test_update_artifact_status(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()
        tracker.add_artifact("req-1", "requirement")

        result = tracker.update_artifact("req-1", "completed")

        assert result is True
        assert tracker.artifacts_processed[0]["status"] == "completed"

    def test_update_artifact_not_found_returns_false(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()

        result = tracker.update_artifact("nonexistent", "completed")

        assert result is False

    def test_is_terminal_completed(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()
        _walk_push_to_summarizing(tracker)

        tracker.complete()

        assert tracker.is_terminal is True

    def test_is_terminal_in_progress(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()
        tracker.transition(PushState.FETCHING_UPSTREAM.value)

        assert tracker.is_terminal is False

    def test_is_resumable(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()

        assert tracker.is_resumable is True


class TestTransitionOrdering:
    """Verify the state machine enforces sequencing."""

    def test_push_happy_path_forward_only(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()

        for state in _PUSH_HAPPY_PATH[1:]:
            tracker.transition(state)

        tracker.complete()
        assert tracker.current_state == "COMPLETED"

    def test_pull_happy_path_forward_only(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="pull", state_dir=tmp_path)
        tracker.start()

        for state in _PULL_HAPPY_PATH[1:]:
            tracker.transition(state)

        tracker.complete()
        assert tracker.current_state == "COMPLETED"

    def test_push_forward_skip_allowed(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()

        tracker.transition("PUSHING")
        assert tracker.current_state == "PUSHING"

    def test_pull_forward_skip_allowed(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="pull", state_dir=tmp_path)
        tracker.start()

        tracker.transition("LOADING_CONTEXT")
        assert tracker.current_state == "LOADING_CONTEXT"

    def test_push_backward_transition_raises(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()
        tracker.transition("FETCHING_UPSTREAM")
        tracker.transition("COMPUTING_CHANGESET")

        with pytest.raises(
            ValueError,
            match="Cannot transition from 'COMPUTING_CHANGESET' to 'PREFLIGHT'",
        ):
            tracker.transition("PREFLIGHT")

    def test_pull_backward_transition_raises(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="pull", state_dir=tmp_path)
        tracker.start()
        tracker.transition("DISPATCHING_SUBAGENT")
        tracker.transition("AWAITING_SUBAGENT")

        with pytest.raises(
            ValueError,
            match="Cannot transition from 'AWAITING_SUBAGENT' to 'PREFLIGHT'",
        ):
            tracker.transition("PREFLIGHT")

    @pytest.mark.parametrize(
        "state",
        [
            s.value
            for s in PushState
            if s not in {PushState.COMPLETED, PushState.FAILED}
        ],
    )
    def test_push_failed_reachable_from_any_non_terminal(
        self, tmp_path: Path, state: str
    ) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()
        for s in _PUSH_HAPPY_PATH[1:]:
            if s == state:
                break
            tracker.transition(s)

        tracker.fail("test failure")
        assert tracker.current_state == "FAILED"

    @pytest.mark.parametrize(
        "state",
        [
            s.value
            for s in PullState
            if s not in {PullState.COMPLETED, PullState.FAILED}
        ],
    )
    def test_pull_failed_reachable_from_any_non_terminal(
        self, tmp_path: Path, state: str
    ) -> None:
        tracker = OperationStateTracker(operation_type="pull", state_dir=tmp_path)
        tracker.start()
        for s in _PULL_HAPPY_PATH[1:]:
            if s == state:
                break
            tracker.transition(s)

        tracker.fail("test failure")
        assert tracker.current_state == "FAILED"

    def test_push_completed_cannot_transition(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()
        _walk_push_to_summarizing(tracker)
        tracker.complete()

        with pytest.raises(ValueError, match="Cannot transition"):
            tracker.transition("PREFLIGHT")

    def test_push_failed_cannot_transition(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="push", state_dir=tmp_path)
        tracker.start()
        tracker.fail("done")

        with pytest.raises(ValueError, match="Cannot transition"):
            tracker.transition("PREFLIGHT")

    def test_pull_completed_cannot_transition(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="pull", state_dir=tmp_path)
        tracker.start()
        _walk_pull_to_presenting(tracker)
        tracker.complete()

        with pytest.raises(ValueError, match="Cannot transition"):
            tracker.transition("PREFLIGHT")

    def test_pull_failed_cannot_transition(self, tmp_path: Path) -> None:
        tracker = OperationStateTracker(operation_type="pull", state_dir=tmp_path)
        tracker.start()
        tracker.fail("done")

        with pytest.raises(ValueError, match="Cannot transition"):
            tracker.transition("PREFLIGHT")
