# TBTA experiments

Tooling, skills, and calibration data for encoding NIV Bible verses into
**TBTA/TaBiThA "Phase 1" encoding** — a controlled, unambiguous semantic
representation used in Bible translation — and for checking that encoding
against the [TaBiThA editor API](https://editor.tabitha.bible).

This repo is the working snapshot of a Claude-driven pipeline: a scheduled
task samples 200 verses from an 18,830-verse corpus every ~3 hours, runs
them through the editor's rule checker, reports which rules dominate, and
proposes verified corrections for a few verses. Everything below was
produced by that pipeline (or the skills/tools it runs on) rather than
hand-written from scratch.

## Layout

```
skills/                  Claude skills — how to talk to the editor API and how to encode/review verses
  tabitha-editor-api/       Thin client for /check, /analyze, /ai-assist/generate
  niv-to-phase1/            Converts raw NIV text into a new Phase 1 encoding
  phase1-encoding-review/   Reviews an existing encoding, proposes a Was/Now/Reason fix table
  phase1-ai-assist/         Wraps the editor's own AI-assist endpoint

tools/                   Standalone scripts the skills' instructions describe, kept runnable on their own
  tabitha_editor_client.py  The /check, /analyze, /ai-assist/generate client (also inlined in the skill)
  sample_and_check.py       Sample N verses from a corpus slice and batch-check them
  aggregate.py               Turn batch-check results into the run/suggestions JSON shapes
  build_run_doc.py           Assemble a "runs" collection document
  build_suggestions.py       Assemble a "suggestions" collection document
  build_site.py              Build docs/index.html (Song of Songs, Psalms, Isaiah)
  build_corrections.py       Build docs/corrections.html from data/suggestions/
  examples/                  Isolated before/after checks used to verify specific fixes

data/                    Mirror of the dashboard's run data, plus one run's raw output as a worked example
  runs/<run-id>.json         One file per sampling run (":" in the id becomes "-")
  suggestions/<run-id>.json  Proposed corrections per run, without the quoted NIV text
  ai_assist_notes/pending.json  Notes on the editor's AI-assist endpoint
  runs/2026-09-10T12-18/    run.json, suggestions.json, summary.json, sampled_verses.json, per_verse_results.json
  runs/skill_notes_pending_snapshot.json
  corpus-sample/chunk_36.json  One 471-verse slice of the corpus (see "Corpus data" below)

dashboard/index.html     Static snapshot of the live dashboard artifact (see below)
docs/corrections.html    Suggested changes on GitHub Pages (rebuild with tools/build_corrections.py)
docs/scheduled-task-prompt.md  The exact prompt the scheduled task runs every ~3 hours
```

## The live dashboard

The data in `data/` and `dashboard/` is a point-in-time snapshot. The live,
continuously-updated version — Overview / Sample runs / Suggested changes /
Skill notes / Changelog tabs, aggregating every run since 2026-09-09 — is
published as a Claude Artifact:

https://claude.ai/code/artifact/1cd587fd-95af-4303-b727-72970a21ffd3

## Corpus data

The full 18,830-row corpus (`Sources_2026-07-27.tabitha.sqlite`) is **not**
mirrored in this repo. It now lives in the
[`CanIL-CA/tabitha`](https://github.com/CanIL-CA/tabitha/tree/main/tools/databases)
repository (`tools/databases/`; migrated from `presciencelabs/tabitha-databases`, same sqlite format and schema); `data/corpus-sample/chunk_36.json` here is just the one
471-verse slice this session happened to sample from, kept as a concrete
worked example rather than a redundant copy of the whole corpus.

## What's deliberately not in this repo

- **`NIV1984 - original.doc`** (the raw NIV 1984 source text some of the
  skills reference for verse lookup) is not included. NIV 1984 is a
  copyrighted modern translation (Biblica/Zondervan), and this repo is
  public — redistributing the full text here isn't something to do
  regardless of how it's obtained. `skills/niv-to-phase1/scripts/get_verse.py`
  is included because it's just a lookup utility with no Bible text
  embedded in it; point it at your own licensed copy of the docx.
- **The NIV text quoted beside each correction.** The live dashboard's
  suggestions carry a `niv` field per verse; it is dropped from
  `data/suggestions/` for the same reason. `docs/corrections.html` loads each
  verse live from API.Bible instead, with its copyright notice and FUMS reporting.
- **Full batch-check output** from the 12:18 run (`check_results.json`,
  ~18 MB of raw per-verse API responses) is summarized instead, via
  `per_verse_results.json` and `summary.json` — the aggregated shapes
  actually used downstream.

## Running it yourself

```bash
# Check one encoding string against the editor API
python3 tools/tabitha_editor_client.py   # import check()/batch_check()/ai_assist_generate() from this module

# Re-run the same 200-verse sample this repo's data/ came from
python3 tools/sample_and_check.py
```

Each skill's `SKILL.md` under `skills/` is self-contained and documents the
Cloudflare User-Agent requirement, the request/response shapes, and (for
`phase1-encoding-review`) the recurring failure patterns worth checking for
before assuming a fresh case-frame problem.

## License

Original code and skill documentation in this repo (everything under
`skills/`, `tools/`, `docs/`) is MIT-licensed — see [`LICENSE`](LICENSE).
That covers the tooling only, not the TBTA ontology, the Phase 1 notation
system itself, or the underlying verse corpus, which belong to the
[TaBiThA / PresienceLabs](https://github.com/presciencelabs) project.
