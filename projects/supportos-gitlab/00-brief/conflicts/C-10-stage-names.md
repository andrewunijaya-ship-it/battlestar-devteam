# C-10 — Stage names are credited to D-371, which names stages, not these actions

**Severity: low** · status: open — doc

## The statement

> Nama peringkat ikut main terkini (**D-371**)

The document then speaks in actions: "Tiket → **Triage**", "**Override** → Risk tier → **Save & pin**".

## The rule

D-371 (`docs/DECISIONS.md:8372`, 2026-11-19) fixes the **journey stage** labels (English / Malay): Received / Diterima, Reviewing / Dalam Semakan, Quick Check / Semakan Awal, Fixing / Sedang Dibaiki, Approval / Kelulusan, Final Check / Semakan Akhir, Done / Selesai, plus Client Admin Checks / Disemak Admin Pelanggan, Being Resolved / Sedang Diselesaikan, Client Tries It / Pelanggan Mencuba.

Triage and Override are not stages: they are the two buttons on the triage panel (`resources/js/Components/Tickets/TriagePanel.vue:70-125` — "Override" opens the editor, "Save & pin" submits, and saving pins the labels via `triage_locked`). Where actions sit is D-417/D-418 (every action under its next step).

## Evidence

`TriagePanel.vue:119-125` contains the literal `Save &amp; pin`; D-371's stage list contains neither word.

## Why it matters

A reader comparing the document to the running product sees stage words in the stepper and action words on the card, and the footnote tells them both are D-371. They are two different surfaces governed by two different records.

## Resolution

"Stage names follow D-371; action placement follows D-417/D-418." Two citations, one sentence.
