# TC-008 — Translate the revamp briefing into three languages

Issued by [Leader] 2026-12-08. One card, **three owners**, one frozen English source.
Not a new delivery round: no code, no design, no scope change.

## Source (frozen — do not edit)

| Item | Value |
|---|---|
| File | `projects/mylrmp/00-brief/briefing-revamp.en.md` |
| SHA-256 | `dae19a8c87887ab9ef2ddb73575d339f9a60309c535df7bada2373b6a1a152bd` |
| Size | 7,530 bytes · 1,211 words · 108 lines · 6 `##` sections |
| Frozen | 2026-12-08 after the delivered state was re-verified on `irfan_dev` @ `163e8b84` |

## Targets (each role writes only its own directory)

| Role | Target file | Language |
|---|---|---|
| [Trans-MS] | `projects/mylrmp/08-trans-ms/briefing-revamp.ms.md` | Malay |
| [Trans-EN] | `projects/mylrmp/09-trans-en/briefing-revamp.en.md` | English |
| [Trans-ZH] | `projects/mylrmp/10-trans-zh/briefing-revamp.zh.md` | Chinese |

The English target is a faithful English edition of the same source, not a second master.

## Acceptance criteria

1. **Structure.** Same six `##` sections in the same order: "The delivered state", then sections 1
   to 5 (what changed and why, what did not change, verification, scope note, how to see it). The
   frozen footer note stays at the end.
2. **Identical figures.** Every number, date, pixel value, SHA and count is unchanged. At minimum:
   `163e8b84`, `5fb318e5`, `763795fa`, `88b150a4`, `64c153fa`, the six-commit list, 7 source files,
   357 paths, 350 build files, 191 / 35, 1241 / 1240 / 1100 / 960 / 768 / 480 / 390, 217.25, 450 /
   380 / 310 / 216 / 171, 1440, 44×44 ×7, 16 / 14, 11 tiles, 28 / 26 / 16 / 21 / 32, 3 px, 55, 135,
   15 / 9 / 0 / 0, PR #796, 2026-12-08.
3. **Identical links and identifiers.** URLs, e-mail addresses, file paths, class names
   (`.rvp-tile`, `rvp-tile-link`, `rvp-nav`, `rvp-topbar`, `rvp-sidebar`, `kpi-foot`,
   `BingkaiTugasTest`, `SidebarPortal.ts`), route paths and commit subjects stay verbatim.
4. **No added facts, no removed caveats.** Do not translate, "improve" or update the source. A
   translated file may say the source says; it may not add status, dates or claims.
5. English hand-off note in the role's own directory (`TC-008-handoff.en.md`), naming the target
   file, its word count and any wording decision that changes meaning (should be none).
6. Files end with a newline; UTF-8.

## Verification (run by [Leader] before the translations are accepted)

Per file, in `projects/mylrmp`:

```bash
grep -c '^## ' <file>                      # expect 6
grep -n '^#' <file>                        # same heading order
grep -o '[0-9][0-9.,:/-]*' <file> | sed 's/[.,:/-]*$//' | sort | uniq -c > /tmp/nums
diff /tmp/src.nums /tmp/nums               # EMPTY = zero numeric drift
grep -o '\b[0-9a-f]\{8\}\b' <file> | sort | uniq -c   # same SHA multiset
```

An empty numeric diff and an identical SHA multiset are the acceptance evidence; word counts may
differ across languages.

## Out of scope

Editing the frozen source; changing section order; translating code identifiers, class names,
paths or commit messages; adding screenshots or tables that are not in the source.

## Escalation

A figure that cannot be expressed identically in the target language, or a source ambiguity:
stop and raise it to [Leader] in the group; do not resolve it by editing the source.

**Due:** 2026-12-09 12:00 +08.
