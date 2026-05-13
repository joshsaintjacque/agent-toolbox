---
name: obsidian-permanent-note
description: Create or update high-signal Obsidian permanent notes (Zettelkasten-style) in the user's vault. Use when the user asks for an Obsidian note/permanent note/zettel on a specific topic, or wants an existing note refreshed. Ensures the note lives under "30 - Permanent/", keeps it atomic and concise, adds strong linking with Obsidian wiki links ([[...]]), and connects it to related notes already in the vault.
---

# Obsidian Permanent Note (Upsert)

## Workflow

### 1) Confirm the topic is atomic

- Prefer a single, specific concept. If the user asks for something too broad, propose 2–5 atomic notes (each named) and ask which one to start with. If the user wants “just one”, create the best “overview” note and list suggested follow-up notes at the end.

### 2) Find or create the note file (no duplicates)

- Work from the Obsidian vault root (the folder containing `30 - Permanent/`).
- Run:
  - `python3 ~/.codex/skills/obsidian-permanent-note/scripts/upsert_permanent_note.py "<TOPIC>"`
- The script prints the single file path it upserted (existing note path, or the newly created file under `30 - Permanent/`).
- If the script reports multiple matches, stop and ask the user which note is canonical.

### 3) Gather vault context (lightweight)

- Find how this topic already shows up in the vault:
  - Mentions: search the topic name and 2–5 obvious synonyms/abbreviations.
  - Backlinks: search for `[[<TOPIC>]]` (and common variants).
- Open only the most relevant 3–10 notes and extract how the topic is used, impacts, or is impacted by those notes.

### 4) Write/update the permanent note (high signal)

**Hard constraints**

- File location: ensure the final note lives under `30 - Permanent/`.
- Style: concise, complete, no fluff.
- Atomic: keep it about *one* idea.
- Linking: wrap proper nouns + named concepts in `[[Double Brackets]]` (err toward linking, but avoid turning every filler word into a link).

**Frontmatter**

- Use this schema (merge with what exists; preserve `created` if present):

```yaml
---
up:
down:
related:
opposed:
created: YYYY-MM-DD HH:MM
tags:
---
```

- Prefer `up` for the parent concept(s) (often an existing index note).
- Use `related`/`opposed` for the strongest connections. Keep each list short (≈3–10).

**Body**

- Start with `# <Title>` where the title matches the filename.
- First paragraph: a tight definition / thesis (1–2 sentences).
- Then add only what’s needed for completeness:
  - key points (3–8 bullets), *or*
  - distinctions / constraints / examples (short).
- Add a section that grounds it in this vault, e.g.:

```md
## In this vault
- Used by [[Some Note]] to ...
- Impacts [[Another Note]] by ...
```


**Visuals**

- Do **not** proactively search for, download, or attach images.
- Only add a `## Visuals` section if the user explicitly asks for visuals, or provides an image they want embedded.
- Prefer generating a simple diagram yourself (Mermaid or SVG). If you create an SVG, store it in the vault’s assets images folder (commonly `60 - Assets/images/`; create it if missing).
- If embedding a local file, embed with Markdown image syntax so Obsidian shows an inline preview:

```md
## Visuals
![](<../../60 - Assets/images/<filename>.svg>)
```

- Wrap the path in `<...>` so spaces don’t break the link. Adjust the `../` depth depending on where the note lives.

### 5) Update behavior (when a note already exists)

- Preserve high-signal content the user already wrote.
- Remove duplication, fix structure, and tighten wording.
- Keep embeds/code blocks only if they add unique value.

## Resources

- `scripts/upsert_permanent_note.py`: reliably locate/move/create the note file under `30 - Permanent/` without duplicates.
- `assets/permanent_note_template.md`: file skeleton used when creating a new note.
