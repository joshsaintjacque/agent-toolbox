---
name: blog-outline-expander
description: Expand a blog post outline into a complete, readable blog draft and write it directly under the outline in the same Markdown file. Use when the user provides a blog outline (headings/bullets/notes) and wants a full draft in a practical, friendly, lightly opinionated voice (≈9th-grade reading level), while preserving the original outline.
---

# Blog Outline Expander

## Overview

Turn an outline into a full blog post draft without losing the outline. Keep the outline exactly as-is, then write/refresh a `## Draft` section directly underneath it in the same Markdown file.

## Workflow

### 1) Gather inputs

- Identify the target Markdown file path that contains the outline.
- If the user pasted an outline instead of providing a file, ask where to write it (or propose a filename).
- If the outline is ambiguous, ask at most 1–2 quick questions (audience, length, any must-include points).

### 2) Locate the outline vs. the draft

Use simple, predictable rules:

- If the file contains a `## Draft` heading, treat everything above it as “the outline” (plus any notes).
- Otherwise, treat the entire file as “the outline”.

### 3) Expand the outline into a draft

- Follow the outline order unless the user asks for a restructure.
- Promote outline headings into section headings in the draft.
- Turn bullets into short paragraphs, examples, and transitions.
- Add glue where the outline is thin, but do not introduce brand-new topics that contradict the outline.

### 4) Write the draft under the outline (in-place)

- Preserve the outline content exactly (do not “clean up” bullets unless asked).
- Insert (or replace) the `## Draft` section directly below the outline:
  - If `## Draft` already exists, replace everything from `## Draft` to end-of-file.
  - If it does not exist, append a blank line, then `## Draft`, then the new draft.

### 5) Do a quick edit pass

- Cut filler. Prefer crisp sentences and concrete verbs.
- Ensure the draft reads like a human wrote it (no “AI voice”).
- Check that each outline point is actually addressed somewhere in the draft.

## Voice and readability (target: ≈9th-grade level)

- Write accessibly: explain jargon the first time it appears.
- Keep paragraphs short (usually 1–3 sentences).
- Use a practical, friendly tone with mild opinions backed by reasons.
- Prefer specifics over abstractions; add one strong example when possible (code, scenario, anecdote).
- Avoid tired phrases like “let’s dive in”, “in today’s world”, “it’s important to note”, and “in conclusion”.

## Default structure (unless the outline says otherwise)

- Hook: 2–5 short paragraphs that frame the problem or tension.
- What/why: define the thing and why it matters.
- How: walk through the approach in clear steps.
- Gotchas: 1–3 common mistakes or edge cases.
- Wrap-up: a short recap plus a next step.

## Markdown conventions

- Keep the outline at the top of the file unchanged.
- Put the draft under a `## Draft` heading.
- Use `###`/`####` headings inside the draft as needed.
- Fence code blocks and include language tags (for example: ```ruby, ```bash).

## Example user requests (triggers)

- “Expand this outline into a full draft and write it under the outline in the same file.”
- “Keep the outline, but rewrite the draft section to be clearer and more readable.”
- “Here’s a Markdown outline—turn it into a post in a thoughtbot-ish, accessible voice.”
