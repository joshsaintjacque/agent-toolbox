# Contributing

## Asset Layout

- Skills live in `skills/<skill-name>/SKILL.md`.
- Prompts live in `prompts/*.md`.
- Rules live in `rules/*.md`.
- Hook templates live in `hooks/*.example.json` or `hooks/*.example.md`.
- Templates for future assets live in `templates/`.

Every new asset must have a matching `catalog.yml` item with `name`, `kind`, `description`, `path`, `targets`, `license`, `status`, and `source`.

## Skill Guidelines

- Use lowercase, hyphenated names.
- Put a concise trigger-oriented `description` in `SKILL.md` frontmatter.
- Keep the main `SKILL.md` focused. Move long references into `references/` and deterministic helpers into `scripts/`.
- Prefer instructions that are portable across coding agents. Put platform-specific notes in docs or adapter templates.

## Checks

Run:

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests
```

