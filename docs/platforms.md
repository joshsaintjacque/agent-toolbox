# Platform Notes

## Agent Skills

Use `skills/<name>/SKILL.md` as the canonical portable source. Supporting files stay beside the skill under `scripts/`, `references/`, `assets/`, or other local folders.

## Codex

Codex reads Agent Skills from `.agents/skills` and `~/.agents/skills`. The installer uses `~/.agents/skills` for user scope and `.agents/skills` for project scope.

## Claude Code

Claude Code reads skills from `.claude/skills` and `~/.claude/skills`. The installer links canonical skill folders into those locations.

## Gemini CLI

Gemini CLI supports Agent Skills and also recognizes `.agents/skills`. Native `.gemini/skills` installation is available with the explicit `gemini-native` target.

## Windsurf

Windsurf supports skills and also discovers `.agents/skills` and `~/.agents/skills`. Native Windsurf installation is available with the explicit `windsurf-native` target.

## Cursor

Cursor uses project rules in `.cursor/rules`. The installer generates `.mdc` files from `rules/` for project scope.

## GitHub Copilot

Copilot uses `.github/copilot-instructions.md` and `.github/instructions/*.instructions.md`. The installer generates both for project scope.

## Continue

Continue local prompts live under `.continue/prompts` as `.prompt` files. The installer maps files from `prompts/` into that directory.

