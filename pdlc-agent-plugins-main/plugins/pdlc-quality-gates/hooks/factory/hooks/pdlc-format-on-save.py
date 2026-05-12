#!/usr/bin/env python3
"""
PostToolUse hook: Auto-format files after Edit or Create.
Runs the project formatter on saved files matching configured extensions.

CUSTOMIZE: Adjust EXTENSIONS and the formatter command for your stack.
- TypeScript/JavaScript: npx prettier --write
- Python: ruff format
- Go: gofmt -w
- Rust: rustfmt
"""

import json
import os
import subprocess
import sys
from pathlib import Path

EXTENSIONS = {".ts", ".tsx", ".js", ".jsx", ".json", ".css", ".md"}
FORMATTER_CMD = ["npx", "prettier", "--write"]


def main():
    try:
        data = json.load(sys.stdin)
        file_path = data.get("tool_input", {}).get("file_path", "")
        if not file_path:
            sys.exit(0)

        resolved = Path(file_path).resolve()
        project_root = Path.cwd().resolve()
        if (
            not str(resolved).startswith(str(project_root) + "/")
            and resolved != project_root
        ):
            print(
                json.dumps({"error": f"Path {file_path} is outside project directory"})
            )
            sys.exit(0)

        _, ext = os.path.splitext(file_path)
        if ext not in EXTENSIONS:
            sys.exit(0)

        project_dir = os.environ.get("FACTORY_PROJECT_DIR", os.getcwd())
        result = subprocess.run(
            FORMATTER_CMD + ["--", file_path],
            cwd=project_dir,
            capture_output=True,
            timeout=10,
        )
        if result.returncode != 0:
            print(
                f"Formatter failed (exit {result.returncode}): {result.stderr}",
                file=sys.stderr,
            )
    except Exception as exc:
        print(f"[pdlc-format-on-save] {exc}", file=sys.stderr)

    sys.exit(0)


if __name__ == "__main__":
    main()
