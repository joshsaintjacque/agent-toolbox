from __future__ import annotations

import re
from pathlib import Path
from typing import Any


CATALOG_REQUIRED_FIELDS = {
    "name",
    "kind",
    "description",
    "path",
    "targets",
    "license",
    "status",
    "source",
}

VALID_KINDS = {"skill", "prompt", "rule", "hook"}
VALID_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*[a-z0-9]$")
FRONTMATTER_KEY_RE = re.compile(r"^([A-Za-z0-9_-]+):(?:\s*(.*))?$")


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def parse_scalar(value: str) -> Any:
    value = value.strip()
    if not value:
        return ""
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [parse_scalar(part.strip()) for part in inner.split(",")]
    if (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    ):
        return value[1:-1]
    return value


def load_catalog(path: Path | None = None) -> list[dict[str, Any]]:
    catalog_path = path or repo_root() / "catalog.yml"
    items: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None

    for line_number, raw_line in enumerate(catalog_path.read_text().splitlines(), 1):
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped == "items:":
            continue
        if line.startswith("  - "):
            if current is not None:
                items.append(current)
            current = {}
            rest = line[4:].strip()
            if rest:
                _read_catalog_field(current, rest, catalog_path, line_number)
            continue
        if current is not None and line.startswith("    "):
            _read_catalog_field(current, stripped, catalog_path, line_number)
            continue
        raise ValueError(f"{catalog_path}:{line_number}: unsupported catalog syntax")

    if current is not None:
        items.append(current)
    return items


def _read_catalog_field(
    current: dict[str, Any], text: str, path: Path, line_number: int
) -> None:
    if ":" not in text:
        raise ValueError(f"{path}:{line_number}: expected key: value")
    key, value = text.split(":", 1)
    key = key.strip()
    if not key:
        raise ValueError(f"{path}:{line_number}: empty key")
    current[key] = parse_scalar(value)


def catalog_by_kind(kind: str, items: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    source = items if items is not None else load_catalog()
    return [item for item in source if item.get("kind") == kind]


def parse_frontmatter(path: Path) -> dict[str, str]:
    lines = path.read_text().splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{path}: missing opening frontmatter delimiter")

    end_index: int | None = None
    for index, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            end_index = index
            break
    if end_index is None:
        raise ValueError(f"{path}: missing closing frontmatter delimiter")

    data: dict[str, str] = {}
    current_key: str | None = None
    current_style: str | None = None
    current_lines: list[str] = []

    def flush_multiline() -> None:
        nonlocal current_key, current_style, current_lines
        if current_key is None:
            return
        if current_style == "|":
            data[current_key] = "\n".join(line for line in current_lines if line)
        else:
            data[current_key] = " ".join(line for line in current_lines if line)
        current_key = None
        current_style = None
        current_lines = []

    for raw_line in lines[1:end_index]:
        if not raw_line.strip():
            continue
        if not raw_line.startswith((" ", "\t")):
            match = FRONTMATTER_KEY_RE.match(raw_line)
            if not match:
                raise ValueError(f"{path}: invalid frontmatter line: {raw_line}")
            flush_multiline()
            key, value = match.groups()
            value = (value or "").strip()
            if value in {">", "|"}:
                current_key = key
                current_style = value
                current_lines = []
            else:
                data[key] = str(parse_scalar(value))
            continue
        if current_key is None:
            raise ValueError(f"{path}: indented line without multiline key")
        current_lines.append(raw_line.strip())

    flush_multiline()
    return data


def strip_frontmatter(text: str) -> str:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return text.strip() + "\n"
    for index, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            return "\n".join(lines[index + 1 :]).strip() + "\n"
    return text.strip() + "\n"


def is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True

