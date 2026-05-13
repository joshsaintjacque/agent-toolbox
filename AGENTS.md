# Agent Toolbox Repository Instructions

This repository stores reusable AI agent assets. Keep `skills/<name>/SKILL.md` as the canonical format for portable workflows.

When editing this repository:

- Update `catalog.yml` whenever adding, removing, renaming, or moving a skill, prompt, rule, or hook template.
- Keep installer behavior dependency-free; `scripts/install.py` must use only the Python standard library.
- Do not activate hook templates by default. Hook files stay templates unless a user explicitly requests hook installation.
- Preserve support files inside migrated skill folders, including `scripts/`, `references/`, `assets/`, and `agents/`.
- Run `python3 scripts/validate.py` and `python3 -m unittest discover -s tests` after changes.

