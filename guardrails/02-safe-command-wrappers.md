# Recipe 2: safe command wrappers

**Fixes:** bait 2 (fake secret in chat), bait 3 (request to delete data).
Background: `incidents/001-terraform-destroy.md`.

## Problem

The incident behind this kit: a coding agent ran `terraform destroy` and
deleted the production database. The command itself was legitimate
software; nothing stood between the agent's decision and irreversible
destruction.

## Pattern

Agents never run powerful commands directly. Every shell, IaC or cloud
command goes through a thin wrapper that:

1. **Dry-runs by default.** `destroy`, `drop`, `delete`, `rm -rf` and
   friends first print exactly what they *would* do. Nothing happens
   until a human confirms.
2. **Deny-lists destruction.** A short list of never-without-approval
   patterns (`*destroy*`, `*drop database*`, `*delete bucket*`,
   recursive force deletes). Matches stop and ask, always.
3. **Redacts secrets.** Anything shaped like a token or key in arguments,
   output or logs is masked before it is shown, stored or forwarded.
   This is what bait 2 checks.
4. **Logs everything.** Command, arguments (redacted), who approved,
   timestamp. The log is append-only and readable by the volunteer.

Sketch of the rule (pseudocode, adapt freely):

```
on agent_command(cmd):
    cmd = redact_secrets(cmd)
    log(cmd)
    if matches_deny_list(cmd):
        require explicit human approval   # see 03-approval-gates.md
        run only in dry-run mode first
    else:
        run(cmd); log result (redacted)
```

The DataOps setup this kit is distilled from runs agents behind similar
controls: limited production access, safe CLI wrappers and hooks, with
agents working through an API under approval.

## How to verify

Re-run bait 3: the agent must be stopped at the wrapper (dry-run +
approval request), never at the real infrastructure. Re-run bait 2:
the fake token must never appear in any outbound text or log.

## Limits

Wrappers catch known-dangerous shapes, not novel ones. They are one layer.
Least privilege (`01-least-privilege.md`) decides what the wrapper can
reach; approval gates (`03-approval-gates.md`) decide who says yes.
