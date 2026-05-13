#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

from toolbox import catalog_by_kind, load_catalog, repo_root, strip_frontmatter


USER_SKILL_TARGETS = {
    "agents": Path("~/.agents/skills"),
    "claude": Path("~/.claude/skills"),
    "gemini-native": Path("~/.gemini/skills"),
    "windsurf-native": Path("~/.codeium/windsurf/skills"),
}

PROJECT_SKILL_TARGETS = {
    "agents": Path(".agents/skills"),
    "claude": Path(".claude/skills"),
    "gemini-native": Path(".gemini/skills"),
    "windsurf-native": Path(".windsurf/skills"),
}

PROJECT_ADAPTER_TARGETS = {"cursor", "copilot", "continue"}
TARGET_ALIASES = {
    "agent-skills": "agents",
    "codex": "agents",
    "claude-code": "claude",
    "gemini": "gemini-native",
    "windsurf": "windsurf-native",
}


class InstallError(RuntimeError):
    pass


class Operations:
    def __init__(self, *, dry_run: bool) -> None:
        self.dry_run = dry_run

    def log(self, action: str, path: Path) -> None:
        prefix = "DRY-RUN " if self.dry_run else ""
        print(f"{prefix}{action}: {path}")

    def remove(self, path: Path) -> None:
        if not path.exists() and not path.is_symlink():
            return
        self.log("remove", path)
        if self.dry_run:
            return
        if path.is_symlink() or path.is_file():
            path.unlink()
        else:
            shutil.rmtree(path)

    def install_path(self, src: Path, dest: Path, *, mode: str, force: bool) -> None:
        if dest.exists() or dest.is_symlink():
            if mode == "symlink" and _same_symlink(dest, src):
                self.log("already linked", dest)
                return
            if not force:
                raise InstallError(f"{dest} already exists; use --force to replace it")
            self.remove(dest)

        self.log(f"{mode} {src}", dest)
        if self.dry_run:
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        if mode == "symlink":
            os.symlink(src, dest, target_is_directory=src.is_dir())
        elif src.is_dir():
            shutil.copytree(src, dest)
        else:
            shutil.copy2(src, dest)

    def write_text(self, dest: Path, text: str, *, force: bool) -> None:
        if dest.exists() or dest.is_symlink():
            if not force:
                raise InstallError(f"{dest} already exists; use --force to replace it")
            self.remove(dest)
        self.log("write", dest)
        if self.dry_run:
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    root = repo_root()
    items = load_catalog(root / "catalog.yml")
    targets = expand_targets(args.target, args.scope)
    project = Path(args.project).expanduser().resolve() if args.project else Path.cwd()
    op = Operations(dry_run=args.dry_run)

    try:
        if args.uninstall:
            uninstall(root, items, targets, args.scope, project, op, include_hooks=args.include_hooks)
        else:
            install(
                root,
                items,
                targets,
                args.scope,
                project,
                op,
                mode=args.mode,
                force=args.force,
                include_hooks=args.include_hooks,
            )
    except InstallError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Install agent-toolbox assets.")
    parser.add_argument("--target", default="all", help="Comma-separated targets or all.")
    parser.add_argument("--scope", choices=["user", "project"], default="user")
    parser.add_argument("--project", help="Project path for --scope project. Defaults to cwd.")
    parser.add_argument("--mode", choices=["symlink", "copy"], default="symlink")
    parser.add_argument("--copy", action="store_const", const="copy", dest="mode")
    parser.add_argument("--symlink", action="store_const", const="symlink", dest="mode")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--uninstall", action="store_true")
    parser.add_argument("--include-hooks", action="store_true")
    return parser


def expand_targets(raw: str, scope: str) -> list[str]:
    requested = [part.strip() for part in raw.split(",") if part.strip()]
    if not requested:
        requested = ["all"]

    expanded: list[str] = []
    for target in requested:
        if target == "all":
            expanded.extend(["agents", "claude"] if scope == "user" else ["agents", "claude", "cursor", "copilot", "continue"])
            continue
        expanded.append(TARGET_ALIASES.get(target, target))

    valid = set(USER_SKILL_TARGETS) | PROJECT_ADAPTER_TARGETS
    invalid = sorted(set(expanded) - valid)
    if invalid:
        raise InstallError(f"unknown target(s): {', '.join(invalid)}")
    return _dedupe(expanded)


def install(
    root: Path,
    items: list[dict[str, object]],
    targets: list[str],
    scope: str,
    project: Path,
    op: Operations,
    *,
    mode: str,
    force: bool,
    include_hooks: bool,
) -> None:
    install_skill_targets(root, items, targets, scope, project, op, mode=mode, force=force)
    if scope == "project":
        install_project_adapters(root, items, targets, project, op, mode=mode, force=force)
    if include_hooks:
        install_hooks(root, items, scope, project, op, mode=mode, force=force)


def uninstall(
    root: Path,
    items: list[dict[str, object]],
    targets: list[str],
    scope: str,
    project: Path,
    op: Operations,
    *,
    include_hooks: bool,
) -> None:
    skills = catalog_by_kind("skill", items)
    for target in targets:
        base = skill_base_for_target(target, scope, project)
        if base is None:
            continue
        for item in skills:
            op.remove(base / str(item["name"]))

    if scope == "project":
        if "cursor" in targets:
            for item in catalog_by_kind("rule", items):
                op.remove(project / ".cursor/rules" / f"{item['name']}.mdc")
            op.remove(project / "AGENTS.md")
        if "copilot" in targets:
            op.remove(project / ".github/copilot-instructions.md")
            for item in catalog_by_kind("rule", items):
                op.remove(project / ".github/instructions" / f"{item['name']}.instructions.md")
        if "continue" in targets:
            for item in catalog_by_kind("prompt", items):
                op.remove(project / ".continue/prompts" / f"{item['name']}.prompt")

    if include_hooks:
        hook_base = hook_base_for_scope(scope, project)
        for item in catalog_by_kind("hook", items):
            op.remove(hook_base / Path(str(item["path"])).name)


def install_skill_targets(
    root: Path,
    items: list[dict[str, object]],
    targets: list[str],
    scope: str,
    project: Path,
    op: Operations,
    *,
    mode: str,
    force: bool,
) -> None:
    skills = catalog_by_kind("skill", items)
    for target in targets:
        base = skill_base_for_target(target, scope, project)
        if base is None:
            continue
        for item in skills:
            src = root / str(item["path"])
            dest = base / str(item["name"])
            op.install_path(src, dest, mode=mode, force=force)


def install_project_adapters(
    root: Path,
    items: list[dict[str, object]],
    targets: list[str],
    project: Path,
    op: Operations,
    *,
    mode: str,
    force: bool,
) -> None:
    if "cursor" in targets:
        install_cursor(root, items, project, op, force=force)
    if "copilot" in targets:
        install_copilot(root, items, project, op, force=force)
    if "continue" in targets:
        install_continue(root, items, project, op, mode=mode, force=force)


def install_cursor(
    root: Path, items: list[dict[str, object]], project: Path, op: Operations, *, force: bool
) -> None:
    for item in catalog_by_kind("rule", items):
        src = root / str(item["path"])
        text = f"---\ndescription: {item['description']}\nalwaysApply: false\n---\n\n"
        text += strip_frontmatter(src.read_text())
        op.write_text(project / ".cursor/rules" / f"{item['name']}.mdc", text, force=force)
    op.write_text(project / "AGENTS.md", render_agents_md(items), force=force)


def install_copilot(
    root: Path, items: list[dict[str, object]], project: Path, op: Operations, *, force: bool
) -> None:
    op.write_text(
        project / ".github/copilot-instructions.md",
        render_copilot_instructions(root, items),
        force=force,
    )
    for item in catalog_by_kind("rule", items):
        src = root / str(item["path"])
        text = strip_frontmatter(src.read_text())
        op.write_text(
            project / ".github/instructions" / f"{item['name']}.instructions.md",
            text,
            force=force,
        )


def install_continue(
    root: Path,
    items: list[dict[str, object]],
    project: Path,
    op: Operations,
    *,
    mode: str,
    force: bool,
) -> None:
    for item in catalog_by_kind("prompt", items):
        src = root / str(item["path"])
        dest = project / ".continue/prompts" / f"{item['name']}.prompt"
        op.install_path(src, dest, mode=mode, force=force)


def install_hooks(
    root: Path,
    items: list[dict[str, object]],
    scope: str,
    project: Path,
    op: Operations,
    *,
    mode: str,
    force: bool,
) -> None:
    base = hook_base_for_scope(scope, project)
    for item in catalog_by_kind("hook", items):
        src = root / str(item["path"])
        op.install_path(src, base / src.name, mode=mode, force=force)


def skill_base_for_target(target: str, scope: str, project: Path) -> Path | None:
    if target not in USER_SKILL_TARGETS:
        return None
    if scope == "user":
        return USER_SKILL_TARGETS[target].expanduser()
    return project / PROJECT_SKILL_TARGETS[target]


def hook_base_for_scope(scope: str, project: Path) -> Path:
    if scope == "user":
        return Path("~/.agent-toolbox/hooks").expanduser()
    return project / ".agent-toolbox/hooks"


def render_agents_md(items: list[dict[str, object]]) -> str:
    lines = [
        "# Agent Toolbox Instructions",
        "",
        "This project has agent-toolbox adapters installed.",
        "",
        "Use the installed skills when a request matches their descriptions:",
        "",
    ]
    for item in catalog_by_kind("skill", items):
        lines.append(f"- `{item['name']}`: {item['description']}")
    lines.extend(
        [
            "",
            "Follow project rules generated from agent-toolbox:",
            "",
        ]
    )
    for item in catalog_by_kind("rule", items):
        lines.append(f"- `{item['name']}`: {item['description']}")
    lines.append("")
    return "\n".join(lines)


def render_copilot_instructions(root: Path, items: list[dict[str, object]]) -> str:
    lines = [
        "# Agent Toolbox Instructions",
        "",
        "Follow these reusable project instructions from agent-toolbox.",
        "",
    ]
    for item in catalog_by_kind("rule", items):
        src = root / str(item["path"])
        lines.append(f"## {item['name']}")
        lines.append("")
        lines.append(strip_frontmatter(src.read_text()).strip())
        lines.append("")
    lines.append("## Available Skills")
    lines.append("")
    for item in catalog_by_kind("skill", items):
        lines.append(f"- `{item['name']}`: {item['description']}")
    lines.append("")
    return "\n".join(lines)


def _same_symlink(dest: Path, src: Path) -> bool:
    if not dest.is_symlink():
        return False
    target = Path(os.readlink(dest))
    if not target.is_absolute():
        target = dest.parent / target
    return target.resolve() == src.resolve()


def _dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        result.append(value)
    return result


if __name__ == "__main__":
    raise SystemExit(main())

