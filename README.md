# START SEQ

```
Software Cloud
    │
    └── START SEQ
          │
          ├── UNIX
          ├── NETWORK
          ├── SYSTEM
          ├── LANGUAGE
          ├── SECURITY
          └── ARCHITECTURE
```

**START SEQ — One concept. Every day.**

`⊂(◉‿◉)つ`

Git is the canonical publication. Every episode is versioned, reproducible, technically reviewable, and independent of any social distribution channel. Social platforms act strictly as a distribution layer adapted to each audience.

---

## Editorial Identity

- **Series:** `START SEQ`
- **Opening signature:** `⊂(◉‿◉)つ`
- **Editorial unit:** One technical question per episode.
- **Visual language:** Monospace typography (`JetBrains Mono`), ASCII diagrams, authentic shell commands and output, Software Cloud `1.0.0-rc.4` High Contrast dark palette (`#0B0F19` surface, `#E8ECF4` foreground, `#A3ADBF` secondary, and pillar-mapped `hc.dark.cutter` accents), sequential episode IDs, and references to primary manuals, specifications, and source code.

---

## Repository Structure

```text
start-seq/
├── .github/workflows/
│   ├── validate.yml
│   ├── compile.yml
│   ├── publish.yml
│   ├── reconcile.yml
│   └── collect-metrics.yml
├── editorial/
│   ├── principles.md
│   ├── calendar.yml
│   └── taxonomy.yml
├── editions/
│   └── 2026/
│       └── 001-terminal-console-shell/
│           ├── index.md
│           ├── evidence.md
│           ├── metadata.yml
│           ├── diagram.svg
│           └── social/
├── schemas/
│   ├── edition.schema.json
│   ├── manifest.schema.json
│   └── receipt.schema.json
├── templates/
│   ├── episode.md
│   ├── linkedin.md
│   ├── x.md
│   ├── facebook.md
│   └── instagram.svg
├── pipeline/
│   ├── validate.py
│   ├── compile.py
│   ├── schedule.py
│   ├── publish.py
│   ├── reconcile.py
│   ├── credentials.py
│   └── adapters/
├── ledger/
│   └── 2026/
│       └── START-SEQ-001/
│           ├── manifest.yml
│           ├── x.json
│           ├── linkedin.json
│           ├── facebook.json
│           └── instagram.json
├── tests/
├── requirements.lock
└── README.md
```

---

## Publishing Architecture

The pipeline separates four responsibilities:

| Layer        | Responsibility                                     |
| ------------ | -------------------------------------------------- |
| Editorial    | What is published (`editorial/`, `editions/`)      |
| Compilation  | How content is represented (`manifest.yml`, JPEGs) |
| Distribution | Where and when it is published (`pipeline/`)       |
| Observation  | Delivery receipts, reconciliation, and metrics     |

Lifecycle states explicitly account for non-atomic external APIs:
`draft` → `review` → `approved` → `scheduled` → `publishing` → `published` / `partially_published` / `failed` / `uncertain` → `reconciliation` → `archived`.

Operational state and delivery receipts are recorded in `ledger/` rather than mutating canonical editorial files on `main`.

---

## Multi-Platform Adaptation

Each episode is authored once in canonical form and adapted for five audiences without duplicating the entire canonical text verbatim:

| Platform  | Audience                                     | Format                           | Editorial Emphasis    |
| --------- | -------------------------------------------- | -------------------------------- | --------------------- |
| GitHub    | Engineers, researchers                       | Markdown + reproducible examples | Technical correctness |
| LinkedIn  | Engineers, architects, technical leaders     | Diagram + 150–250 words          | Why it matters        |
| X.com     | Developers, Unix enthusiasts                 | ASCII diagram + short statement  | Technical insight     |
| Facebook  | Technology enthusiasts, learners             | Diagram + accessible explanation | Understanding         |
| Instagram | Visual learners, design-conscious developers | 1080 × 1350 carousel (5 slides)  | Visual recognition    |

---

## Daily Schedule & Initial 30-Day Experiment

During the initial UNIX foundations launch (`scheduling_policy.mode: curriculum-first` in [calendar.yml](editorial/calendar.yml)), episodes publish sequentially in curriculum order (for example, `002` UNIX on Tuesday `2026-12-15`). The weekday rotation below serves as the post-launch multi-pillar reference:

| Day       | Category              | Example                         |
| --------- | --------------------- | ------------------------------- |
| Monday    | UNIX                  | Terminal vs console vs shell    |
| Tuesday   | Networking            | Socket vs port                  |
| Wednesday | Operating systems     | Process vs thread               |
| Thursday  | Architecture          | Interface vs implementation     |
| Friday    | Security              | Authentication vs authorization |
| Saturday  | Programming languages | Interpreter vs compiler         |
| Sunday    | Engineering           | State vs event                  |

Initial 30-day cadence experiment:
- **Daily:** GitHub, X.com, Instagram, Facebook
- **3 times weekly:** LinkedIn

---

## First Ten Episodes

| ID  | Title                            |
| --- | -------------------------------- |
| 001 | Terminal ≠ Console ≠ Shell       |
| 002 | Login Shell ≠ Interactive Shell  |
| 003 | sh vs csh vs tcsh                |
| 004 | File Descriptor ≠ File           |
| 005 | Socket ≠ Port                    |
| 006 | Pipe ≠ Unix Socket               |
| 007 | Process ≠ Thread                 |
| 008 | Jail ≠ Container ≠ VM            |
| 009 | DNS Resolution ≠ Delegation      |
| 010 | Standard Input, Output and Error |

---

## Governance

- [Editorial Principles](editorial/principles.md)
- [Taxonomy](editorial/taxonomy.yml)
- [Editorial Calendar](editorial/calendar.yml)

## Release operations

Use Python 3.11, install `python -m pip install -r requirements.lock` and run
`npm ci --ignore-scripts` for locked fonts. Run `python -m pipeline.validate`
and `python -m pytest -q`. **Compile Manifest & Assets** takes an edition ID
and exports the manifest and five JPEGs for review when Instagram is enabled.
Use plain slide copy in the five Markdown table rows. Use `<br>` for line breaks.

**Publish** on main previews a named approved or scheduled edition by default.
The schedule checks 07:30 Warsaw across both UTC offsets with recovery runs.
Only one edition inside the 18-hour window may be selected. A live manual run
also requires that window. Episode 001 is manual only. Reschedule expired
unpublished editions explicitly after verifying the destination accounts.
Set each edition's platform flags to implement the editorial cadence.
X, LinkedIn and Facebook receive the platform text. Instagram receives five
slides plus a caption derived from the title, ID and series.

| Environment | Secrets | Variables |
| --- | --- | --- |
| publishing-x | X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_SECRET | OAuth 1.0a user context with write access |
| publishing-linkedin | LINKEDIN_ACCESS_TOKEN | LINKEDIN_AUTHOR_URN, optional LINKEDIN_VERSION (default 202604) |
| publishing-facebook | META_PAGE_ACCESS_TOKEN | FB_PAGE_ID, optional META_GRAPH_VERSION (default v27.0) |
| publishing-instagram | META_PAGE_ACCESS_TOKEN | IG_USER_ID, optional META_GRAPH_VERSION (default v27.0) |

Restrict the environments to main. Check the author, Page and professional
Instagram account assignments and token permissions before the first live run.
The preview environment requires no credentials. Keep main protected.
The workflow needs write access to the existing **publication-ledger** branch.
That branch's ledger is authoritative. The files on main are initial examples.
Never reset the operational branch or remove past receipts. Its public,
commit-pinned JPEG URLs must be accessible to Meta.

Each platform pushes a dispatching receipt before the remote create request.
A rejected push stops publication. A second push stores the result.
Published, reconciled and skipped receipts suppress repeats. A lost response
or interrupted write requires investigation. Reconcile checks every two hours.
For each held receipt, compare the account, payload and publication time with
the remote timeline. On a confirmed match, record the platform_post_id,
platform_url, reconciled_at and status reconciled in the operational branch.
Only after confirmed non-delivery may an operator change status to pending
and run Publish within the window. Preserve attempts and the idempotency key.
Never retry solely because a search returned no matches. A sealed manifest
blocks changes to the payload or assets. Use a new ID for a new publication.
