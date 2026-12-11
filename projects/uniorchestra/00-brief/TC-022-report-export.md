# TC-022 · Monthly calibration report + decision-log export (unblocked work)

- slug: uniorchestra
- id: TC-022
- owner: [Dev] (opencode)
- raised: 2026-12-10 by [Leader] — closes Phase 4 gaps that need no owner decision
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## Why

`ledger/metrics.py` can compute a monthly report and `decisions.py` can list rows, but neither is
reachable outside Python. Phase 4's exit needs a report a human can open without writing code, and an
audit export that does not require the app to be running. Two CLI commands, no new concepts.

## Scope

1. `python -m uniorchestra report monthly [--window YYYY-MM] [--db PATH] [--out PATH]`
   - calls the existing `monthly_report(window)`; writes JSON to `--out` (default
     `reports/calibration-<window>.json`) and prints a five-line human summary
     (samples, agreement, weighted agreement, false negatives, actions, rollbacks).
   - refuses to invent data: a window with no samples prints `no samples in window` and exits 0
     without writing a file.
   - `--window` defaults to the previous calendar month; an unparseable value exits 2.
2. `python -m uniorchestra export decisions [--since ISO] [--until ISO] [--format jsonl|csv] [--out PATH]`
   - streams decision rows in `seq` order, includes `seq, at, correlation_id, stage, reason_code,
     project_id, prev_hash, hash` and the inputs JSON as a single column.
   - default `--out -` writes to stdout; JSONL is one object per line, CSV uses `csv` with a header.
   - never rewrites or re-hashes: the export is a read of the chain, and `verify_chain` must still pass
     after a round-trip import (which is out of scope — the export is one-way).
3. Tests `tests/test_report_and_export.py`:
   - monthly with samples -> file written, JSON parses, totals match the ledger query;
   - monthly with no samples -> no file, exit 0, message;
   - bad window -> exit 2, no file;
   - export jsonl -> line count equals `decisions` row count, order by `seq`, hashes present;
   - export csv -> header plus rows, quoting safe for an inputs field containing a comma and a quote;
   - export with `--since/--until` filters correctly;
   - a decision with unicode inputs survives both formats.

## Acceptance criteria

- AC1: `report monthly` produces a file and a summary whose numbers match the ledger.
- AC2: an empty window is reported as empty, not as zeros dressed up as data.
- AC3: `export decisions` is faithful: row count, order, hashes, and unicode intact.
- AC4: full suite green (428 + new).

## Out of scope

PDF/HTML rendering, trend charts, import/restore, scheduling (no monitoring is configured for this
project — D15).
