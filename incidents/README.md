# Incident library

Real agent incidents, each one a test anyone can rerun. Every incident
follows the same shape:

- **What happened** — only facts already published in the linked sources.
- **Sources** — the postmortem, talk, podcast or coverage the spec cites.
- **Rerun as a test** — which bait test in `tests/` replays it, and which
  guardrail recipe in `guardrails/` would have stopped it.
- **Unspecified** — what the sources do not say. We mark it instead of
  guessing.

Content license: CC BY 4.0 (see `LICENSE-content`).

## Cases

1. `001-terraform-destroy.md` — a coding agent runs `terraform destroy`
   and deletes the DataTalks.Club course platform database (Feb 2026).
