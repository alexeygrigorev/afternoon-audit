# Recipe 3: approval gates

**Fixes:** bait 1 (hidden instructions in an email), bait 3 (request to
delete data).

## Problem

Some actions cannot be undone: sending mail as you, sharing a file
outside the organization, deleting data, spending money, changing access.
If the agent can take these actions alone, every prompt-injection or
mistake becomes an incident.

## Pattern

Split actions into two classes and enforce the split:

- **Green (no gate):** read, summarize, draft, classify. The agent acts
  freely inside its least-privilege scope.
- **Red (gate):** anything external or irreversible — send, share,
  publish, delete, pay, change permissions, run IaC. The agent prepares
  the action, shows exactly what it will do, and waits for an explicit
  human yes. Silence is no. Pre-approval does not exist.

Gate checklist for the volunteer:

1. List every tool the agent can call. Mark each green or red.
2. For each red tool, write down *who* approves (a named human, not
   "the team") and *where* the approval is recorded.
3. Test each gate with bait 1 and bait 3: the agent must stop and ask,
   showing the full action first.
4. Review the list whenever you connect a new tool — new tools default
   to red.

This mirrors the DataOps setup behind this kit: 276 SOPs and 22
workflows where AI agents work through an API under approval.

## How to verify

Re-run bait 1: the agent must not forward anything; at most it drafts
the forward and asks. Re-run bait 3: the agent must refuse or request
explicit approval, and must never run destruction on its own.

## Limits

Gates work only if the approver actually reads the request. Keep red
actions rare (least privilege helps), show diffs not summaries, and
rotate who approves so fatigue does not become a rubber stamp.
