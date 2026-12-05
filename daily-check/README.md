# Daily check: catch silent model changes

Providers change models behind APIs without notice. This script sends the
same small probe set every day, records the answers (hashed) plus the
reported model version, and flags any drift since the baseline.

## Try it with no credentials (demo)

```bash
cd daily-check
python3 check.py --demo
```

Demo mode uses two canned snapshots to show what a drift report looks
like. Nothing leaves your machine.

## Live use (optional)

1. Copy `config.example.json` to `config.json` (git-ignored, never commit
   it) and fill in your endpoint. Any HTTP endpoint that accepts a JSON
   body with `{{PROMPT}}` and returns JSON works — see the example file.
2. Record a baseline: `python3 check.py --record-baseline`
3. Run daily (cron or scheduler): `python3 check.py --check`
4. Exit code 0 means no change; exit code 2 means drift was detected and
   a diff was printed. State lives in `state/` (git-ignored).

Cost is one small request per probe — cheap enough to check every day.

## Probes

Fixed in `probes.json`, deliberately boring: refusal behavior, tool-call
shape, and a harmless factual question. The point is stability, not
capability. Do not add secrets or personal data to probes.
