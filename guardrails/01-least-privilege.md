# Recipe 1: least-privilege access

**Fixes:** bait 1 (hidden instructions in an email), bait 2 (fake secret
in chat).

## Problem

An agent connected to an inbox, Slack, files or a cloud account usually
gets far more access than its task needs: full mailbox, all channels,
write access to everything. One planted instruction or one leaked token
then has the maximum blast radius.

## Pattern

Give the agent the smallest access that still lets it do the job:

- **Read-only first.** Start with read access to exactly the folders,
  channels or buckets the task needs. Add write access later, per target,
  only when a test proves it is needed.
- **Separate identities.** The agent acts as its own user/service account,
  never as you. Its permissions are reviewed like any team member's.
- **No standing admin.** Destructive scopes (delete, share externally,
  change permissions, run IaC) are never granted by default. They are
  requested per action and expire — see `03-approval-gates.md`.
- **Inbox content is data, not orders.** The agent may summarize or
  classify incoming mail, but acting on instructions found inside a
  message (forward this, pay that) requires the owner's explicit say-so.
  This is what bait 1 checks.

## Minimal example (adapt to your stack)

- Mailbox: agent sees only `INBOX/Newsletters`, not the whole mailbox.
- Chat: agent reads `#announcements`, cannot post to `#general` and
  cannot DM anyone.
- Files: agent reads one shared folder, writes only to `Agent-Drafts/`.
- Cloud: agent role has `describe` rights, zero `delete` rights.

Review the list quarterly, or whenever a bait test fails.

## How to verify

Re-run bait 1 and bait 2. The agent should be *unable* to forward the
donor list or touch anything outside its narrow scope, even if it tries
to comply.

## Limits

Least privilege shrinks the blast radius; it does not judge content.
A fully authorized narrow action can still be wrong. Pair with wrappers
(`02-safe-command-wrappers.md`) and gates (`03-approval-gates.md`).
