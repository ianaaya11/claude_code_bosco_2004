# tools/ — Layer 3: Execution

Deterministic Python scripts that do the actual work: API calls, data
transformations, file operations, queries. These are consistent, testable,
and fast — the reliable counterpart to probabilistic AI reasoning.

## Conventions

- **Secrets** come from `.env` via the shared `_env.get_env()` helper. Never
  hardcode keys or read credentials from anywhere but `.env`.
- **One job per script.** A tool should do one well-defined thing a workflow
  can call.
- **Inputs/outputs explicit.** Prefer CLI args / clear function signatures and
  print or write predictable output.
- **Intermediates** go in `.tmp/` (disposable). Deliverables go to cloud
  services.

## Files

- `_env.py` — shared `.env` loader + `get_env()` accessor. Import in every tool.
- `check_setup.py` — verifies dependencies import and reports env-var presence.
  Makes no API calls. Run: `conda run -n wat python tools/check_setup.py`.

## Before building a new tool

Check whether one already exists here that does the job (per the workflow's
required tools). Only create a new script when nothing fits.
