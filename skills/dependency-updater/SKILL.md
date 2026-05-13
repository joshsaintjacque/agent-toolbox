---
name: dependency-updater
description: Safely update a project's dependencies one dependency at a time. Use when asked to bump dependencies, refresh lockfiles, address vulnerability alerts, or modernize package versions while keeping each update isolated, running the full test/spec suite before each commit, and committing each passing update separately with Conventional Commits (typically chore(deps)).
---

# Dependency Updater

## Goal

Update dependencies with minimal risk by doing:
1) Patch updates first
2) Minor updates within current majors
3) Major updates last

Always update exactly one dependency at a time and create a separate commit for each dependency after tests pass. Do not batch all patch updates or all minor updates into a single commit.

## Workflow

### 0) Prep and detection

- Ensure `git status` is clean (or commit/stash current work).
- Identify the dependency manager(s) and lockfiles (examples: `Gemfile.lock`, `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`, `poetry.lock`, `Cargo.lock`).
- Choose the project's canonical test command (prefer CI/docs; otherwise pick the ecosystem default).
- (Recommended) Run the test suite once before changing anything to confirm the baseline is green.

For ecosystem-specific commands and heuristics, read `references/ecosystems.md`.

### 1) Identify update candidates

- List available updates and group them by risk:
  - patch updates first
  - minor updates next
  - major updates last
- Within each group, choose one dependency to update.
- Exception: if an ecosystem requires tightly-coupled packages to move together, treat them as one logical dependency update and call that out in the commit body.

### 2) Per-dependency update loop

For each dependency:

- Update only that dependency and the lockfile changes required for that update.
- Keep compatibility fixes narrowly limited to what that dependency bump requires.
- Run the full test/spec suite.
- Commit only after tests pass.
- Use Conventional Commits, e.g.:
  - `chore(deps): update <dependency> to <version>`
  - `chore(deps-dev): update <dependency> to <version>`
  - `chore(deps): bump <dependency> to v<major>`

Include in each commit body:

- What changed
- Why the update was made, if relevant
- Compatibility fixes included, if any
- Tests run (exact command)

If the update introduces a user-visible breaking change, use `!` and/or a `BREAKING CHANGE:` footer per Conventional Commits.

### 3) If tests fail

- Keep changes focused on compatibility fixes required by the version bump (avoid drive-by refactors).
- If the fix is small and directly required for the bump, include it with the same `chore(deps)` commit.
- If the fix is substantial or non-mechanical, prefer a separate `fix:` commit after the dependency bump commit (still keep scope tight).
- If the bump is too costly right now, revert or pin it, leave the working tree clean, and report why it was skipped.
- Never commit a dependency update while its tests are failing.
