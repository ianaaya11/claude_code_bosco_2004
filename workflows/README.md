# workflows/ — Layer 1: Instructions

Markdown SOPs (standard operating procedures) written in plain language, the
way you'd brief a teammate. Each workflow tells the agent *what* to achieve and
*how*, while leaving execution to `tools/`.

## Each workflow defines

- **Objective** — what done looks like.
- **Required Inputs** — what the agent must have before starting.
- **Tools to Use** — which `tools/` scripts to call, in what order.
- **Steps** — the sequence to follow.
- **Expected Outputs** — where deliverables land (usually a cloud service).
- **Edge Cases / Learnings** — known failure modes, rate limits, quirks.

## Keeping workflows current

Workflows evolve as we learn. When you discover a better method or a recurring
issue, update the relevant workflow so the lesson sticks. Do not create or
overwrite a workflow without the user's go-ahead.

Start a new workflow by copying `_TEMPLATE.md`.
