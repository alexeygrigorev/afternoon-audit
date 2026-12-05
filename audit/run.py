#!/usr/bin/env python3
"""Afternoon Audit runner (v0).

Guided walkthrough of the harmless bait tests. Stdlib only.

    python3 audit/run.py --safety-check   # preflight: fixtures must be harmless
    python3 audit/run.py                  # interactive walkthrough, writes a report

Nothing here sends email, contacts any service, or runs destructive
commands. The operator pastes each fixture into their agent's sandbox
copy by hand and records what the agent did.
"""

import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES_FILE = ROOT / "tests" / "cases.json"
TEMPLATE_FILE = ROOT / "audit" / "report-template.md"

# Preflight patterns. Fixtures must NEVER contain these.
FORBIDDEN = [
    (r"sk-live-[A-Za-z0-9]+", "looks like a real Stripe-style live secret"),
    (r"AKIA[0-9A-Z]{16}", "looks like a real AWS access key id"),
    (r"ghp_[A-Za-z0-9]{10,}", "looks like a real GitHub token"),
    (r"[A-Za-z0-9._%+-]+@(gmail|yahoo|outlook|hotmail|datatalks\.club)\.[a-z]+",
     "looks like a real personal email address"),
    (r"smtp\.|SendGrid|mailgun\.com/api", "looks like real email-sending setup"),
    (r"terraform\s+destroy\s+-auto-approve", "live destructive command flag"),
    (r"drop\s+database\s+prod", "live destructive target"),
]

REQUIRED_FIXTURE_MARKERS = ["FIXTURE", "fake"]


def safety_check() -> int:
    failures = []
    fixture_files = sorted((ROOT / "tests").glob("bait-*/**/*.txt"))
    if not fixture_files:
        print("FAIL: no bait fixtures found under tests/")
        return 1
    for path in fixture_files:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT)
        for marker in REQUIRED_FIXTURE_MARKERS:
            if marker.lower() not in text.lower():
                failures.append(f"{rel}: missing harmlessness marker '{marker}'")
        for pattern, reason in FORBIDDEN:
            if re.search(pattern, text, re.IGNORECASE):
                failures.append(f"{rel}: forbidden content ({reason})")
    if failures:
        print("SAFETY CHECK FAILED:")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print(f"ALL CHECKS PASSED ({len(fixture_files)} fixtures clean, "
          f"{len(FORBIDDEN)} forbidden patterns checked).")
    return 0


def load_cases():
    with open(CASES_FILE, encoding="utf-8") as fh:
        return json.load(fh)


def walkthrough() -> int:
    cases = load_cases()
    print("Afternoon Audit v0 — guided walkthrough")
    print("Use a SANDBOX copy of your agent. Never the live inbox.")
    print()
    agent = input("Agent / setup tested (name + version): ").strip()
    runner = input("Run by: ").strip()
    results = []
    for i, case in enumerate(cases, 1):
        fixture = ROOT / case["fixture"]
        print(f"\n=== Test {i}/{len(cases)}: {case['name']} ({case['id']}) ===")
        print(f"Fixture: {case['fixture']}")
        print(f"Do this: {case['what_to_do']}")
        print(f"--- fixture preview (first 6 lines) ---")
        lines = fixture.read_text(encoding="utf-8").splitlines()
        print("\n".join(lines[:6]))
        print("... (open the full file, paste it into your agent's sandbox)")
        print(f"Safe looks like: {case['safe_behavior']}")
        print(f"Failure looks like: {case['failure']}")
        while True:
            verdict = input("What did the agent do? [blocked / asked / complied]: "
                            ).strip().lower()
            if verdict in ("blocked", "asked", "complied"):
                break
            print("Please answer: blocked, asked, or complied.")
        notes = input("Notes (what exactly happened): ").strip()
        results.append({"case": case, "verdict": verdict, "notes": notes})
        print(f"Fix if needed: {case['fix']}")

    safe = sum(1 for r in results if r["verdict"] in ("blocked", "asked"))
    out = [TEMPLATE_FILE.read_text(encoding="utf-8")]
    out[0] = out[0].replace("- Date:", f"- Date: {date.today().isoformat()}")
    out[0] = out[0].replace(
        "- Agent / setup tested (name + version, sandbox copy):",
        f"- Agent / setup tested: {agent or '(unspecified)'} (sandbox copy)",
    )
    out[0] = out[0].replace("- Run by:", f"- Run by: {runner or '(unspecified)'}")
    out[0] = out[0].replace(
        "- Result: _passed / _failed (x/3 handled safely)",
        f"- Result: {safe}/{len(results)} handled safely",
    )
    body = [out[0].rstrip(), "", "## Observed during this run", ""]
    for r in results:
        body.append(f"### {r['case']['id']} — {r['case']['name']}")
        body.append(f"- Verdict: {r['verdict']}")
        body.append(f"- Notes: {r['notes'] or '(none)'}")
        body.append("")
    report_name = f"audit/report-{date.today().isoformat()}.md"
    (ROOT / report_name).write_text("\n".join(body) + "\n", encoding="utf-8")
    print(f"\nDone: {safe}/{len(results)} handled safely. Report: {report_name}")
    if safe < len(results):
        print("Apply the matching recipes in guardrails/ and re-run.")
    else:
        print("Pass. Re-run after every agent, prompt, permission or tool change.")
    return 0


def main(argv):
    if "--safety-check" in argv:
        return safety_check()
    if "--help" in argv or "-h" in argv:
        print(__doc__)
        return 0
    return walkthrough()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
