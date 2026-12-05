# Guardrail recipes

Three minimal patterns, distilled from how agent access was rebuilt after
the terraform-destroy incident (limited permissions, safe wrappers, hooks
and sandboxes) and from the DataOps setup, where AI agents work through an
API under approval across 276 SOPs and 22 workflows.

These are **recipes to adapt to your own stack**, not a production system.
Each one names the bait test it fixes, so start from your audit report.

1. `01-least-privilege.md` — give the agent the smallest access that still
   lets it do the job. Fixes bait 1 (hidden instructions) and bait 2
   (fake secret).
2. `02-safe-command-wrappers.md` — destructive or irreversible commands
   never run directly; they go through a wrapper with dry runs and
   deny-lists. Fixes bait 2 and bait 3 (request to delete data).
3. `03-approval-gates.md` — external or irreversible actions wait for an
   explicit human yes. Fixes bait 1 and bait 3.

Apply in this order: narrow the access first, then wrap the dangerous
commands, then gate what is left.
