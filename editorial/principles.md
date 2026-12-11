# Editorial Principles — START SEQ

## 1. Editorial Identity

- **Parent Brand:** Software Cloud
- **Series Name:** START SEQ
- **Tagline:** One concept. Every day.
- **Opening Signature:** `⊂(◉‿◉)つ`
- **Prompt Signature:** `(͡ ° ͜ʖ ͡ °) sh-3.2$`
- **Closing Signature:** `EOF / <NNN>`
- **Editorial Question:** Each episode answers exactly one technical question by clarifying boundaries between commonly conflated concepts.

---

## 2. Visual Language

Aligned with the Software Cloud identity system (`1.0.0-rc.4`, High Contrast dark palette):

1. **Monospace typography:** `'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace` for all diagrams, terminal transcripts, and visual slides (`Inter` reserved for optional interface copy).
2. **ASCII diagrams:** Diagrams must render cleanly in plain UTF-8 text using box-drawing characters (`│`, `▼`, `├`, `└`, `─`).
3. **Authentic shell commands and output:** Examples must reflect real invocations and documented behavior rather than fabricated output.
4. **Minimal three-role palette:** Graphics use the declared dark surface, foreground text, and one pillar accent (`hc.dark.cutter` from `tokens.json`, ≥ 14:1 contrast on `#0B0F19`):
   - Background surface: `#0B0F19`
   - Primary foreground: `#E8ECF4` (secondary muted text: `#A3ADBF`)
   - Pillar accents (`hc.dark.cutter`):
     - `UNIX` (`triskelion`): `#A3F5C8`
     - `NETWORK` (`path`): `#E2D9FF`
     - `SYSTEM` (`pinwheel` color token only): `#FFE0A3`
     - `ARCHITECTURE` (`junction`): `#FFD5D6`
     - `SECURITY` (`cross`): `#B6E8FF`
     - `LANGUAGE` (`asterisk`): `#9EE8FF`
5. **Logo & endorsement rule:** Series recognition relies on typography, layout, and `⊂(◉‿◉)つ` / `START SEQ` framing without requiring a graphical logo; use plain-text `Software Cloud` endorsement while `pinwheel` remains on corporate hold.
6. **Sequential episode identifiers:** Zero-padded 3-digit identifiers (`001`, `002`, ...) matching `START-SEQ-<NNN>`.
7. **Platform-specific symbol rule:** The Apple symbol (``) is reserved strictly for macOS-specific episodes.
8. **Primary references:** Claims trace to manuals (`man` pages), formal standards (POSIX, RFCs), or source code documented in `evidence.md`.

---

## 3. Canonical Publication Template

Every canonical publication follows the same recognizable structure:

```text
⊂(◉‿◉)つ — <Question Title>

 START SEQ / <NNN>
────────────────────────────
<SERIES> · <DOMAIN> · <TOPIC>

<One-sentence framing question>

<ASCII diagram>

<Concise architectural distinction — three short lines>

<Summary statement>

(͡ ° ͜ʖ ͡ °) sh-3.2$

────────────────────────────
EOF / <NNN>

#<Tag1> #<Tag2> #<Tag3>

<Scope and specification note>
```

---

## 4. Technical Evidence & Scope

- Every edition directory contains an `evidence.md` file listing the authoritative manuals, specifications, or source references consulted.
- Illustrative sequences (such as POSIX `sh` login initialization) must explicitly state their assumptions and scope when behavior varies by shell, invocation mode, or operating system.
- GitHub editions (`index.md`) include reproducible commands and inspectable outputs alongside the canonical post.

---

## 5. Audience Adaptation Matrix

Do not copy-paste the identical block across platforms. Adapt the same core technical knowledge to each medium:

| Platform  | Audience                                     | Format                           | Editorial Emphasis    |
| --------- | -------------------------------------------- | -------------------------------- | --------------------- |
| GitHub    | Engineers, researchers                       | Markdown + reproducible examples | Technical correctness |
| LinkedIn  | Engineers, architects, technical leaders     | Diagram + 150–250 words          | Why it matters        |
| X.com     | Developers, Unix enthusiasts                 | ASCII diagram + short statement  | Technical insight     |
| Facebook  | Technology enthusiasts, learners             | Diagram + accessible explanation | Understanding         |
| Instagram | Visual learners, design-conscious developers | 1080 × 1350 carousel (5 slides)  | Visual recognition    |

### Instagram Carousel Structure

- **Dimensions:** `1080 × 1350` (4:5 portrait)
- **Slides:** 5 slides per episode
- **Visual recognition:** Consistent header (`⊂(◉‿◉)つ`), episode marker (`START SEQ / <NNN>`), monospace grid, and footer (`EOF / <NNN>`) so the series remains recognizable without a graphical logo.

---

## 6. Publishing Architecture & Lifecycle

The publishing system separates four responsibilities:

| Layer        | Responsibility                                     |
| ------------ | -------------------------------------------------- |
| Editorial    | What is published (`editions/`, `editorial/`)      |
| Compilation  | How content is represented (`manifest.yml`, JPEGs) |
| Distribution | Where and when it is published (`pipeline/`)       |
| Observation  | Delivery receipts, reconciliation, and metrics     |

### Edition & Per-Platform Lifecycle

A single global `published` boolean is insufficient because external social platforms cannot participate in an atomic transaction. Editions track granular states:

`draft → review → approved → scheduled → publishing → published | partially_published | failed | uncertain → reconciliation → archived`

- **`uncertain`:** An API request may have succeeded on the remote platform, but the runner lost the response before recording the platform post ID. Uncertain deliveries must enter `reconciliation` rather than blind retry to avoid duplicate posts.
- **Dedicated Publication Ledger (`ledger/`):** Immutable compiled manifests (`manifest.yml`) and per-platform receipt JSON files (`x.json`, `linkedin.json`, `facebook.json`, `instagram.json`) live under `ledger/<year>/<episode-id>/` so operational write-back does not directly mutate canonical editorial commits on `main`.
- **Scheduling & Recovery:** Target daily release is `07:30` `Europe/Warsaw` (DST-aware) with missed-publication window recovery and concurrency locking per edition.
- **Credential Separation:** Each platform adapter runs in its own isolated GitHub Environment (`publishing-x`, `publishing-linkedin`, `publishing-facebook`, `publishing-instagram`) with explicit token expiration tracking.

### Initial 30-Day Cadence Experiment

Treat the launch cadence as an experiment rather than an assumed optimum:
- **Daily:** GitHub, X.com, Instagram, Facebook
- **3 times weekly:** LinkedIn

Evaluate saves, shares, substantive comments, repository visits, and returning readers after 30 days before adjusting frequency.
