"""PreToolUse hook: block shell commands that would expose or commit secrets/runtime data.

Exit code 2 blocks the command and shows the message to Claude.
"""

import json
import re
import sys

BLOCKED = [
    (r"git\s+add\s+.*(\.env\b(?!\.example)|data/(uploads|processed|playbook\.json))",
     "Don't stage .env or runtime data (data/uploads, data/processed, data/playbook.json)."),
    (r"git\s+add\s+(-A|--all|\.)(\s|$)",
     "Stage files explicitly by path instead of 'git add -A' / 'git add .'."),
    (r"git\s+add\s+(-f|--force)\b",
     "Don't force-add ignored files."),
    (r"(cat|type|less|more|head|tail|Get-Content)\s+.*\.env\b(?!\.example)",
     "Don't print .env; it contains API keys."),
    (r"git\s+push\s+.*(--force|-f)\b",
     "Force-push needs explicit approval from the user."),
]


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0
    command = (payload.get("tool_input") or {}).get("command", "")
    for pattern, reason in BLOCKED:
        if re.search(pattern, command):
            print(f"Blocked by .claude/hooks/guard_secrets.py: {reason}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
