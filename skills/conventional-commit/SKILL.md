---
name: conventional-commit
description: >
  Draft, validate, and run `git commit` using Conventional Commits (`type(scope): summary`) with a context-rich body describing context, the problem being solved, and the high-level approach + rationale. Use when asked to commit changes, write commit messages, or enforce Conventional Commits formatting.
---

# Conventional Commit

## Workflow

1. Inspect repo state
   - Run `git status --porcelain=v1 -b`
   - Review changes with `git diff` and (after staging) `git diff --cached`

2. Decide commit shape
   - Prefer 1 logical change per commit; if changes are mixed, propose splitting commits.
   - Choose `type`:
     - `feat`: user-facing feature
     - `fix`: bug fix
     - `docs`: documentation only
     - `refactor`: behavior-preserving code change
     - `chore`: maintenance (deps, tooling)
     - `test`: tests only
     - `perf`: performance improvement
     - `build`: build system/deps
     - `ci`: CI changes
     - `revert`: revert prior commit
   - Choose optional `scope` (short subsystem): `auth`, `api`, `sms`, `ui`, `store`, etc.
   - If breaking, use `!` in the header and add a `BREAKING CHANGE:` footer.

3. Stage safely
   - Stage intentionally (`git add -A` or selective paths).
   - Verify staged diff contains no secrets (tokens, credentials, `.env*`). If found, stop and remove them before committing.

4. Write a Conventional Commit message

**Header format**

- `type(scope): summary`
- Keep summary imperative and concise (aim for <= 72 chars): “add”, “fix”, “require”, “prevent”, “refactor”…

**Body requirements (always include)**

Include:

- Context (what changed around this)
- Problem (what you were trying to solve)
- Approach (high-level solution)
- Why (why this approach vs alternatives)

Keep it short, but make it understandable to someone scanning history later.

**Body template**

Context: <1–2 sentences>

Problem: <1–2 sentences>

Approach: <1–3 sentences>

Why: <1–2 sentences>

(Optional) Refs/footers:
- `Refs: ...`
- `Closes #...`
- `BREAKING CHANGE: ...`

5. Commit

- Prefer `git commit -m "<header>" -m "<body>"` so the workflow is non-interactive.
- Confirm success with `git status`.

## Examples

- `feat(auth): require password login`
- `fix(api): block unauthenticated entry access`
- `docs(readme): document sms webhook token`
