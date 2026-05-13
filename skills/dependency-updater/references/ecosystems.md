# Ecosystem commands and heuristics

Use these as building blocks. Prefer the project's documented commands (README, CI config) over generic defaults.

## Detect the ecosystem

Common indicators:
- **Ruby**: `Gemfile`, `Gemfile.lock`
- **Node.js**: `package.json` plus `package-lock.json` / `yarn.lock` / `pnpm-lock.yaml`
- **Python**: `pyproject.toml` (Poetry/uv/PDM), `requirements*.txt`, `Pipfile.lock`
- **Rust**: `Cargo.toml`, `Cargo.lock`
- **Go**: `go.mod`, `go.sum`

If multiple ecosystems exist (monorepo), update one package at a time and keep commits scoped to a single package/workspace.

## Ruby (Bundler)

Update:
- Patch-only (Bundler supports this in recent versions): `bundle update --patch`
- Minor-only: `bundle update --minor`
- Major (one gem): adjust the constraint in `Gemfile` if needed, then `bundle update <gem-name>`

Tests:
- RSpec: `bundle exec rspec`
- Rails Minitest: `bin/rails test` or `bundle exec rake test`

Notes:
- If a major bump requires multiple gems (e.g., `rails` + `activesupport`), keep it in one commit only when they must move together.

## Node.js

Pick one package manager and stick to it (npm vs yarn vs pnpm).

Update (preferred approach when available): `npm-check-updates` via `npx`
- Patch: `npx npm-check-updates --target patch -u`
- Minor: `npx npm-check-updates --target minor -u`
- Major (one dep at a time): `npx npm-check-updates --target latest --filter <pkg> -u`

Then install to update the lockfile:
- npm: `npm install`
- yarn: `yarn install`
- pnpm: `pnpm install`

Tests:
- Prefer `npm test` / `yarn test` / `pnpm test`
- If a repo uses CI scripts, run the closest local equivalent (often `npm run test` + `npm run lint`).

Notes:
- If the project pins versions tightly (no caret/tilde), minor/patch updates may require explicitly changing `package.json` ranges.
- For tightly coupled majors (e.g., `react` + `react-dom`), bump together.

## Python

Python dependency updating varies a lot; follow whatever the repo already uses.

Poetry (`pyproject.toml` + `poetry.lock`)
- Patch/minor (within constraints): `poetry update`
- Major (one package): widen constraint with `poetry add <pkg>@^<new-major>` (or an explicit version), then `poetry update <pkg>`
- Tests: typically `pytest` (often via `poetry run pytest`)

pip-tools (`requirements.in` → `requirements.txt`)
- Patch/minor: `pip-compile --upgrade`
- Major (one package): `pip-compile --upgrade-package <pkg>`
- Tests: `pytest`

uv (if the repo uses it)
- Use the repo's existing `uv` workflow (lock/compile/update commands can differ by setup); keep updates phased (patch → minor → major) and commit after tests.

## Rust (Cargo)

Patch/minor updates (lockfile only):
- `cargo update`

Major updates (one crate):
- Update the version requirement in `Cargo.toml`, then run `cargo update -p <crate>` (and `cargo build`/tests).

Tests:
- `cargo test`

## Go modules

Patch updates:
- `go get -u=patch ./...`

Minor updates (and patch) within the module major:
- `go get -u ./...`

Major updates:
- Update the module path (often includes `/v2`, `/v3`, etc.) and imports as required, then `go get <module>/vN@latest`.

Tests:
- `go test ./...`

