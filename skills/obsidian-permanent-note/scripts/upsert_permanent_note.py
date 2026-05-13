#!/usr/bin/env python3

from __future__ import annotations

import argparse
import datetime as dt
import os
from pathlib import Path
import shutil
import sys


DEFAULT_PERMANENT_DIRNAME = "30 - Permanent"
DEFAULT_TEMPLATE_NAME = "permanent_note_template.md"


def _now_timestamp() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M")


def _safe_markdown_filename(title: str) -> str:
    # Obsidian on macOS supports many filename characters, but path separators do not.
    return title.replace("/", " - ").replace("\\", " - ").strip()


def _is_hidden_dir(dirname: str) -> bool:
    return dirname.startswith(".")


def _find_case_insensitive_filename_matches(vault_root: Path, filename: str) -> list[Path]:
    matches: list[Path] = []
    target_lower = filename.lower()

    for root, dirnames, filenames in os.walk(vault_root):
        dirnames[:] = [d for d in dirnames if not _is_hidden_dir(d)]
        for name in filenames:
            if name.lower() == target_lower:
                matches.append(Path(root) / name)

    return matches


def _render_template(template_path: Path, *, title: str, created: str) -> str:
    template = template_path.read_text(encoding="utf-8")
    return template.replace("{{title}}", title).replace("{{created}}", created)


def _default_template_path() -> Path:
    return Path(__file__).resolve().parent.parent / "assets" / DEFAULT_TEMPLATE_NAME


def _is_within_dir(path: Path, directory: Path) -> bool:
    try:
        path.resolve().relative_to(directory.resolve())
        return True
    except ValueError:
        return False


def upsert_permanent_note(
    *,
    topic: str,
    vault_root: Path,
    permanent_dirname: str,
    move_to_permanent: bool,
    create_if_missing: bool,
    template_path: Path,
) -> Path:
    title = topic.strip()
    if not title:
        raise ValueError("Topic is empty.")

    safe_title = _safe_markdown_filename(title)
    if not safe_title:
        raise ValueError("Topic becomes empty after filename sanitization.")

    filename = f"{safe_title}.md"
    permanent_dir = vault_root / permanent_dirname
    target_path = permanent_dir / filename

    if target_path.exists():
        return target_path

    matches = _find_case_insensitive_filename_matches(vault_root, filename)
    if len(matches) > 1:
        readable_matches = "\n".join(f"- {p}" for p in sorted(matches))
        raise RuntimeError(
            "Multiple notes match this topic title. Choose one canonical note:\n"
            f"{readable_matches}"
        )

    if len(matches) == 1:
        existing_path = matches[0]
        if move_to_permanent and not _is_within_dir(existing_path, permanent_dir):
            permanent_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(existing_path), str(target_path))
            return target_path
        return existing_path

    if not create_if_missing:
        return target_path

    permanent_dir.mkdir(parents=True, exist_ok=True)
    created = _now_timestamp()
    content = _render_template(template_path, title=safe_title, created=created)
    target_path.write_text(content, encoding="utf-8")
    return target_path


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create or locate an Obsidian permanent note under '30 - Permanent/'. Prints the file path."
    )
    parser.add_argument("topic", help="Note topic / title (used as filename and H1)")
    parser.add_argument(
        "--vault",
        default=".",
        help="Obsidian vault root (default: current directory)",
    )
    parser.add_argument(
        "--permanent-dirname",
        default=DEFAULT_PERMANENT_DIRNAME,
        help=f"Permanent notes folder name (default: {DEFAULT_PERMANENT_DIRNAME!r})",
    )
    parser.add_argument(
        "--no-move",
        action="store_true",
        help="Do not move an existing note into the permanent folder.",
    )
    parser.add_argument(
        "--no-create",
        action="store_true",
        help="Do not create a new note if none exists; still prints the intended path.",
    )
    parser.add_argument(
        "--template",
        default=str(_default_template_path()),
        help="Template path for new notes (default: skill asset template)",
    )

    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = _parse_args(argv)

    vault_root = Path(args.vault).expanduser().resolve()
    template_path = Path(args.template).expanduser().resolve()

    try:
        path = upsert_permanent_note(
            topic=args.topic,
            vault_root=vault_root,
            permanent_dirname=args.permanent_dirname,
            move_to_permanent=not args.no_move,
            create_if_missing=not args.no_create,
            template_path=template_path,
        )
    except (RuntimeError, ValueError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
