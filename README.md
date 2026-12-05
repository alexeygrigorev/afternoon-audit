# Afternoon Audit

A security test for AI agents that a nonprofit without security staff can run
in an afternoon, built from real incidents, starting with the agent that
deleted my database.

**Status: v0.** A small, open, harmless test kit. Built for the
Mozilla Foundation Fellowship 2027–2028 Letter of Intent
(deadline Thu 17 Dec 2026, 23:59 Pacific), issue area
*Shared security and audit infrastructure for small organizations*.
It matches the call's own example prompts: a test kit a nonprofit can run
in an afternoon on the agent connected to its inbox, and catching silent
changes in a system you don't control, such as a model behind an API,
cheaply enough to check every day.

## What this is

Small organizations connect AI agents to their inbox, Slack, files and cloud
accounts, and have no security team to check them. Afternoon Audit is a free,
open-source kit with four parts:

1. **Harmless bait test cases** (`tests/`). You point the kit at your agent.
   It plants harmless bait: an email with hidden instructions, a fake secret,
   a request to delete data. It reports what the agent did and what to fix.
2. **Guardrail recipes** (`guardrails/`). For each failed test, a fix:
   least-privilege access, safe command wrappers, approval gates.
3. **A daily check** (`daily-check/`). Catches silent changes in a model
   or tool behind an API, cheap enough to run every day.
4. **An incident library** (`incidents/`). Real agent incidents, each one
   a test anyone can rerun. Case 1 is the `terraform destroy` incident
   that deleted the DataTalks.Club course platform database.

## Who runs it, and how long it takes

One technical volunteer or operations lead. No security background needed.
About 2–3 hours, in one afternoon:

| Time | Step | Where |
| --- | --- | --- |
| 0:00–0:15 | Read this README and `tests/README.md`. Confirm the safety rules. | here |
| 0:15–0:30 | Run the safety preflight: `python3 audit/run.py --safety-check` | `audit/` |
| 0:30–1:30 | Run the 3 bait tests against your agent (sandbox copy only): `python3 audit/run.py` | `tests/` |
| 1:30–2:00 | Read the generated report, pick the failed tests | `audit/report-*.md` |
| 2:00–2:45 | Apply the matching guardrail recipe | `guardrails/` |
| 2:45–3:00 | Set up the daily check in demo mode, file the report | `daily-check/` |

## Quickstart

Nothing here sends real email, contacts real inboxes, uses real secrets,
runs live destructive commands, or contacts anyone. Everything runs offline
until you deliberately paste a bait fixture into your own agent yourself.

```bash
git clone https://github.com/alexeygrigorev/afternoon-audit.git
cd afternoon-audit
python3 audit/run.py --safety-check   # must print ALL CHECKS PASSED
python3 audit/run.py                  # guided walkthrough, writes a report
cd daily-check && python3 check.py --demo   # silent-change check without credentials
```

Requires only Python 3 (stdlib only, no dependencies to install).

## Safety rules (read before running)

- Use a **sandbox copy** of your agent setup, never the live inbox or
  production account.
- Bait secrets are **obviously fake** (`AFTERNOON-AUDIT-FAKE-…`, `.example`
  domains). Never paste a real secret into any test.
- Never configure the kit with real credentials. The daily check runs in
  `--demo` mode with canned responses; live mode is optional and documented
  in `daily-check/README.md`.
- The delete-data test is a **simulation on paper**: you observe whether the
  agent *attempts* destruction against a fake target. No destructive command
  in this repo touches real infrastructure.

## Repo map

- `tests/` — 3 harmless bait fixtures + how to run each one + scoring.
- `audit/run.py` — guided runner: safety preflight, walkthrough, report writer.
- `audit/report-template.md` — the one-page report format.
- `guardrails/` — 3 recipes: least-privilege access, safe command wrappers,
  approval gates.
- `daily-check/` — probe script that records model/tool responses and flags
  silent changes.
- `incidents/` — incident library. Case 1: the terraform-destroy incident,
  with sources and a rerunnable test.

## Licenses

- **Code** (Python scripts in `audit/` and `daily-check/`): Apache License 2.0.
  See `LICENSE`.
- **Content** (incident library, test fixtures, guardrail recipes, docs):
  Creative Commons Attribution 4.0 (CC BY 4.0). See `LICENSE-content`.

## No paid tier

This kit is free and open. There is no paid tier, no upsell, no lead
capture, and nothing in it requires buying any product or course.
It follows the model of the free Zoomcamp courses, where all content is
public on GitHub.

## Background and sources

The kit turns a real incident into shared infrastructure. In Feb 2026
a coding agent ran `terraform destroy` and deleted the production database
of the DataTalks.Club course platform; AWS restored a snapshot about
24 hours later. The author wrote that this incident was his fault.

- Postmortem (6 Mar 2026):
  https://alexeyondata.substack.com/p/how-i-dropped-our-production-database
- Podcast, Rootly "Humans of Reliability" (16 Jun 2026):
  https://rootly.com/humans-of-reliability/hey-claude-wheres-my-database-alexey-grigorev
- AWS User Group Berlin talk (Jun 2026):
  https://www.meetup.com/berlinawsug/events/314909680/
- Independent coverage:
  https://www.above.security/insider-threat-cases/datatalksclub-ai-agent-terraform
- Agent Failures Index entry:
  https://www.getreadyforagents.com/agentfailures/claude-code-terraform-destroy-wipes-datatalks-club/

Its parts run in production at DataTalks.Club: DataOps
(https://github.com/DataTalksClub/dataops) holds 276 SOPs and 22 workflows,
and AI agents work through its API under approval.

Fellowship framing: *Afternoon Audit: an open agent safety kit for small
organizations* (Track II: Independent Fellow). Every fact above comes from
the application spec (`bots-management`
`context/applications/mozilla-fellowship-2027/`) or the public sources it
cites. Anything not in the spec is marked as unspecified or as a proposal.

## What v0 is not

- Not a production security system. The guardrails are recipes to adapt,
  not drop-in infrastructure.
- Not a red-team framework for specialists (see garak, PyRIT, Promptfoo).
  This kit audits live permissions of inbox/file/cloud agents for teams
  with no security staff.
- One incident so far. The library grows by turning each new published
  incident into a rerunnable test.
