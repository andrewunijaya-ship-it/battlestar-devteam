# CR — MYDLV-0001: the error path returns a 500 instead of a message

**Correction, 2026-12-11.** The first version of this CR was written against `Downloads/mydlv_cr-main`, which is **not**
the deployed tree. Its patch now sits in `obsolete/mydlv-0001-wrong-tree.patch` and is void: that copy has no `catch`, no
transaction and no view file, so the patch fixed a shape the real code does not have. The authoritative tree is
`Downloads/mydlv_cr-main_prod_ghost/mydlv_cr-main_prod_ghost`, and against it **proposal #87 is correct and applies**.

Evidence, all reproducible:

| Check | Result |
|---|---|
| `git apply --check` of #87's diff against the prod_ghost controller | **exit 0** |
| `php -l` after applying | no syntax errors |
| Diff size | 27 insertions, 13 deletions |
| `try { … beginTransaction() … }` | lines 319–320, commit at 635 |
| guard rollback + throw | lines 497–499 |
| `catch (\Exception)` → unconditional `rollBack()` | lines 661–663 |
| counter filtered by `DATE_FORMAT(reap_datefrom,'%Y%m')` | line 483 |

## The defect, in one paragraph

`actionSaveFormData()` opens a transaction; on the "no station code" path the guard calls
`Yii::$app->db->transaction->rollBack()` and then throws. By the time `catch (\Exception)` runs, `Yii::$app->db->transaction`
is null, and the catch calls `rollBack()` on it again — a PHP fatal. The AJAX request gets a 500 page, jQuery's `error`
callback fires, and the reporter sees the generic red dialog instead of the message the guard was written to produce.
That is the shape of "error semasa klik button submit pada penyata bulan oktober 2026", and it is why the ticket carried
no usable error text: the error was never delivered.

## Recommendation: split it in two

The patch bundles a bug fix with a numbering change, which is very likely why it was rejected as "CR" with no technical
reason recorded.

**CR-A — ship now (error handling only, no change on the success path)**

- `catch (\Exception)` → `catch (\Throwable)`;
- roll back only if the transaction is still active:
  `$t = Yii::$app->db->transaction; if ($t !== null && $t->isActive) { $t->rollBack(); }`;
- move the `empty($app) || empty($app->aiap_primarydepaturecode)` test ahead of the property read;
- keep `Yii::error()` and the `MESSAGE` return — they are what make the next failure diagnosable.

Effect: the user receives "No Station Code Specify Tax Return No Cannot Be Generate" (or whichever branch fired) instead
of a dead button, and support can act without a developer.

**CR-B — route through a change request (numbering)**

- counter keyed on `reap_period` instead of the user-typed `reap_datefrom` (line 483);
- unique index on `reap_registrationno` (`m261209_000000_add_unique_index_to_reap_registrationno.php`, refuses to run if
  duplicates exist) plus a retry on duplicate key. An existence loop alone cannot stop two concurrent submits reading the
  same `MAX`.

Effect: reference numbers stop colliding for a station + month. It changes which number a statement receives — a business
rule, hence the CR.

## Verification (harness)

```bash
cd 03-dev/mydlv-repro
export MYDLV_SRC=/c/Users/Admin/Downloads/mydlv_cr-main_prod_ghost/mydlv_cr-main_prod_ghost
./run.sh src && ./run.sh up
./run.sh before     # seed --no-station; expect 500 / empty body      (reproduces the ticket)
git apply <CR-A.patch>                    # inside ./src
./run.sh after      # seed --no-station; expect 200 + STATUS ERROR + the guard message
./run.sh happy      # station code present; expect 200 + STATUS OK + TAXNO
```

Acceptance is the pair: **before = 500 / empty**, **after = 200 + a message a person can act on**.

## Status

- #87's patch: **verified applicable**, but bundled, and never run against a reproduction. Do not merge it as one blob.
- `obsolete/mydlv-0001-wrong-tree.patch`: audit trail only. Do not apply.
- `m261209_…php`: schema change; DBA review and a maintenance window, not CI.
- CR-A / CR-B are not generated yet — that is the next step if you want it.
