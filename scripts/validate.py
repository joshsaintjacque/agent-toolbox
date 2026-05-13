#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

from toolbox import (
    CATALOG_REQUIRED_FIELDS,
    VALID_KINDS,
    VALID_NAME_RE,
    is_relative_to,
    load_catalog,
    parse_frontmatter,
    repo_root,
)


def main() -> int:
    root = repo_root()
    errors = validate(root)
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1
    print("agent-toolbox validation passed")
    return 0


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    catalog_path = root / "catalog.yml"

    try:
        items = load_catalog(catalog_path)
    except Exception as exc:  # noqa: BLE001 - report validation failures cleanly.
        return [str(exc)]

    seen_names: set[str] = set()
    readme = (root / "README.md").read_text() if (root / "README.md").exists() else ""

    for item in items:
        missing = CATALOG_REQUIRED_FIELDS - set(item)
        if missing:
            errors.append(f"{item.get('name', '<unnamed>')}: missing catalog fields {sorted(missing)}")
            continue

        name = str(item["name"])
        kind = str(item["kind"])
        rel_path = Path(str(item["path"]))

        if name in seen_names:
            errors.append(f"{name}: duplicate catalog name")
        seen_names.add(name)

        if not VALID_NAME_RE.match(name):
            errors.append(f"{name}: invalid name; use lowercase letters, numbers, and hyphens")

        if kind not in VALID_KINDS:
            errors.append(f"{name}: invalid kind {kind}")

        if rel_path.is_absolute() or ".." in rel_path.parts:
            errors.append(f"{name}: path must be repository-relative and stay inside the repo")
            continue

        abs_path = root / rel_path
        if not is_relative_to(abs_path, root):
            errors.append(f"{name}: path resolves outside the repo")
        if not abs_path.exists():
            errors.append(f"{name}: path does not exist: {rel_path}")

        targets = item["targets"]
        if not isinstance(targets, list) or not targets:
            errors.append(f"{name}: targets must be a non-empty inline list")

        if name not in readme:
            errors.append(f"{name}: README.md does not list catalog item")

        if kind == "skill":
            skill_md = abs_path / "SKILL.md"
            if not skill_md.exists():
                errors.append(f"{name}: missing SKILL.md")
                continue
            try:
                frontmatter = parse_frontmatter(skill_md)
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))
                continue
            if frontmatter.get("name") != name:
                errors.append(f"{name}: SKILL.md name does not match catalog")
            if not frontmatter.get("description"):
                errors.append(f"{name}: SKILL.md missing description")

    return errors


if __name__ == "__main__":
    raise SystemExit(main())

