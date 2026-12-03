---
name: commit
description: Create a safe Conventional Commit in the AI Legal Assistant repo. Stages files explicitly, never commits secrets or runtime data, and runs tests first. Use whenever the user asks to commit.
---

# Commit changes

1. `git status --short` and `git diff`: understand what changed.
2. Refuse to stage `.env`, `.env.*` (except `.env.example`), `data/uploads/`, `data/playbook.json`,
   `data/processed/`, `__pycache__/` and `.venv/`. If any are tracked, stop and tell the user.
3. Run `uv run pytest -q`. If it fails, report the failure and ask before committing anyway.
4. Stage files **by explicit path** (never `git add -A` or `git add .`).
5. Write the message in Conventional Commits form:
   - subject: `type(scope): imperative summary` ≤ 72 chars; types are feat, fix, chore, test, docs, refactor, perf
   - scope examples: `api`, `ui`, `agents`, `prompts`, `playbook`, `redlines`, `jobs`, `claude`
   - body: why the change was needed, wrapped as plain lines; no bullet spam
6. Commit. Never push or force-push unless the user explicitly asks in this conversation.
