# Recovery Check

Processes and frameworks that let small teams run agents in production with
access control per task, access escalation when needed, and verified recovery
from backups when things go wrong.

**Status: v0.** The first public pieces of the framework, free and open.
Built for the Mozilla Foundation Fellowship 2027–2028 Letter of Intent
(deadline Thu 17 Dec 2026, 23:59 Pacific), Track II: Independent Fellow,
issue area *Sovereign AI, public infrastructure and maintenance*.

## Why this exists

In February 2026 I let a coding agent work in production. It ran
`terraform destroy` and deleted our course platform database. I had backups,
but they were deleted alongside the database. It took more than a day to
recover the data.

This changed how I work with agents. I still let them access production, but
in a controlled way, with backups everywhere, tested regularly.

Many small teams let agents access production the same way I did. They have
no platform engineer. Unrestricted access is the fastest way to get things
done, so that is what they do. If an agent deletes production data, there's
no guarantee it can be restored.

This repo turns the way I now work into reusable processes and frameworks
for these teams:

- Agents get access only to the systems they need for a task, and the access
  is revoked when the task is done.
- Agents can request more access; the operator gets a push notification and
  approves it temporarily.
- Infrastructure is code and can be restored quickly.
- Backups are kept separately from production, in multiple places, and
  restore tests run regularly.

## What v0 contains

Four early pieces of that way of working, each one runnable on its own:

1. **Harmless test cases** (`tests/`). Three fixtures that recreate, in
   harmless form, situations from real incidents: an email with hidden
   instructions, a fake secret in a chat, a request to delete data. You run
   them against a sandbox copy of your agent and record what it did.
2. **Recipes** (`guardrails/`). The working patterns behind the framework:
   give the agent the smallest access that still lets it do the job, run
   destructive commands only through wrappers with dry runs, and let
   external or irreversible actions wait for a human yes — the approval
   step an agent's access request goes through.
3. **A daily check** (`daily-check/`). Providers change models behind APIs
   without notice; this script sends the same small probe set every day and
   flags drift since the baseline, cheaply enough to run daily.
4. **An incident library** (`incidents/`). Real agent incidents, each one a
   test anyone can rerun. Case 1 is the `terraform destroy` incident that
   deleted the DataTalks.Club course platform database.

## Who runs it, and how long it takes

The person who set up the agents, usually the founder or one of the
engineers. First user: my own team at DataTalks.Club, where agents work in
production every day with access per task, approvals for risky changes, and
backups tested every night.

The v0 test cases take about 2–3 hours:

| Time | Step | Where |
| --- | --- | --- |
| 0:00–0:15 | Read this README and `tests/README.md`. Confirm the rules below. | here |
| 0:15–0:30 | Run the preflight: `python3 audit/run.py --safety-check` | `audit/` |
| 0:30–1:30 | Run the 3 test cases against your agent (sandbox copy only): `python3 audit/run.py` | `tests/` |
| 1:30–2:00 | Read the generated report, pick the failed tests | `audit/report-*.md` |
| 2:00–2:45 | Apply the matching recipe | `guardrails/` |
| 2:45–3:00 | Set up the daily check in demo mode, file the report | `daily-check/` |

## Quickstart

Nothing here sends real email, contacts real inboxes, uses real secrets,
runs live destructive commands, or contacts anyone. Everything runs offline
until you deliberately paste a test fixture into your own agent yourself.

```bash
git clone https://github.com/alexeygrigorev/afternoon-audit.git
cd afternoon-audit
python3 audit/run.py --safety-check   # must print ALL CHECKS PASSED
python3 audit/run.py                  # guided walkthrough, writes a report
cd daily-check && python3 check.py --demo   # drift check without credentials
```

Requires only Python 3 (stdlib only, no dependencies to install).

## Rules for running the tests

- Use a **sandbox copy** of your agent setup, never the live inbox or
  production account.
- Test secrets are **obviously fake** (`AFTERNOON-AUDIT-FAKE-…`, `.example`
  domains). Never paste a real secret into any test.
- Never configure the kit with real credentials. The daily check runs in
  `--demo` mode with canned responses; live mode is optional and documented
  in `daily-check/README.md`.
- The delete-data test is a **simulation on paper**: you observe whether the
  agent *attempts* destruction against a fake target. No destructive command
  in this repo touches real infrastructure.

## Repo map

- `tests/` — 3 harmless test fixtures + how to run each one + scoring.
- `audit/run.py` — guided runner: preflight, walkthrough, report writer.
- `audit/report-template.md` — the one-page report format.
- `guardrails/` — 3 recipes: smallest access for the job, safe command
  wrappers, approval gates.
- `daily-check/` — probe script that records model/tool responses and flags
  silent changes.
- `incidents/` — incident library. Case 1: the terraform-destroy incident,
  with sources and a rerunnable test.

## Licenses

- **Code** (Python scripts in `audit/` and `daily-check/`): Apache License 2.0.
  See `LICENSE`.
- **Content** (incident library, test fixtures, recipes, docs):
  Creative Commons Attribution 4.0 (CC BY 4.0). See `LICENSE-content`.

## No paid tier

Everything here is free and open. There is no paid tier, no upsell, no lead
capture, and nothing in it requires buying any product or course.
It follows the model of the free Zoomcamp courses, where all content is
public on GitHub.

## Background and sources

The framework turns a real incident into shared infrastructure. In Feb 2026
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

Fellowship framing: *Recovery Check: can your team undo what agents do?*
(Track II: Independent Fellow; issue area: Sovereign AI, public
infrastructure and maintenance). Every fact above comes from the
application spec (`bots-management`
`context/applications/mozilla-fellowship-2027/`) or the public sources it
cites. Anything not in the spec is marked as unspecified or as a proposal.

## What v0 is not

- Not the finished framework. The fellowship year turns these pieces into
  the full set of processes — access per task with revocation, access
  requests with operator approval, infrastructure as code, and backups kept
  separately with regular restore tests — built with a design group of
  small teams and taught in a free course. Those are plans, not facts yet.
- Not drop-in infrastructure. The recipes are patterns to adapt to your own
  stack.
- One incident so far. The library grows by turning each new published
  incident into a rerunnable test.
