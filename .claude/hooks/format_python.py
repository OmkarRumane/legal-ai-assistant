"""PostToolUse hook: run ruff format + safe autofixes on any Python file Claude edits.

Never fails the edit: if uv/ruff is missing it silently does nothing.
"""

import json
import subprocess
import sys


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0
    path = (payload.get("tool_input") or {}).get("file_path", "")
    if not path.endswith(".py"):
        return 0
    for args in (["ruff", "format", path], ["ruff", "check", "--fix", "--quiet", path]):
        try:
            subprocess.run(["uv", "run", "--quiet", *args], timeout=60,
                           capture_output=True, check=False)
        except Exception:
            return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
