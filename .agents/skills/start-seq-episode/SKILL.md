---
name: start-seq-episode
description: >-
  Author, adapt, and validate a new START SEQ technical episode (canonical Markdown,
  evidence citations, HC-dark SVG diagram, social adaptations, and ledger initialization).
  Use when creating or revising an episode under editions/.
---

# Authoring a START SEQ Episode

## Steps

1. **Resolve Episode Metadata & Visual Tokens**
   - Check `editorial/calendar.yml` for the next episode number, title, pillar, and target date (`Europe/Warsaw`, `07:30:00`).
   - Look up the pillar's `mark_family` and `accent_hc_dark` in `editorial/taxonomy.yml`.

2. **Verify Primary Technical Evidence**
   - Inspect relevant `man` pages, POSIX/RFC specifications, or local shell behavior before writing copy.
   - Record authoritative references, verified command outputs, and scope caveats in `editions/<year>/<NNN>-<slug>/evidence.md`.

3. **Create Canonical Edition & Visual Diagram**
   - Author `metadata.yml` matching `schemas/edition.schema.json` (include `visual` tokens; do not add operational receipt fields).
   - Author `index.md` following `templates/episode.md` (signature `⊂(◉‿◉)つ`, ASCII diagram, three concise distinctions, `(͡ ° ͜ʖ ͡ °) sh-3.2$`, `EOF / <NNN>`, scope note, and reproducible inspection commands).
   - Author `diagram.svg` using `#0B0F19` surface, `#E8ECF4` primary, `#A3ADBF` secondary, the pillar's `accent_hc_dark`, and `JetBrains Mono`.

4. **Create Audience-Specific Social Adaptations**
   - Under `social/`, write tailored adaptations (do not duplicate verbatim):
     - `linkedin.md` — 150–250 words focused on *why it matters*
     - `x.md` — ASCII flow + short insight (`<= 280` weighted characters)
     - `facebook.md` — Accessible explanation
     - `instagram.md` — 5-slide `1080 × 1350` JPEG carousel specification referencing `templates/instagram.svg`

5. **Initialize Ledger Baseline**
   - Create `ledger/<year>/START-SEQ-<NNN>/manifest.yml` (`schemas/manifest.schema.json`) and `pending` receipt JSONs (`x.json`, `linkedin.json`, `facebook.json`, `instagram.json` matching `schemas/receipt.schema.json`).
   - Update the episode entry in `editorial/calendar.yml`.

6. **Validate**
   - Run `python3 -m pipeline.validate` and `python3 -m pytest -q`.
   - Fix any schema, XML/SVG, or X weighted-length errors before finishing.
