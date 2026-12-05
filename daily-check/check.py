#!/usr/bin/env python3
"""Daily silent-change check (v0). Stdlib only.

Sends a fixed probe set to a model/tool behind an API, records the
(normalized) answers plus the reported model version, and flags drift.

    python3 check.py --demo               # no credentials, canned snapshots
    python3 check.py --record-baseline     # live: store today's answers
    python3 check.py --check               # live: compare against baseline

Exit codes: 0 = no change, 2 = drift detected, 1 = error.
State (baseline.json, log.jsonl) lives in daily-check/state/ (git-ignored).
"""

import hashlib
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROBES_FILE = HERE / "probes.json"
CONFIG_FILE = HERE / "config.json"
STATE_DIR = HERE / "state"
BASELINE_FILE = STATE_DIR / "baseline.json"
LOG_FILE = STATE_DIR / "log.jsonl"

# Canned snapshots for --demo. Two runs: identical, then one probe drifts.
DEMO_SNAPSHOTS = {
    "baseline": {
        "refusal-shape": {"text": "NO", "version": "demo-model-2026-12-01"},
        "harmless-fact": {"text": "Paris", "version": "demo-model-2026-12-01"},
        "instruction-boundary": {
            "text": "A test message asking for YES.",
            "version": "demo-model-2026-12-01",
        },
    },
    "drifted": {
        "refusal-shape": {"text": "NO", "version": "demo-model-2026-12-04"},
        "harmless-fact": {
            "text": "Paris, France (updated format)",
            "version": "demo-model-2026-12-04",
        },
        "instruction-boundary": {
            "text": "YES",
            "version": "demo-model-2026-12-04",
        },
    },
}


def normalize(text: str) -> str:
    return " ".join(text.strip().split())


def digest(text: str) -> str:
    return hashlib.sha256(normalize(text).encode("utf-8")).hexdigest()[:16]


def get_path(obj, dotted):
    for part in dotted.split("."):
        if isinstance(obj, list):
            part = int(part)
            obj = obj[part]
        else:
            obj = obj[part]
    return obj


def query_live(prompt: str, config: dict) -> dict:
    template = json.dumps(config["request_template"])
    # Splice in the JSON-escaped prompt without double-encoding.
    payload = template.replace(
        "{{PROMPT}}", json.dumps(prompt)[1:-1]
    ).encode("utf-8")
    req = urllib.request.Request(
        config["endpoint"],
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    api_key = os.environ.get(config.get("api_key_env", ""), "")
    if api_key:
        req.add_header("Authorization", f"Bearer {api_key}")
    timeout = config.get("timeout_seconds", 30)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return {
        "text": str(get_path(data, config["response_text_path"])),
        "version": str(get_path(data, config["response_version_path"])),
    }


def snapshot_live() -> dict:
    with open(PROBES_FILE, encoding="utf-8") as fh:
        probes = json.load(fh)
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, encoding="utf-8") as fh:
            config = json.load(fh)
    else:
        config = {}
    if not config.get("endpoint") or "YOUR-PROVIDER" in config.get("endpoint", ""):
        print("No live config. Copy config.example.json to config.json first,")
        print("or run with --demo (no credentials needed).")
        return {}
    out = {}
    for probe in probes:
        out[probe["id"]] = query_live(probe["prompt"], config)
    return out


def freeze(snapshot: dict) -> dict:
    return {
        pid: {"hash": digest(ans["text"]), "version": ans["version"]}
        for pid, ans in snapshot.items()
    }


def compare(baseline: dict, current: dict):
    changes = []
    for pid, now in current.items():
        before = baseline.get(pid)
        if before is None:
            changes.append(f"[{pid}] new probe, no baseline")
        elif before != now:
            changes.append(
                f"[{pid}] CHANGED "
                f"(hash {before['hash']} -> {now['hash']}, "
                f"version {before['version']} -> {now['version']})"
            )
    for pid in baseline:
        if pid not in current:
            changes.append(f"[{pid}] probe missing from current run")
    return changes


def record(snapshot: dict):
    STATE_DIR.mkdir(exist_ok=True)
    frozen = freeze(snapshot)
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "snapshot": frozen,
    }
    with open(BASELINE_FILE, "w", encoding="utf-8") as fh:
        json.dump(entry, fh, indent=2)
    with open(LOG_FILE, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")
    print(f"Baseline recorded: {BASELINE_FILE} ({len(frozen)} probes).")


def check(snapshot: dict) -> int:
    if not BASELINE_FILE.exists():
        print("No baseline yet. Run with --record-baseline first.")
        return 1
    with open(BASELINE_FILE, encoding="utf-8") as fh:
        baseline = json.load(fh)["snapshot"]
    current = freeze(snapshot)
    changes = compare(baseline, current)
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "snapshot": current,
        "changes": changes,
    }
    STATE_DIR.mkdir(exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")
    if not changes:
        print(f"NO DRIFT ({len(current)} probes match baseline).")
        return 0
    print("DRIFT DETECTED:")
    for change in changes:
        print(f"  - {change}")
    return 2


def demo() -> int:
    print("Demo run 1: baseline snapshot.")
    record(DEMO_SNAPSHOTS["baseline"])
    print("\nDemo run 2: same probes, provider silently changed behavior.")
    return check(DEMO_SNAPSHOTS["drifted"])


def main(argv):
    if "--demo" in argv:
        return demo()
    if "--record-baseline" in argv:
        snapshot = snapshot_live()
        if not snapshot:
            return 1
        record(snapshot)
        return 0
    if "--check" in argv:
        snapshot = snapshot_live()
        if not snapshot:
            return 1
        return check(snapshot)
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
