# agent-toolbox

This is where I keep the AI agent skills, prompts, rules, and hook templates that I have found useful enough to reuse.

I use coding agents a lot. The more I use them, the more obvious it becomes that the hard part is not remembering the perfect prompt. The hard part is making good patterns easy to reach for again, in whatever tool I happen to be using that day.

So this repo is deliberately boring: one place for the workflows I trust, laid out in a way that can be installed into Codex, Claude Code, Gemini CLI, Windsurf, Cursor, GitHub Copilot, Continue, and whatever comes next.

The canonical source lives in `skills/<name>/SKILL.md`. Platform-specific files are generated from there when that is useful. I don't want to maintain six slightly different copies of the same idea.

## Install

Install the skills for your user account:

```bash
python3 scripts/install.py --target all --scope user --mode symlink
```

That symlinks the skills into the common Agent Skills location and Claude's skill directory. Symlinks are the default because I want edits in this repo to show up immediately.

The shorter version is:

```bash
python3 scripts/install.py --target all --scope user --symlink
```

Install into a specific project:

```bash
python3 scripts/install.py --scope project --project /path/to/repo --target all --mode symlink
```

See what would happen first:

```bash
python3 scripts/install.py --target all --scope user --dry-run
```

Gemini and Windsurf can also get native skill directories, but those are explicit so the same skill does not get discovered twice:

```bash
python3 scripts/install.py --scope user --target gemini-native,windsurf-native
```

Hook templates are not activated by default. If I am going to wire something into a tool hook, I want that to be an intentional choice:

```bash
python3 scripts/install.py --scope project --project /path/to/repo --include-hooks
```

## Catalog

`catalog.yml` is the index. If something is meant to be shared or installed, it should be listed there.

| Name | Kind | Status | Path |
| --- | --- | --- | --- |
| blog-outline-expander | skill | ready | `skills/blog-outline-expander` |
| conventional-commit | skill | ready | `skills/conventional-commit` |
| dependency-updater | skill | ready | `skills/dependency-updater` |
| obsidian-permanent-note | skill | ready | `skills/obsidian-permanent-note` |
| review-changes | prompt | ready | `prompts/review-changes.md` |
| repo-hygiene | rule | ready | `rules/repo-hygiene.md` |
| secret-scan-pre-tool | hook | template | `hooks/secret-scan-pre-tool.example.json` |

## Target Behavior

- `agents`: installs skills to `.agents/skills` or `~/.agents/skills`. This is the shared path used by Agent Skills and several modern coding agents.
- `claude`: installs skills to `.claude/skills` or `~/.claude/skills`.
- `gemini-native`: installs skills to `.gemini/skills` or `~/.gemini/skills` when explicitly requested.
- `windsurf-native`: installs skills to `.windsurf/skills` or `~/.codeium/windsurf/skills` when explicitly requested.
- `cursor`: creates project rules in `.cursor/rules`.
- `copilot`: creates `.github/copilot-instructions.md` and path-specific instructions in `.github/instructions`.
- `continue`: creates local `.prompt` files in `.continue/prompts`.

## Validate

The checks are intentionally small. They should catch catalog drift and installer regressions without turning this into a whole build system.

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests
```

## Publish Later

This repo starts local-first. When I am ready to publish it, I can choose the GitHub owner and visibility, then run:

```bash
gh repo create agent-toolbox --source=. --remote=origin --push
```
