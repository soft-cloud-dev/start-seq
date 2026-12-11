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
