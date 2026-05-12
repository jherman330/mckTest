"""Operation state tracker for 8090 pull/push workflows.

Tracks operation progress in a JSON state file to support resume and audit use cases.
"""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

DEFAULT_WORK_DIR = Path(".agents/work/")
"""Default directory for agent working files (state, snapshots, receipts).

Relative to the process working directory — callers that run from a
non-project-root cwd should pass an explicit path instead.
"""


class PushState(str, Enum):
    """Valid states for push operations."""

    PREFLIGHT = "PREFLIGHT"
    FETCHING_UPSTREAM = "FETCHING_UPSTREAM"
    COMPUTING_CHANGESET = "COMPUTING_CHANGESET"
    GENERATING_DRIFT = "GENERATING_DRIFT"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    SNAPSHOTTING = "SNAPSHOTTING"
    PUSHING = "PUSHING"
    SUMMARIZING = "SUMMARIZING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class PullState(str, Enum):
    """Valid states for pull operations."""

    PREFLIGHT = "PREFLIGHT"
    DISPATCHING_SUBAGENT = "DISPATCHING_SUBAGENT"
    AWAITING_SUBAGENT = "AWAITING_SUBAGENT"
    LOADING_CONTEXT = "LOADING_CONTEXT"
    PRESENTING_SUMMARY = "PRESENTING_SUMMARY"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


@dataclass(frozen=True)
class _StateHistoryEntry:
    """Represents one state transition timestamp."""

    state: str
    entered_at: str


@dataclass(frozen=True)
class _ArtifactEntry:
    """Represents one tracked artifact in an operation."""

    id: str
    type: str
    status: str


def _build_forward_transitions(states: list[str]) -> dict[str, set[str]]:
    """Build a transition table allowing forward-only jumps.

    Each non-terminal state may advance to any later state or to FAILED.
    Terminal states (COMPLETED, FAILED) have no successors.
    """
    transitions: dict[str, set[str]] = {}
    for i, state in enumerate(states):
        if state in {"COMPLETED", "FAILED"}:
            transitions[state] = set()
        else:
            transitions[state] = set(states[i + 1 :]) | {"FAILED"}
    return transitions


_PUSH_ORDER = [s.value for s in PushState]
_PULL_ORDER = [s.value for s in PullState]

_PUSH_TRANSITIONS: dict[str, set[str]] = _build_forward_transitions(_PUSH_ORDER)
_PULL_TRANSITIONS: dict[str, set[str]] = _build_forward_transitions(_PULL_ORDER)


class OperationStateTracker:
    """State tracker for 8090 pull/push operations.

    Args:
        operation_type: Operation kind. Must be ``"push"`` or ``"pull"``.
        work_order_number: Optional work order number for audit context.
        state_dir: Directory where the state file is persisted.

    Raises:
        ValueError: If ``operation_type`` is not ``"push"`` or ``"pull"``.
    """

    STATE_FILE_NAME = "8090-operation-state.json"

    def __init__(
        self,
        operation_type: str,
        work_order_number: int | None = None,
        state_dir: Path | None = None,
    ) -> None:
        if operation_type not in {"push", "pull"}:
            raise ValueError("operation_type must be 'push' or 'pull'")

        self.operation_type = operation_type
        self.work_order_number = work_order_number
        self.state_dir = state_dir or DEFAULT_WORK_DIR

        self.current_state = self._valid_states()[0]
        self.state_history: list[dict[str, str]] = []
        self.artifacts_processed: list[dict[str, str]] = []
        self.error: str | None = None

    @property
    def state_file_path(self) -> Path:
        """Return absolute location of the persisted state file."""
        return self.state_dir / self.STATE_FILE_NAME

    @property
    def is_terminal(self) -> bool:
        """Whether the current state is terminal."""
        return self.current_state in {"COMPLETED", "FAILED"}

    @property
    def is_resumable(self) -> bool:
        """Whether operation can be resumed from disk state."""
        return self.state_file_path.exists() and not self.is_terminal

    def start(self) -> None:
        """Start a new operation at the preflight state."""
        self.current_state = self._valid_states()[0]
        self._record_state(self.current_state)
        self.save()

    def transition(self, new_state: str) -> None:
        """Move to a new state and persist.

        Args:
            new_state: Target state name.

        Raises:
            ValueError: If ``new_state`` is invalid for the operation type
                or violates the allowed transition order.
        """
        if new_state not in self._valid_states():
            raise ValueError(
                f"Invalid state '{new_state}' for operation '{self.operation_type}'"
            )

        transitions = self._get_transitions()
        allowed = transitions.get(self.current_state, set())
        if new_state not in allowed:
            raise ValueError(
                f"Cannot transition from '{self.current_state}' to '{new_state}'; "
                f"allowed: {sorted(allowed)}"
            )

        self.current_state = new_state
        self._record_state(new_state)
        self.save()

    def complete(self) -> None:
        """Transition to completed, persist audit record, and remove state file."""
        states = PushState if self.operation_type == "push" else PullState
        self.transition(states.COMPLETED.value)
        self._persist_audit_record("completed")
        self._cleanup_state_file()

    def fail(self, error_message: str) -> None:
        """Transition to failed with error details, persist audit record, and remove state file.

        Args:
            error_message: Human-readable failure reason.
        """
        self.error = error_message
        states = PushState if self.operation_type == "push" else PullState
        self.transition(states.FAILED.value)
        self._persist_audit_record("failed")
        self._cleanup_state_file()

    def add_artifact(
        self, artifact_id: str, artifact_type: str, status: str = "pending"
    ) -> None:
        """Track a new artifact in the operation and persist state."""
        entry = _ArtifactEntry(id=artifact_id, type=artifact_type, status=status)
        self.artifacts_processed.append(asdict(entry))
        self.save()

    def update_artifact(self, artifact_id: str, status: str) -> bool:
        """Update status for a tracked artifact and persist state.

        Returns:
            ``True`` if the artifact was found and updated, ``False`` otherwise.
        """
        for artifact in self.artifacts_processed:
            if artifact.get("id") == artifact_id:
                artifact["status"] = status
                self.save()
                return True
        logger.warning("Artifact %s not found in tracked artifacts", artifact_id)
        return False

    def save(self) -> None:
        """Persist current state tracker snapshot to JSON."""
        self.state_dir.mkdir(parents=True, exist_ok=True)

        payload = {
            "operation_type": self.operation_type,
            "current_state": self.current_state,
            "work_order_number": self.work_order_number,
            "timestamp": _iso_now(),
            "artifacts_processed": self.artifacts_processed,
            "error": self.error,
            "state_history": self.state_history,
        }
        tmp = self.state_file_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        tmp.replace(self.state_file_path)

    @classmethod
    def load(cls, state_dir: Path | None = None) -> OperationStateTracker | None:
        """Load a persisted state tracker if available.

        Args:
            state_dir: Directory containing the state file.

        Returns:
            Reconstructed ``OperationStateTracker`` or ``None`` if file is
            missing/corrupt.
        """
        resolved_state_dir = state_dir or DEFAULT_WORK_DIR
        state_file_path = resolved_state_dir / cls.STATE_FILE_NAME
        if not state_file_path.exists():
            return None

        try:
            data = json.loads(state_file_path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return None

            tracker = cls(
                operation_type=str(data["operation_type"]),
                work_order_number=data.get("work_order_number"),
                state_dir=resolved_state_dir,
            )

            current_state = str(data["current_state"])
            if current_state not in tracker._valid_states():
                return None

            tracker.current_state = current_state
            tracker.state_history = _normalize_entries(
                data.get("state_history"),
                ("state", "entered_at"),
            )
            tracker.artifacts_processed = _normalize_entries(
                data.get("artifacts_processed"),
                ("id", "type", "status"),
            )

            error = data.get("error")
            tracker.error = str(error) if error is not None else None
            return tracker
        except (json.JSONDecodeError, OSError, KeyError, TypeError, ValueError):
            return None

    def _valid_states(self) -> list[str]:
        """Return valid states for the current operation type."""
        enum_type: type[PushState] | type[PullState]
        enum_type = PushState if self.operation_type == "push" else PullState
        return [state.value for state in enum_type]

    def _get_transitions(self) -> dict[str, set[str]]:
        """Return allowed state transitions for the current operation type."""
        return _PUSH_TRANSITIONS if self.operation_type == "push" else _PULL_TRANSITIONS

    def _record_state(self, state_name: str) -> None:
        """Append a state transition to history."""
        self.state_history.append(
            asdict(_StateHistoryEntry(state=state_name, entered_at=_iso_now()))
        )

    def _persist_audit_record(self, status: str) -> None:
        """Write a final audit JSON file before deleting the active state file."""
        self.state_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        filename = f"{ts}-{self.operation_type}-{status}.json"
        audit_path = self.state_dir / filename
        payload = {
            "operation_type": self.operation_type,
            "final_state": self.current_state,
            "work_order_number": self.work_order_number,
            "completed_at": _iso_now(),
            "artifacts_processed": self.artifacts_processed,
            "error": self.error,
            "state_history": self.state_history,
        }
        audit_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def _cleanup_state_file(self) -> None:
        """Delete state file if it exists."""
        if self.state_file_path.exists():
            self.state_file_path.unlink()


def _normalize_entries(raw: Any, keys: tuple[str, ...]) -> list[dict[str, str]]:
    """Validate and normalize list-of-dict payloads from JSON.

    Args:
        raw: JSON-loaded value.
        keys: Required keys each item must contain.

    Returns:
        Normalized list with string values.

    Raises:
        ValueError: If data shape does not match expected structure.
    """
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ValueError("Entry payload must be a list")

    normalized: list[dict[str, str]] = []
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError("Entry payload item must be a dict")
        normalized.append({key: str(item.get(key, "")) for key in keys})
    return normalized


def _iso_now() -> str:
    """Return current UTC timestamp in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()
