# TC-033 · P5 batch D — multi-mode timeline (12 ACs)

- slug: uniorchestra, id: TC-033, owner [Dev]
- raised [Leader] 2026-12-11, batch D (last P5 batch; needs TC-032 calibration rows)
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## Rows

| AC | Requirement |
|---|---|
| `AC-P6-09` | Automatic pause: a critical alert pauses automation, resumes after fix + 2 clean runs. |
| `AC-P6-10` | Root-cause analysis in the monthly report. |
| `AC-P6-11` | Mode A default: 2.G opens on the single chain, no calibration chain. |
| `AC-P6-12` | Inline badge: `🔍` after the decision, no extra line. |
| `AC-P6-13` | Mode B: clicking the badge expands the calibration chain, dashed/indented. |
| `AC-P6-14` | `false_negative` auto-expands in mode B and can be collapsed. |
| `AC-P6-15` | Mode C: global timeline of all correlations + calibration by time. |
| `AC-P6-16` | Current correlation highlighted in mode C. |
| `AC-P6-17` | Filter by `reviewer` / `prompt_version` / `classification` / window. |
| `AC-P6-18` | Jump from calibration events to decision / blind review / action. |
| `AC-P6-19` | No duplicated data: the calibration chain references IDs only. |
| `AC-P6-20` | Performance: mode C, 90 days, 1000 events, < 2 s. |

## Build

1. **Modes** — one page, three renderings, `?mode=A|B|C` with A default. A = today's chain. B = A plus a
   dashed calibration rail beside sampled decisions. C = a time axis of all correlations with calibration
   ticks, current correlation highlighted.
2. **Reference discipline (AC-P6-19)** — the calibration rail carries ids only (`seq`, `verdict_id`,
   `sample_id`); it must not embed a copy of decision text. Test: the rendered rail for a sample contains
   no decision `reason_code` string, only its `seq`.
3. **Performance (AC-P6-20)** — generate 1000 calibration events across 90 days in a fixture, render mode C,
   measure server-side render time; must be < 2 s on this host, and the query must be one indexed scan
   (no N+1: assert the SQL statement count, not just the wall clock).
4. **Auto-pause (AC-P6-09)** — a `critical` alert sets `automation.paused=true` with the alert id; resume
   requires the alert resolved **and** two consecutive clean QA-style runs recorded. Resume without them
   is a typed refusal naming what is missing.
5. **Root cause in the monthly report (AC-P6-10)** — `report monthly` gains a `root_cause` section: the
   dominant `reason_code` per stage over the window, its share, and the two example correlations; computed
   from decisions, no model call.

## Tests

Mode default = A; badge inline with no extra row; mode B shows dashed rail and collapses; mode C highlights
the active correlation and filters by reviewer/prompt_version/classification/window; 1000-event fixture
renders < 2 s with a bounded statement count; auto-pause refuses resume with 0 or 1 clean run and accepts
with 2; monthly `root_cause` numbers equal a direct decision-table aggregate.

## Acceptance

AC1 twelve rows mapped to assertions. AC2 the perf row is measured, with the fixture and the number pasted.
AC3 statement count bounded (no N+1). AC4 suite green. AC5 screenshots of modes A, B and C.
