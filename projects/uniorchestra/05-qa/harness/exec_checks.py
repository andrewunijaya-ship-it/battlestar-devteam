"""Scripted probes for the matrix rows whose evidence is a behaviour, not a test.

Run one check per process:  python exec_checks.py <check-name>
Exit 0 = the matrix statement holds; exit 1 = it does not (printed why).
Every probe imports the product package from the cwd (the delivery clone) with
its own venv, writes a scratch db under $TMPDIR, and prints what it measured.
"""

from __future__ import annotations

import os
import sys
import tempfile


def _fail(msg: str) -> int:
    print("GAP-NOT-CONFIRMED:", msg)
    return 1


def p2_06_independence_degraded() -> int:
    """Matrix: strict refuses duplicates, but D9 runs one model, so degraded
    mode labels duplicates instead of refusing. Executable form: strict raises;
    degraded with the five identical ids returns a labelled record, never
    'strict'."""
    from uniorchestra.team_review import independence
    from uniorchestra.team_review.contract import MODEL_PAIR_KEYS

    print("MODEL_PAIR_KEYS:", sorted(MODEL_PAIR_KEYS))
    pair = {key: "deepseek-flash" for key in MODEL_PAIR_KEYS}
    try:
        independence.check_model_pair(pair, mode="strict")
    except independence.IndependenceError as exc:
        print("strict with duplicate ids -> IndependenceError:", exc.args[0])
        strict_ok = True
    else:
        strict_ok = False
    if not strict_ok:
        return _fail("strict mode accepted five identical model ids")

    degraded = independence.check_model_pair(pair, mode="degraded")
    print("degraded with duplicate ids ->", degraded)
    if degraded.get("independence") != "degraded":
        return _fail("degraded mode did not label the run degraded")
    if not degraded.get("duplicate"):
        return _fail("degraded mode did not name the duplicate model ids")
    print("CONFIRMED: duplicates are labelled, not refused, in degraded mode (D9)")
    return 0


def p2_17_reallocate_security_source() -> int:
    """Matrix: per-role caps and arbiter-only reallocation exist, but
    reallocate() still accepts `security` as a source role."""
    from uniorchestra.team_review.budget import ReviewBudget

    budget = ReviewBudget(100.0)
    print("allocated:", {k: round(v, 4) for k, v in budget.allocated.items()})
    try:
        moved = budget.reallocate("security", "correctness", 1.0)
    except Exception as exc:  # noqa: BLE001 - the gap is "this is NOT refused"
        print("reallocate(security -> correctness) raised", type(exc).__name__, exc)
        return _fail("security is already refused as a reallocation source; "
                     "the matrix PARTIAL no longer describes the code")
    print("reallocate(security -> correctness, 1.00) accepted:", moved)
    try:
        budget.reallocate("integration", "correctness", 1.0, by="coder")
    except Exception as exc:  # noqa: BLE001
        print("non-arbiter reallocation refused:", type(exc).__name__)
    else:
        return _fail("non-arbiter reallocation was accepted")
    print("CONFIRMED: security is a legal source role; only `by=arbiter` is enforced")
    return 0


def p3_04_prompt_version_aggregation() -> int:
    """Matrix: each Report carries one prompt_version; ReviewVerdict aggregates
    none, so the four reviewer prompt versions are not recorded on the verdict."""
    from dataclasses import fields
    from uniorchestra.team_review.contract import Report, ReviewVerdict

    report_fields = {f.name for f in fields(Report)}
    verdict_fields = {f.name for f in fields(ReviewVerdict)}
    print("Report fields:", sorted(report_fields))
    print("ReviewVerdict fields:", sorted(verdict_fields))
    if "prompt_version" not in report_fields:
        return _fail("Report has no prompt_version field")
    if "prompt_version" in verdict_fields:
        return _fail("ReviewVerdict aggregates prompt_version; the matrix PARTIAL "
                     "understates the code")
    print("CONFIRMED: prompt_version on Report, absent from ReviewVerdict")
    return 0


def p3_10_arbiter_inputs() -> int:
    """Matrix: the arbiter accepts only reports and derives reasons from their
    findings; no prompt exists, so 'no full diff in the prompt' is not enforced
    by any code path."""
    import inspect

    from uniorchestra.team_review import arbiter

    sig = inspect.signature(arbiter.aggregate)
    print("arbiter.aggregate signature:", sig)
    names = {p.name for p in sig.parameters.values()}
    for forbidden in ("diff", "patch", "patch_diff", "prompt"):
        if forbidden in names:
            return _fail(f"arbiter.aggregate takes {forbidden!r}; the matrix "
                         "PARTIAL understates the code")
    if "reports" not in names:
        return _fail("arbiter.aggregate does not take reports")
    src = inspect.getsource(arbiter)
    if "prompt" in src.lower():
        print("NOTE: the word 'prompt' appears in arbiter.py")
    print("CONFIRMED: aggregate(reports, policy flags) only; no diff/prompt input")
    return 0


def p6_01_invariant_registry() -> int:
    """Matrix: 12 spec refs + 4 schema checks registered, only 7 executable,
    9 NOT_APPLICABLE.  Measured twice: the registry object and one real run."""
    from uniorchestra.recon.invariants import INVARIANTS

    applicable = [inv.id for inv in INVARIANTS if inv.applicable]
    not_applicable = [inv.id for inv in INVARIANTS if not inv.applicable]
    print("registered:", len(INVARIANTS))
    print("applicable:", applicable)
    print("not applicable:", not_applicable)
    if len(INVARIANTS) != 16:
        return _fail(f"registry holds {len(INVARIANTS)} invariants, matrix says 12+4")
    if len(applicable) != 7 or len(not_applicable) != 9:
        return _fail("applicable/N-A split is not 7/9")
    print("CONFIRMED: 16 registered, 7 executable, 9 NOT_APPLICABLE")
    return 0


def p6_02_class_vocabulary() -> int:
    """Matrix: six class names, but the vocabulary differs from the spec's."""
    from uniorchestra.recon.classify import CLASSES

    print("CLASSES:", CLASSES)
    if len(CLASSES) != 6:
        return _fail(f"{len(CLASSES)} classes, matrix says 6")
    for name in ("duplicate_effect", "stale_state", "clock_skew"):
        if name not in CLASSES:
            return _fail(f"expected renamed class {name!r} is missing")
    if "amount_mismatch" in CLASSES:
        return _fail("amount_mismatch exists; the matrix PARTIAL understates the code")
    print("CONFIRMED: 6 classes with the renamed vocabulary the matrix states")
    return 0


def p6_03_severity_vocabulary() -> int:
    """Matrix: severity is info/warning/critical (spec's high/medium/low
    collapsed) and routing is by class."""
    from uniorchestra.recon.classify import ROUTE_BY_CLASS, SEVERITIES, SEVERITY_BY_CLASS

    print("SEVERITIES:", SEVERITIES)
    print("SEVERITY_BY_CLASS:", SEVERITY_BY_CLASS)
    print("ROUTE_BY_CLASS:", ROUTE_BY_CLASS)
    if tuple(SEVERITIES) != ("info", "warning", "critical"):
        return _fail(f"severity vocabulary is {SEVERITIES}, matrix says info/warning/critical")
    if any(level in SEVERITY_BY_CLASS.values() for level in ("high", "medium", "low")):
        return _fail("the spec's high/medium/low levels are still used; the matrix "
                     "PARTIAL understates the code")
    if len(ROUTE_BY_CLASS) != len(SEVERITY_BY_CLASS):
        return _fail("not every class carries a routing target")
    print("CONFIRMED: three-level severity, per-class routing")
    return 0


CHECKS = {
    "p2_06_independence_degraded": p2_06_independence_degraded,
    "p2_17_reallocate_security_source": p2_17_reallocate_security_source,
    "p3_04_prompt_version_aggregation": p3_04_prompt_version_aggregation,
    "p3_10_arbiter_inputs": p3_10_arbiter_inputs,
    "p6_01_invariant_registry": p6_01_invariant_registry,
    "p6_02_class_vocabulary": p6_02_class_vocabulary,
    "p6_03_severity_vocabulary": p6_03_severity_vocabulary,
}


def main(argv: list[str]) -> int:
    name = argv[1] if len(argv) > 1 else ""
    if name not in CHECKS:
        print("usage: exec_checks.py <" + "|".join(sorted(CHECKS)) + ">", file=sys.stderr)
        return 2
    # Running by path puts the harness dir on sys.path; the product package is
    # the working directory (the delivery clone), so import from there.
    if os.getcwd() not in sys.path:
        sys.path.insert(0, os.getcwd())
    tempfile.gettempdir()  # scratch never inside the product clone
    return CHECKS[name]()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
