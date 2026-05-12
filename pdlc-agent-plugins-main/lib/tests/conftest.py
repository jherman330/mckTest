"""Shared test configuration for repo-level lib tests."""

import sys
from pathlib import Path

_LIB_DIR = str(Path(__file__).resolve().parent.parent)
if _LIB_DIR not in sys.path:
    sys.path.insert(0, _LIB_DIR)
