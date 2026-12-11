# TC-032 · P5 batch C — calibration and budget presentation (10 ACs)

- slug: uniorchestra, id: TC-032, owner [Dev]
- raised [Leader] 2026-12-11, batch C (needs TC-031 view + the ledger that already exists)
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## Rows

| AC | Requirement |
|---|---|
| `AC-P5-08` | 2.G badge: a sampled decision shows `🔍`, `false_negative` in red. |
| `AC-P5-09` | Auto expand: the calibration section auto-expands on `false_negative`. |
| `AC-P5-10` | Dashed frame: calibration nodes framed in the chain view. |
| `AC-P5-11` | L0 no row: `budget_realloc` occupies no main-chain row. |
| `AC-P5-14` | Overrun highlight: `used > allocated` renders `⚠ 超额`. |
| `AC-P5-15` | Source marked: the source agent shows `← 被挪用 $X`. |
| `AC-P5-16` | Two transfers visible: integrator overdraft + reserve top-up shown completely. |
| `AC-P5-17` | Failure visible: `realloc_failed` shows reason + downgrade. |
| `AC-P5-18` | Standalone view: a budget view shows the cross-job picture. |
| `AC-P5-20` | Audit link: the transfer links to `cost_ledger.llm.routed`. |

## Build

1. Extend the existing fold/view module: badges are derived from ledger rows already stored
   (`ledger_sample`, `ledger_blind_review`, budget transfer decisions), never recomputed at render time.
2. **Budget source of truth** — TC-029 introduced per-role allocations and `budget_realloc`. Render from
   those decisions: an overrun badges the role, a transfer draws the `← 被挪用` annotation on the source,
   a failed transfer shows reason + the downgrade actually applied.
3. **Standalone `/budget`** — cross-job table (job, role, allocated, used, transfers in/out, overrun) with
   a window filter; this is AC-P5-18 and the only page that is not correlation-scoped.
4. **Audit links** — every transfer cell links to the exact decision row (`/decisions/{seq}`) that recorded
   the cost event; the link target shows stage, reason, amount and timestamp.
5. Chinese strings (`超额`, `被挪用`) are rendered as spec'd — they are identifiers in the source documents;
   keep them verbatim and add an English gloss in `title=`.

## Tests

Badge present/absent per ledger state; `false_negative` renders red and auto-expands; a `budget_realloc`
produces no main-chain row but appears in the calibration section; overrun badge at `used = allocated + 1`
and not at equality; transfer annotation amount matches the decision; `/budget` totals equal the sum of
decisions for the window; every audit link resolves to an existing decision (`/decisions/{seq}` 200).

## Acceptance

AC1 ten rows mapped to assertions. AC2 no number is computed twice: page totals equal DB sums in a test.
AC3 links resolve. AC4 suite green. AC5 screenshots of the badge, the overrun, the transfer and `/budget`.
